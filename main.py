from machine import Pin, SPI
import time

from cc1101 import CC1101


PIN_MISO = 0
PIN_CS = 1
PIN_SCK = 2
PIN_MOSI = 3
PIN_GDO0 = 28


BITS = (
    '110111110111110110110111110111110111110111110111110111110'
    '11011111011111011111011011011011011111011111011011111011'
)

LAST_BITS = BITS + '11111111111111'

BIT_US = 331
GAP_US = 8130
REPEATS = 6
INVERT = True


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


def send_button_press(radio):
    packet = bits_to_pulses(BITS, BIT_US)
    last_packet = bits_to_pulses(LAST_BITS, BIT_US)

    print('BITS len =', len(BITS))
    print('LAST_BITS len =', len(LAST_BITS))
    print('packet duration us =', sum(d for _, d in packet))
    print('last packet duration us =', sum(d for _, d in last_packet))
    print('packet tail =', BITS[-16:])
    print('last tail =', LAST_BITS[-24:])
    radio.start_async_tx()
    # Let TX settle while carrier is OFF.
    drive_level(radio.gdo0, 0)
    time.sleep_us(5000)
    for i in range(REPEATS):
        if i == REPEATS - 1:
            send_pulses_raw(radio.gdo0, last_packet)
        else:
            send_pulses_raw(radio.gdo0, packet)
            drive_level(radio.gdo0, 0)
            time.sleep_us(GAP_US)
    drive_level(radio.gdo0, 0)
    time.sleep_us(5000)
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
radio.reset()
radio.configure_ook_433_92_async()
radio.dump_basic_status()
send_button_press(radio)


# from machine import Pin, SPI
# from cc1101 import CC1101
# import time
#
# spi = SPI(
#     0,
#     baudrate=1_000_000,
#     polarity=0,
#     phase=0,
#     sck=Pin(2),
#     mosi=Pin(3),
#     miso=Pin(0),
# )
#
# cs = Pin(1, Pin.OUT, value=1)
# gdo0 = Pin(28, Pin.OUT, value=1)
# radio = CC1101(spi, cs, gdo0)
# radio.reset()
# radio.configure_ook_433_92_async()
# radio.dump_basic_status()
#
# # radio.send_ook_test_pattern()
#
# BITS = '11011111011111011011011111011111011111011111011111011111011011111011111011111011011011011011111011111011011111011'
# LAST_BITS = BITS + '11111111111111'
#
# BIT_US = int(640)
# GAP_US = int(14650 * (14640 / 16900))
#
#
# def bits_to_pulses(bits, bit_us):
#     pulses = []
#     level = int(bits[0])
#     duration = bit_us
#     for bit in bits[1:]:
#         bit = int(bit)
#         if bit == level:
#             duration += bit_us
#         else:
#             level = 1 - level
#             pulses.append((level, duration))
#             level = bit
#             duration = bit_us
#     pulses.append((level, duration))
#     return pulses
#
#
# def send_button_press(radio):
#     packet = bits_to_pulses(BITS, BIT_US)
#     last_packet = bits_to_pulses(LAST_BITS, BIT_US)
#     radio.start_async_tx()
#     radio.gdo0.value(1)
#     time.sleep_us(9000)
#
#     for repeat in range(5):
#         for level, duration_us in packet:
#             radio.gdo0.value(level)
#             time.sleep_us(duration_us)
#         radio.gdo0.value(1)
#         # if repeat != 5:
#         time.sleep_us(GAP_US)
#     for level, duration_us in last_packet:
#         radio.gdo0.value(level)
#         time.sleep_us(duration_us)
#     radio.gdo0.value(1)
#     radio.stop_async_tx()
#     print('packet duration us =', sum(duration for _, duration in packet))
#
#
# send_button_press(radio)
