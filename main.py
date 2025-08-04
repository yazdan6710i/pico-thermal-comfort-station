"""
Raspberry Pi Pico Thermal Comfort Station
==========================================

A comprehensive weather monitoring system that displays the thermal comfort index,
showing what temperature the human body actually feels based on heat index calculations.

Features:
- Real-time temperature and humidity monitoring
- Heat index calculation using NWS formula
- Multi-page OLED display with touch navigation
- Digital clock with manual time setting
- Interactive touch controls

Hardware Requirements:
- Raspberry Pi Pico
- DHT11 Temperature & Humidity Sensor
- 128x64 OLED Display (I2C)
- TTP223 Touch Sensor

Author: Thermal Comfort Station
License: MIT
"""

import machine
import utime
from machine import Pin, I2C
import ssd1306
import dht

# Hardware Configuration
DHT_PIN = 16        # DHT11 data pin
OLED_SDA_PIN = 4    # OLED SDA pin
OLED_SCL_PIN = 5    # OLED SCL pin
TOUCH_PIN = 17      # TTP223 touch sensor output pin

# Display Configuration
OLED_WIDTH = 128
OLED_HEIGHT = 64

# Timing Configuration (in milliseconds)
SENSOR_READ_INTERVAL = 2000  # Read DHT11 every 2 seconds
TOUCH_DEBOUNCE_TIME = 200    # Touch sensor debounce delay
LONG_PRESS_TIME = 1000       # Long press threshold
DISPLAY_UPDATE_DELAY = 50    # Screen refresh delay
CLOCK_UPDATE_INTERVAL = 1000 # Update clock every second


class ThermalComfortStation:
    """Main class for the Thermal Comfort Weather Station"""
    
    def __init__(self):
        """Initialize the weather station components"""
        self._setup_hardware()
        self._setup_state_variables()
        self._show_startup_message()
    
    def _setup_hardware(self):
        """Initialize hardware components"""
        # Initialize I2C for OLED display
        self.i2c = I2C(0, sda=Pin(OLED_SDA_PIN), scl=Pin(OLED_SCL_PIN), freq=400000)
        
        # Initialize OLED display
        self.oled = ssd1306.SSD1306_I2C(OLED_WIDTH, OLED_HEIGHT, self.i2c)
        
        # Initialize DHT11 sensor
        self.dht_sensor = dht.DHT11(Pin(DHT_PIN))
        
        # Initialize touch sensor
        self.touch_sensor = Pin(TOUCH_PIN, Pin.IN)
    
    def _setup_state_variables(self):
        """Initialize state variables"""
        # Page navigation - Start with Home page
        self.current_page = 5  # Home page
        self.total_pages = 5   # Total number of pages
        
        # Sensor data storage
        self.temperature_c = 0.0
        self.humidity = 0.0
        self.heat_index_c = 0.0
        
        # Clock variables
        self.hours = 12
        self.minutes = 0
        self.seconds = 0
        self.clock_setting_mode = False
        self.setting_hours = True
        
        # Touch handling variables
        self.touch_pressed = False
        self.touch_start_time = 0
        self.last_touch_action = 0
        self.data_updated = False
        
        # Home page specific variable
        self.home_pixels_lit = False
        
        # Timing variables
        self.last_sensor_read = 0
        self.last_clock_update = 0
    
    def _show_startup_message(self):
        """Display startup message"""
        self.oled.fill(0)
        self.oled.text("Thermal Comfort", 8, 20)
        self.oled.text("Station", 35, 35)
        self.oled.text("Starting...", 25, 50)
        self.oled.show()
        utime.sleep(2)
    
    def celsius_to_fahrenheit(self, celsius):
        """Convert Celsius to Fahrenheit"""
        return (celsius * 9.0 / 5.0) + 32.0
    
    def fahrenheit_to_celsius(self, fahrenheit):
        """Convert Fahrenheit to Celsius"""
        return (fahrenheit - 32.0) * 5.0 / 9.0
    
    def calculate_heat_index(self, temp_f, humidity):
        """
        Calculate Heat Index using the standard NWS formula
        Returns heat index in Celsius
        
        Heat index represents what temperature the human body feels
        when air temperature is combined with relative humidity.
        """
        # Only calculate heat index if temperature is above 80°F (26.7°C)
        if temp_f < 80:
            return self.fahrenheit_to_celsius(temp_f)
        
        T = temp_f
        RH = humidity
        
        # Heat Index calculation using the full NWS formula
        hi_f = (-42.379 + 
                2.04901523 * T + 
                10.14333127 * RH - 
                0.22475541 * T * RH - 
                0.00683783 * T * T - 
                0.05481717 * RH * RH + 
                0.00122874 * T * T * RH + 
                0.00085282 * T * RH * RH - 
                0.00000199 * T * T * RH * RH)
        
        return self.fahrenheit_to_celsius(hi_f)
    
    def read_sensors(self):
        """Read data from DHT11 sensor with error handling"""
        try:
            self.dht_sensor.measure()
            self.temperature_c = self.dht_sensor.temperature()
            self.humidity = self.dht_sensor.humidity()
            
            # Calculate Heat Index
            temp_f = self.celsius_to_fahrenheit(self.temperature_c)
            self.heat_index_c = self.calculate_heat_index(temp_f, self.humidity)
            
            self.data_updated = True
            print(f"Sensor reading - Temp: {self.temperature_c:.1f}°C, "
                  f"Humidity: {self.humidity:.1f}%, "
                  f"Heat Index: {self.heat_index_c:.1f}°C")
            
        except OSError as e:
            print(f"Sensor read error: {e}")
    
    def handle_touch_input(self):
        """Handle touch sensor input with short/long press detection"""
        current_time = utime.ticks_ms()
        current_touch_state = self.touch_sensor.value()
        
        # Detect touch press start
        if current_touch_state == 1 and not self.touch_pressed:
            if utime.ticks_diff(current_time, self.last_touch_action) > TOUCH_DEBOUNCE_TIME:
                self.touch_pressed = True
                self.touch_start_time = current_time
                
        # Handle continuous touch for Home page pixel lighting
        if current_touch_state == 1 and self.touch_pressed and self.current_page == 5:
            touch_duration = utime.ticks_diff(current_time, self.touch_start_time)
            if touch_duration >= LONG_PRESS_TIME and not self.home_pixels_lit:
                # Light up all pixels on Home page during long press
                self.oled.fill(1)
                self.oled.show()
                self.home_pixels_lit = True
                
        # Detect touch release
        elif current_touch_state == 0 and self.touch_pressed:
            self.touch_pressed = False
            touch_duration = utime.ticks_diff(current_time, self.touch_start_time)
            
            # Reset Home page pixels if they were lit
            if self.home_pixels_lit:
                self.home_pixels_lit = False
                self.data_updated = True
            
            if touch_duration >= LONG_PRESS_TIME:
                # Long press detected
                if self.current_page != 5:  # Not on Home page
                    self._handle_long_press()
            else:
                # Short press detected
                self._handle_short_press()
                
            self.last_touch_action = current_time
    
    def _handle_short_press(self):
        """Handle short press actions"""
        if self.current_page == 4 and self.clock_setting_mode:
            # In clock setting mode - increment current value
            if self.setting_hours:
                self.hours = (self.hours + 1) % 24
            else:
                self.minutes = (self.minutes + 1) % 60
        else:
            # Normal page switching
            if self.current_page == 5:
                self.current_page = 1
            elif self.current_page == 4:
                self.current_page = 5
            else:
                self.current_page = self.current_page + 1
        
        self.data_updated = True
        print(f"Short press - Page: {self.current_page}")
    
    def _handle_long_press(self):
        """Handle long press actions"""
        if self.current_page == 4:  # Clock page
            if not self.clock_setting_mode:
                # Enter setting mode
                self.clock_setting_mode = True
                self.setting_hours = True
                print("Entered clock setting mode - Hours")
            else:
                # Toggle between hours and minutes, or exit setting mode
                if self.setting_hours:
                    self.setting_hours = False
                    print("Switched to minutes setting")
                else:
                    self.clock_setting_mode = False
                    print("Exited clock setting mode")
        
        self.data_updated = True
    
    def update_clock(self):
        """Update clock time - only when not in setting mode"""
        current_time = utime.ticks_ms()
        if (utime.ticks_diff(current_time, self.last_clock_update) >= CLOCK_UPDATE_INTERVAL and 
            not self.clock_setting_mode):
            
            # Increment seconds, then minutes, then hours
            self.seconds += 1
            if self.seconds >= 60:
                self.seconds = 0
                self.minutes += 1
                if self.minutes >= 60:
                    self.minutes = 0
                    self.hours += 1
                    if self.hours >= 24:
                        self.hours = 0
            
            # Update display if we're on the clock page or Home page
            if self.current_page == 4 or self.current_page == 5:
                self.data_updated = True
                
            self.last_clock_update = current_time
    
    def _display_large_text(self, text, x_pos, y_pos):
        """Display large text by drawing twice with offset for headers"""
        self.oled.text(text, x_pos, y_pos)
        self.oled.text(text, x_pos + 1, y_pos)
    
    def _draw_large_char(self, char, x, y, size=2):
        """Draw a single character at larger size"""
        patterns = {
            '0': [[1,1,1],[1,0,1],[1,0,1],[1,0,1],[1,1,1]],
            '1': [[0,1,0],[1,1,0],[0,1,0],[0,1,0],[1,1,1]],
            '2': [[1,1,1],[0,0,1],[1,1,1],[1,0,0],[1,1,1]],
            '3': [[1,1,1],[0,0,1],[1,1,1],[0,0,1],[1,1,1]],
            '4': [[1,0,1],[1,0,1],[1,1,1],[0,0,1],[0,0,1]],
            '5': [[1,1,1],[1,0,0],[1,1,1],[0,0,1],[1,1,1]],
            '6': [[1,1,1],[1,0,0],[1,1,1],[1,0,1],[1,1,1]],
            '7': [[1,1,1],[0,0,1],[0,0,1],[0,0,1],[0,0,1]],
            '8': [[1,1,1],[1,0,1],[1,1,1],[1,0,1],[1,1,1]],
            '9': [[1,1,1],[1,0,1],[1,1,1],[0,0,1],[1,1,1]],
            ':': [[0,0,0],[0,1,0],[0,0,0],[0,1,0],[0,0,0]],
            '.': [[0,0,0],[0,0,0],[0,0,0],[0,0,0],[0,1,0]],
            'C': [[1,1,1],[1,0,0],[1,0,0],[1,0,0],[1,1,1]],
            '%': [[1,0,1],[0,0,1],[0,1,0],[1,0,0],[1,0,1]],
            '>': [[0,0,0],[1,0,0],[0,1,0],[1,0,0],[0,0,0]],
            '<': [[0,0,0],[0,0,1],[0,1,0],[0,0,1],[0,0,0]],
        }
        
        if char in patterns:
            pattern = patterns[char]
            for row in range(5):
                for col in range(3):
                    if pattern[row][col]:
                        for dy in range(size):
                            for dx in range(size):
                                self.oled.pixel(x + col * size + dx, y + row * size + dy, 1)
    
    def _display_big_text(self, text, x, y, char_size=2):
        """Display text using large custom characters"""
        char_width = 3 * char_size + 1
        for i, char in enumerate(text):
            self._draw_large_char(char, x + i * char_width, y, char_size)
    
    def _display_page_1_temperature(self):
        """Display Page 1: Current Temperature"""
        self.oled.fill(0)
        self._display_large_text("TEMPERATURE", 0, 0)
        self._display_large_text("1", 115, 0)
        
        temp_str = f"{self.temperature_c:.1f}C"
        text_width = len(temp_str) * 19
        x_center = max(0, (128 - text_width) // 2)
        self._display_big_text(temp_str, x_center, 18, 6)
        
        self.oled.show()
    
    def _display_page_2_humidity(self):
        """Display Page 2: Relative Humidity"""
        self.oled.fill(0)
        self._display_large_text("HUMIDITY", 0, 0)
        self._display_large_text("2", 115, 0)
        
        humidity_str = f"{self.humidity:.1f}%"
        text_width = len(humidity_str) * 19
        x_center = max(0, (128 - text_width) // 2)
        self._display_big_text(humidity_str, x_center, 18, 6)
        
        self.oled.show()
    
    def _display_page_3_heat_index(self):
        """Display Page 3: Heat Index (Thermal Comfort)"""
        self.oled.fill(0)
        self._display_large_text("HEAT INDEX", 0, 0)
        self._display_large_text("3", 115, 0)
        
        hi_str = f"{self.heat_index_c:.1f}C"
        text_width = len(hi_str) * 19
        x_center = max(0, (128 - text_width) // 2)
        self._display_big_text(hi_str, x_center, 18, 6)
        
        self.oled.show()
    
    def _display_page_4_clock(self):
        """Display Page 4: Clock with setting mode"""
        self.oled.fill(0)
        self._display_large_text("CLOCK", 0, 0)
        self._display_large_text("4", 115, 0)
        
        if self.clock_setting_mode:
            if self.setting_hours:
                time_str = f">{self.hours:02d}<:{self.minutes:02d}"
            else:
                time_str = f"{self.hours:02d}:>{self.minutes:02d}<"
        else:
            time_str = f"{self.hours:02d}:{self.minutes:02d}"
        
        text_width = len(time_str) * 19
        x_center = max(0, (128 - text_width) // 2)
        self._display_big_text(time_str, x_center, 18, 6)
        
        self.oled.show()
    
    def _display_page_5_home(self):
        """Display Page 5: Home - Combined view with thermal comfort focus"""
        if self.home_pixels_lit:
            return
            
        self.oled.fill(0)
        
        # Page name
        self._display_large_text("HOME", 0, 0)
        
        # Clock in top right corner
        time_str = f"{self.hours:02d}:{self.minutes:02d}"
        self.oled.text(time_str, 80, 0)
        
        # Heat Index prominently displayed (thermal comfort focus)
        hi_str = f"{self.heat_index_c:.1f}C"
        text_width = len(hi_str) * 16
        x_center = max(0, (128 - text_width) // 2)
        self._display_big_text(hi_str, x_center, 20, 5)
        
        # Temperature and Humidity at the bottom
        temp_str = f"T:{self.temperature_c:.1f}C"
        self.oled.text(temp_str, 5, 56)
        
        hum_str = f"H:{self.humidity:.0f}%"
        self.oled.text(hum_str, 75, 56)
        
        self.oled.show()
    
    def update_display(self):
        """Update the display based on current page"""
        if self.current_page == 1:
            self._display_page_1_temperature()
        elif self.current_page == 2:
            self._display_page_2_humidity()
        elif self.current_page == 3:
            self._display_page_3_heat_index()
        elif self.current_page == 4:
            self._display_page_4_clock()
        elif self.current_page == 5:
            self._display_page_5_home()
    
    def run(self):
        """Main program loop"""
        print("Thermal Comfort Station Started")
        print("Controls:")
        print("- Short touch: Switch pages")
        print("- Long hold on clock: Enter/exit setting mode")
        print("- In setting: Short touch = increment, Long hold = switch hour/min")
        print("- Long hold on Home: Light up all pixels")
        
        # Initial sensor reading
        self.read_sensors()
        self.update_display()
        
        while True:
            current_time = utime.ticks_ms()
            
            # Read sensors at regular intervals
            if utime.ticks_diff(current_time, self.last_sensor_read) >= SENSOR_READ_INTERVAL:
                self.read_sensors()
                self.last_sensor_read = current_time
            
            # Update clock
            self.update_clock()
            
            # Handle touch input
            self.handle_touch_input()
            
            # Update display if data changed
            if self.data_updated:
                self.update_display()
                self.data_updated = False
            
            # Small delay to prevent excessive CPU usage
            utime.sleep_ms(DISPLAY_UPDATE_DELAY)


def main():
    """Main function with error handling"""
    try:
        station = ThermalComfortStation()
        station.run()
        
    except KeyboardInterrupt:
        print("\nProgram stopped by user")
    except Exception as e:
        print(f"Error: {e}")
        # Clear display on error
        try:
            i2c = I2C(0, sda=Pin(OLED_SDA_PIN), scl=Pin(OLED_SCL_PIN), freq=400000)
            oled = ssd1306.SSD1306_I2C(OLED_WIDTH, OLED_HEIGHT, i2c)
            oled.fill(0)
            oled.text("System Error", 20, 25)
            oled.text("Check connections", 5, 40)
            oled.show()
        except:
            pass


if __name__ == "__main__":
    main()
