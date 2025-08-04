# Installation Guide

## Quick Start

1. **Flash MicroPython** to your Raspberry Pi Pico
2. **Download required library** (ssd1306.py)
3. **Upload files** to your Pico
4. **Wire components** according to the diagram
5. **Run the program**

## Detailed Instructions

### Step 1: Flash MicroPython Firmware

1. Download the latest MicroPython firmware for Raspberry Pi Pico:
   - Visit: https://micropython.org/download/RPI_PICO/
   - Download the `.uf2` file

2. Flash the firmware:
   - Hold the **BOOTSEL** button on the Pico
   - Connect Pico to computer via USB (while holding BOOTSEL)
   - Release BOOTSEL - Pico appears as a USB drive
   - Drag and drop the `.uf2` file to the Pico drive
   - Pico will reboot with MicroPython installed

### Step 2: Install Required Library

Download the OLED display driver:

1. Visit: https://github.com/micropython/micropython-lib/blob/master/micropython/drivers/display/ssd1306/ssd1306.py
2. Save the file as `ssd1306.py`

### Step 3: Upload Files to Pico

Using **Thonny IDE** (recommended):

1. Install Thonny: https://thonny.org/
2. Connect your Pico to computer
3. In Thonny: Go to Tools → Options → Interpreter
4. Select "MicroPython (Raspberry Pi Pico)"
5. Upload files:
   - `ssd1306.py` → Save to Pico
   - `main.py` → Save to Pico

Alternative methods:
- **ampy**: Command-line tool for file transfer
- **rshell**: Remote shell for MicroPython devices
- **VS Code with Pico-W-Go extension**

### Step 4: Wire Components

Follow the wiring diagram in README.md:

```
Raspberry Pi Pico Connections:
- GPIO 4  → OLED SDA
- GPIO 5  → OLED SCL  
- GPIO 16 → DHT11 DATA
- GPIO 17 → TTP223 OUT
- VBUS    → All VCC pins (5V)
- GND     → All GND pins
```

### Step 5: Run the Program

1. In Thonny, open `main.py`
2. Click the **Run** button (or press F5)
3. The thermal comfort station will start

## Troubleshooting

### Common Issues

**"No module named 'ssd1306'"**
- Solution: Upload `ssd1306.py` to the Pico

**"OSError: [Errno 5] EIO"**
- Solution: Check I2C wiring (SDA/SCL connections)

**Touch sensor not working**
- Solution: Verify TTP223 wiring and power connections

**DHT11 read errors**
- Solution: Check DHT11 data pin connection (GPIO 16)

### Verification Steps

1. **Test I2C devices**:
   ```python
   from machine import Pin, I2C
   i2c = I2C(0, sda=Pin(4), scl=Pin(5))
   print(i2c.scan())  # Should show device addresses
   ```

2. **Test DHT11**:
   ```python
   import dht
   from machine import Pin
   sensor = dht.DHT11(Pin(16))
   sensor.measure()
   print(sensor.temperature(), sensor.humidity())
   ```

3. **Test Touch Sensor**:
   ```python
   from machine import Pin
   touch = Pin(17, Pin.IN)
   print(touch.value())  # Should be 0 or 1
   ```

## IDE Setup Options

### Option 1: Thonny (Easiest)
- Download: https://thonny.org/
- Built-in MicroPython support
- Easy file transfer
- Interactive REPL

### Option 2: VS Code
- Install Python extension
- Install Pico-W-Go extension
- Configure for MicroPython development

### Option 3: Command Line
- Install ampy: `pip install adafruit-ampy`
- Upload files: `ampy -p /dev/ttyACM0 put main.py`
- Run REPL: `screen /dev/ttyACM0 115200`

## Hardware Verification

Before running the software, verify your hardware setup:

### Power Check
- All modules should have 5V power
- Check continuity with multimeter
- Verify ground connections

### Connection Check
- GPIO 4 → OLED SDA
- GPIO 5 → OLED SCL
- GPIO 16 → DHT11 DATA  
- GPIO 17 → TTP223 OUT

### Component Test
- OLED should power on (may show random pixels initially)
- DHT11 has proper 3-pin connection
- TTP223 LED should respond to touch

## Next Steps

After successful installation:

1. **Calibrate** the touch sensitivity if needed
2. **Set the clock** using long press on clock page
3. **Monitor** heat index readings
4. **Customize** the display layout if desired

For additional help, check the main README.md file or open an issue on GitHub.
