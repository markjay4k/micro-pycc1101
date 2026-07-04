from machine import Pin, SPI
import time
import sys
import uselect

from cc1101 import CC1101
from recordings import buttons


print('main.py starting')
PIN_MISO = 0
PIN_CS = 1
PIN_SCK = 2
PIN_MOSI = 3
PIN_GDO0 = 28
PRE_WAIT_US = 20000
BIT_US = 331
GAP_US_RIGHT = int(8130 * 0.9 * 8130 / 13500)
GAP_US_LEFT = int(8130 * 0.9 * 8130 / 16100)
INVERT = True
remote_right = buttons['right']
remote_left = buttons['left']


def bits_to_pulses(bits, bit_us):
    pulses = []
    level = int(bits[0])
    duration = bit_us
    for char in bits[1:]:
        bit = int(char)
        if bit == level:
            duration += bit_us
        else:
            pulses.append((level, duration))
            level = bit
            duration = bit_us
    pulses.append((level, duration))
    return pulses


def drive_level(pin, level):
    if INVERT:
        level = 1 - level
    pin.value(level)


def send_pulses_raw(pin, pulses):
    for level, duration_us in pulses:
        drive_level(pin, level)
        time.sleep_us(duration_us)


def replay_button(radio, frames, gap):
    radio.start_async_tx()
    drive_level(radio.gdo0, 0)
    time.sleep_us(PRE_WAIT_US)
    for index, bits in enumerate(frames):
        pulses = bits_to_pulses(bits, BIT_US)
        send_pulses_raw(radio.gdo0, pulses)
        drive_level(radio.gdo0, 0)
        if index != len(frames) - 1:
            time.sleep_us(gap)
    drive_level(radio.gdo0, 0)
    time.sleep_us(PRE_WAIT_US)
    radio.stop_async_tx()


spi = SPI(
    0,
    baudrate=1_000_000,
    polarity=0,
    phase=0,
    sck=Pin(PIN_SCK),
    mosi=Pin(PIN_MOSI),
    miso=Pin(PIN_MISO),
)

cs = Pin(PIN_CS, Pin.OUT, value=1)
gdo0 = Pin(PIN_GDO0, Pin.OUT, value=0)
radio = CC1101(spi, cs, gdo0)


def control(butt, remote, gap):
    # radio.reset()
    # radio.configure_ook_433_92_async()
    # radio.dump_basic_status()
    replay_button(radio, remote[butt], gap)


pauseo = 100000
# control('on', remote_right)
# time.sleep_us(pauseo)
# control('night_mode', remote_right)

radio.reset()
radio.configure_ook_433_92_async()
time.sleep_us(pauseo)

poll = uselect.poll()
poll.register(sys.stdin, uselect.POLLIN)
print('ready')

while True:
    if poll.poll(100):
        cmd = sys.stdin.readline().strip()
        if cmd == 'on_right':
            control('on', remote_right, GAP_US_RIGHT)
            time.sleep_us(pauseo)
        elif cmd == 'on_left':
            control('on', remote_left, GAP_US_LEFT)
            time.sleep_us(pauseo)
        elif cmd == 'night_right':
            control('night_mode', remote_right, GAP_US_RIGHT)
            time.sleep_us(pauseo)
        elif cmd == 'night_left':
            control('night_mode', remote_left, GAP_US_LEFT)
            time.sleep_us(pauseo)
        elif cmd == 'off_right':
            control('off', remote_right, GAP_US_RIGHT)
            time.sleep_us(pauseo)
        elif cmd == 'off_left':
            control('off', remote_left, GAP_US_LEFT)
            time.sleep_us(pauseo)
        else:
            print('bad command')
