# Raspberry Pi Pico Thermal Comfort Station

A comprehensive weather monitoring system that displays the **thermal comfort index** - showing what temperature the human body actually feels based on heat index calculations combined with humidity.

![Thermal Comfort Station](https://img.shields.io/badge/Platform-Raspberry%20Pi%20Pico-green)
![Language](https://img.shields.io/badge/Language-MicroPython-blue)
![License](https://img.shields.io/badge/License-MIT-yellow)

## 🌡️ Features

- **Thermal Comfort Monitoring**: Real-time heat index calculation using the NWS (National Weather Service) formula
- **Multi-Page Display**: 5 different screens accessible via touch navigation
- **Interactive Touch Controls**: Short press to navigate, long press for special functions
- **Digital Clock**: Manual time setting with intuitive touch interface
- **Professional OLED Display**: Clear 128x64 pixel display with large, readable text
- **Error Handling**: Robust sensor error detection and recovery

## 🏠 What is Heat Index?

The heat index represents what the temperature **feels like** to the human body when air temperature is combined with relative humidity. This is crucial for:
- Understanding actual thermal comfort
- Heat stress monitoring
- Indoor climate optimization
- Weather-sensitive health conditions

## 📱 Display Pages

1. **Home Page**: Overview with heat index, temperature, humidity, and clock
2. **Temperature Page**: Large temperature display
3. **Humidity Page**: Large humidity percentage display  
4. **Heat Index Page**: Large thermal comfort index display
5. **Clock Page**: Digital clock with time setting capability

## 🎮 Controls

| Touch Action | Function |
|-------------|----------|
| **Short Touch** | Navigate between pages |
| **Long Hold on Clock Page** | Enter/exit time setting mode |
| **Short Touch in Setting Mode** | Increment hour/minute |
| **Long Hold in Setting Mode** | Switch between hour/minute setting |
| **Long Hold on Home Page** | Light up all pixels (visual feedback) |

## 🔌 Hardware Requirements

### Components List

| Component | Quantity | Description |
|-----------|----------|-------------|
| Raspberry Pi Pico | 1 | Main microcontroller |
| DHT11 Sensor | 1 | Temperature & humidity sensor |
| 128x64 OLED Display | 1 | I2C OLED display module |
| TTP223 Touch Sensor | 1 | Capacitive touch sensor |
| Breadboard | 1 | For prototyping connections |
| Jumper Wires | 10+ | Male-to-male and male-to-female |

### Wiring Connections

| Module | Module Pin | Raspberry Pi Pico Pin | Description |
|:-------|:-----------|:---------------------|:------------|
| **Power Connections** | VCC | VBUS (5V) | Power supply (5V) |
| | GND | GND | Common ground |
| **DHT11 Sensor** | DATA | GPIO 16 | Data pin for temperature & humidity |
| **OLED Display** | SDA | GPIO 4 | I2C Data Pin |
| | SCL | GPIO 5 | I2C Clock Pin |
| **TTP223 Touch Sensor** | OUT | GPIO 17 | Digital output for touch detection |

### Wiring Diagram

```
Raspberry Pi Pico
     ┌─────────────┐
     │  [USB]      │
     │             │
GPIO 4├─────────────┼─── SDA (OLED)
GPIO 5├─────────────┼─── SCL (OLED)
     │             │
GPIO 16├────────────┼─── DATA (DHT11)
GPIO 17├────────────┼─── OUT (TTP223)
     │             │
  VBUS├─────────────┼─── VCC (All modules)
   GND├─────────────┼─── GND (All modules)
     └─────────────┘
```

## 🚀 Installation & Setup

### 1. MicroPython Installation

1. Download MicroPython firmware for Raspberry Pi Pico from [micropython.org](https://micropython.org/download/RPI_PICO/)
2. Hold the BOOTSEL button while connecting Pico to computer
3. Drag and drop the `.uf2` file to the Pico drive

### 2. Required Libraries

Install these libraries on your Pico:

| Library | Download Link | Description |
|---------|---------------|-------------|
| `ssd1306.py` | [MicroPython SSD1306](https://github.com/micropython/micropython-lib/blob/master/micropython/drivers/display/ssd1306/ssd1306.py) | OLED display driver |
| `dht.py` | Built-in with MicroPython | DHT sensor library (included) |

#### Library Installation Steps:

1. Download `ssd1306.py` from the link above
2. Upload it to your Pico using Thonny or your preferred IDE
3. The `dht` library is built into MicroPython (no download needed)

### 3. Upload and Run

1. Upload `main.py` to your Raspberry Pi Pico
2. Connect all hardware according to the wiring diagram
3. Reset the Pico or run the script

## 📚 Technical Details

### Heat Index Formula

The project uses the official NWS heat index formula:

```
HI = -42.379 + 2.04901523*T + 10.14333127*RH - 0.22475541*T*RH 
     - 0.00683783*T² - 0.05481717*RH² + 0.00122874*T²*RH 
     + 0.00085282*T*RH² - 0.00000199*T²*RH²
```

Where:
- `T` = Temperature in Fahrenheit
- `RH` = Relative Humidity in percentage
- `HI` = Heat Index in Fahrenheit

### Configuration Options

You can modify these constants in `main.py`:

```python
# Pin Configuration
DHT_PIN = 16        # DHT11 data pin
OLED_SDA_PIN = 4    # OLED SDA pin
OLED_SCL_PIN = 5    # OLED SCL pin
TOUCH_PIN = 17      # TTP223 touch sensor

# Timing Configuration
SENSOR_READ_INTERVAL = 2000   # Sensor reading interval (ms)
LONG_PRESS_TIME = 1000        # Long press threshold (ms)
```

## 🔧 Troubleshooting

### Common Issues

| Problem | Solution |
|---------|----------|
| **Display not working** | Check I2C connections (SDA/SCL) and power |
| **Sensor readings error** | Verify DHT11 data pin connection and power |
| **Touch not responsive** | Check TTP223 wiring and add debounce delay |
| **Import errors** | Ensure `ssd1306.py` is uploaded to Pico |

### Debug Mode

Add this to enable detailed logging:

```python
# Add at the top of main.py
DEBUG = True

# Sensor readings will print to console
```

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Test thoroughly with hardware
5. Submit a pull request

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🌟 Acknowledgments

- [MicroPython](https://micropython.org/) for the excellent embedded Python implementation
- [National Weather Service](https://www.weather.gov/) for the heat index formula
- Raspberry Pi Foundation for the affordable Pico platform

## 📈 Future Enhancements

- [ ] WiFi connectivity for weather data logging
- [ ] Historical data storage
- [ ] Multiple sensor support
- [ ] Mobile app integration
- [ ] Advanced thermal comfort metrics (PMV, PPD)

---

**Made with ❤️ for thermal comfort enthusiasts**
