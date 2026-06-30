from machine import Pin, SPI
import time

from cc1101 import CC1101
from recordings import buttons


PIN_MISO = 0
PIN_CS = 1
PIN_SCK = 2
PIN_MOSI = 3
PIN_GDO0 = 28
PRE_WAIT_US = 6000
BIT_US = 331
GAP_US = int(8130 * 0.9 * 8130 / 11461)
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


def replay_button(radio, frames):
    radio.start_async_tx()
    drive_level(radio.gdo0, 0)
    time.sleep_us(PRE_WAIT_US)
    for index, bits in enumerate(frames):
        pulses = bits_to_pulses(bits, BIT_US)
        send_pulses_raw(radio.gdo0, pulses)
        drive_level(radio.gdo0, 0)
        if index != len(frames) - 1:
            time.sleep_us(GAP_US)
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


def control(butt, remote):
    radio.reset()
    radio.configure_ook_433_92_async()
    radio.dump_basic_status()
    replay_button(radio, remote[butt])


replay_button(radio, remote_right['off'])
time.sleep_us(100000)
replay_button(radio, remote_right['on'])
time.sleep_us(100000)
replay_button(radio, remote_right['night_mode'])
time.sleep_us(100000)

replay_button(radio, remote_left['off'])
time.sleep_us(100000)
replay_button(radio, remote_left['on'])
time.sleep_us(100000)
replay_button(radio, remote_left['night_mode'])
time.sleep_us(100000)
