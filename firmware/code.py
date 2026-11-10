import sys
import time

import analogio
import board
import color
import supervisor
from adafruit_ble import BLERadio
from adafruit_ble.advertising.standard import ProvideServicesAdvertisement
from adafruit_ble.services.nordic import UARTService
from adafruit_circuitplayground import cp

LED_BRIGHTNESS = 0.15
RANGE_THRESHOLD = 1000
DELAY = 0.1


class GSRSensor:
    def __init__(self, pin):
        self.sensor = analogio.AnalogIn(pin)
        self.value = None
        self.reset()

    def reset(self):
        self.min_value = None
        self.max_value = None

    @property
    def range(self):
        if self.min_value is None or self.max_value is None:
            return 0
        return self.max_value - self.min_value

    def read(self):
        self.value = self.sensor.value
        if self.min_value is None or self.value < self.min_value:
            self.min_value = self.value
        if self.max_value is None or self.value > self.max_value:
            self.max_value = self.value
        return self.value

    def has_data(self):
        return self.range > RANGE_THRESHOLD


def calculate_color(gsr_sensor):
    if not gsr_sensor.has_data():
        return color.BLUE

    scaled_value = gsr_sensor.value - gsr_sensor.min_value
    red = int(scaled_value / gsr_sensor.range * 255)
    green = 255 - red
    return (red, green, 0)


gsr = GSRSensor(board.A1)

ble = BLERadio()
uart_server = UARTService()
advertisement = ProvideServicesAdvertisement(uart_server)

cp.pixels.brightness = LED_BRIGHTNESS

while True:
    # Advertise whenever no one is connected, without blocking the loop.
    if not ble.connected and not ble.advertising:
        ble.start_advertising(advertisement)

    # Commands from the app over USB serial, one per line.
    if supervisor.runtime.serial_bytes_available and sys.stdin.readline().strip() == 'reset':
        gsr.reset()

    gsr_value = gsr.read()
    cp.pixels.fill(calculate_color(gsr))

    line = f'{gsr_value},{gsr.min_value},{gsr.max_value}'

    # USB serial (Mu plotter format).
    print(f'({line})')

    # BLE UART (Bluefruit Connect plotter).
    if ble.connected:
        uart_server.write(f'{line}\n'.encode())

    time.sleep(DELAY)
