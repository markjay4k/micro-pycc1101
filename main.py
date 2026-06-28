from machine import Pin, SPI
from cc1101 import CC1101

spi = SPI(
    0,
    baudrate=1_000_000,
    polarity=0,
    phase=0,
    sck=Pin(2),
    mosi=Pin(3),
    miso=Pin(0),
)

cs = Pin(1, Pin.OUT, value=1)
gdo0 = Pin(28, Pin.OUT, value=0)
radio = CC1101(spi, cs, gdo0)
radio.reset()
radio.configure_ook_433_92_async()
radio.dump_basic_status()
radio.send_ook_test_pattern()
