from machine import Pin, SPI
from typing import Optional
import time

from registers import Register
from registers import StatusRegister
from registers import Strobe
from registers import AccessMode


class CC1101:
    READ_SINGLE = 0x80
    READ_BURST = 0xC0
    WRITE_BURST = 0x40

    def __init__(self, spi: SPI, cs: Pin, gdo0: Optional[Pin] = None) -> None:
        self.spi = spi
        self.cs = cs
        self.gdo0 = gdo0
        self.cs.value(1)

    def _select(self) -> None:
        self.cs.value(0)

    def _deselect(self) -> None:
        self.cs.value(1)

    def _transact(self, tx: bytes) -> bytes:
        rx = bytearray(len(tx))
        self._select()
        self.spi.write_readinto(tx, rx)
        self._deselect()
        return bytes(rx)

    def strobe(self, command: Strobe) -> int:
        return self._transact(bytes([command]))[0]

    def write_register(self, register: Register, value: int) -> None:
        self._transact(bytes([register, value]))

    def read_register(self, register: Register) -> int:
        return self._transact(
            bytes([register | AccessMode.READ_SINGLE, 0x00])
        )[1]

    def read_status(self, register: StatusRegister) -> int:
        return self._transact(
            bytes([register | AccessMode.READ_BURST, 0x00])
        )[1]

    def burst_write(self, register: Register, data: bytes) -> None:
        self._transact(
            bytes([register | AccessMode.WRITE_BURST]) + data
        )

    def burst_read(self, register: Register, length: int) -> bytes:
        rx = self._transact(
            bytes([register | AccessMode.READ_BURST]) + bytes(length)
        )
        return rx[1:]

    def reset(self) -> None:
        self._deselect()
        time.sleep_ms(1)
        self._select()
        time.sleep_us(50)
        self._deselect()
        time.sleep_us(50)
        self.strobe(Strobe.SRES)
        time.sleep_ms(10)
