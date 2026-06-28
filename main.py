from machine import Pin, SPI

from cc1101 import CC1101
from registers import StatusRegister

spi = SPI(
    0,
    baudrate=1_000_000,
    polarity=0,
    phase=0,
    sck=Pin(2),
    mosi=Pin(3),
    miso=Pin(0),
)
cs = Pin(1, Pin.OUT)
gd0 = Pin(28, Pin.OUT)
radio = CC1101(spi, cs, gd0)
radio.reset()

radio.write_register(Register.PKTLEN, 0x42)
print('PKTLEN =', hex(radio.read_register(Register.PKTLEN)))
print("VERSION =", hex(radio.read_status(StatusRegister.VERSION)))
print("PARTNUM =", hex(radio.read_status(StatusRegister.PARTNUM)))
