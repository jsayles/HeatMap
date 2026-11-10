# Firmware

CircuitPython for the Circuit Playground Bluefruit. It reads the GSR sensor on A1, colors the LED ring, and sends `value,min,max` lines over USB serial and BLE UART. Sending a `reset` line over USB serial clears min and max (the calibration).

## Update CircuitPython

1. Double-click reset. The board mounts as `CPLAYBTBOOT`.
2. Check `INFO_UF2.TXT` there. The bootloader must be 0.6.1 or newer ([update guide](https://learn.adafruit.com/adafruit-circuit-playground-bluefruit/update-bootloader)).
3. Drag the [CircuitPython 10.3.1 UF2](https://downloads.circuitpython.org/bin/circuitplayground_bluefruit/en_US/adafruit-circuitpython-circuitplayground_bluefruit-en_US-10.3.1.uf2) onto `CPLAYBTBOOT`. The board restarts as `CIRCUITPY`.

## Install libraries and code

`requirements.txt` is for [circup](https://github.com/adafruit/circup), which runs on the laptop and installs the matching library versions onto the board. The board itself ignores it.

```sh
uvx circup install -r requirements.txt
cp code.py color.py /Volumes/CIRCUITPY/
```

Delete any old `main.py` on the board. If both exist, the board runs `code.py`.
