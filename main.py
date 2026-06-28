from machine import Pin
from machine import SPI

from cc1101 import CC1101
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
radio = CC1101(spi, cs)

radio.reset()

radio.debug_write_register(Register.PKTLEN, 0x42)
print('PKTLEN =', hex(radio.debug_read_register(Register.PKTLEN)))

radio.write_patable(bytes([0xC0, 0x00]))
radio.dump_basic_status()
