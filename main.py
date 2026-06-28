from machine import Pin, SPI

from cc1101 import CC1101
from registers import StatusRegister
from registers import Register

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

radio.burst_write(Register.PATABLE, bytes([0xC0, 0x00]))
print('PATABLE =', radio.burst_read(Register.PATABLE, 8))
print('MARCSTATE =', hex(radio.read_status(StatusRegister.MARCSTATE) & 0x1f))
print('TXBYTES =', radio.read_status(StatusRegister.TXBYTES) & 0x7f)
