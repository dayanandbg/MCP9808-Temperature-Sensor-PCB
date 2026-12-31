"""RP2040 example: GP4 SDA, GP5 SCL, regulated 3.3 V and GND."""
from machine import Pin, I2C
from time import sleep_ms
ADDR = 0x18
bus = I2C(0, sda=Pin(4), scl=Pin(5), freq=100_000)

def read16(reg):
    data = bus.readfrom_mem(ADDR, reg, 2)
    return (data[0] << 8) | data[1]

def decode_temp(raw):
    value = raw & 0x1FFF
    if value & 0x1000:
        value -= 0x2000
    return value / 16

sleep_ms(500)
if ADDR not in bus.scan():
    raise RuntimeError('No sensor at 0x18; verify 3.3 V and wiring')
if read16(0x06) != 0x0054 or read16(0x07) >> 8 != 0x04:
    raise RuntimeError('Unexpected MCP9808 ID')
while True:
    try:
        print('Temperature: {:.4f} C'.format(decode_temp(read16(0x05))))
    except OSError as exc:
        print('I2C error:', exc)
    sleep_ms(1000)
