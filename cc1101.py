from machine import Pin
from machine import SPI
import time

from registers import Register
from registers import StatusRegister
from registers import Strobe
from registers import AccessMode
from exceptions import TimeoutError
from exceptions import CC1101Error


class CC1101:
    def __init__(self, spi: SPI, cs: Pin, gdo0: Pin | None = None) -> None:
        self.spi = spi
        self.cs = cs
        self.gdo0 = gdo0
        self.cs.value(1)

    def _select(self) -> None:
        self.cs.value(0)

    def _deselect(self) -> None:
        self.cs.value(1)

    def _spi_transaction(self, tx: bytes) -> bytes:
        rx = bytearray(len(tx))
        self._select()
        self.spi.write_readinto(tx, rx)
        self._deselect()
        return bytes(rx)

    def _strobe(self, command: int) -> int:
        return self._spi_transaction(bytes([command]))[0]

    def _write_register(self, register: int, value: int) -> None:
        self._spi_transaction(bytes([register, value & 0xFF]))

    def _read_register(self, register: int) -> int:
        rx = self._spi_transaction(
            bytes([register | AccessMode.READ_SINGLE, 0x00])
        )
        return rx[1]

    def _read_status(self, register: int) -> int:
        rx = self._spi_transaction(
            bytes([register | AccessMode.READ_BURST, 0x00]))
        return rx[1]

    def _burst_write(self, register: int, data: bytes) -> None:
        self._spi_transaction(
            bytes([register | AccessMode.WRITE_BURST]) + data)

    def _burst_read(self, register: int, length: int) -> bytes:
        rx = self._spi_transaction(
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

        self._strobe(Strobe.SRES)
        time.sleep_ms(10)

    def version(self) -> int:
        return self._read_status(StatusRegister.VERSION)

    def partnum(self) -> int:
        return self._read_status(StatusRegister.PARTNUM)

    def marcstate(self) -> int:
        return self._read_status(StatusRegister.MARCSTATE) & 0x1F

    def txbytes(self) -> int:
        return self._read_status(StatusRegister.TXBYTES) & 0x7F

    def rxbytes(self) -> int:
        return self._read_status(StatusRegister.RXBYTES) & 0x7F

    def idle(self) -> None:
        self._strobe(Strobe.SIDLE)
        time.sleep_ms(1)

    def calibrate(self) -> None:
        self._strobe(Strobe.SCAL)
        time.sleep_ms(5)

    def enter_tx(self) -> None:
        self._strobe(Strobe.STX)

    def enter_rx(self) -> None:
        self._strobe(Strobe.SRX)

    def flush_tx(self) -> None:
        self.idle()
        self._strobe(Strobe.SFTX)

    def flush_rx(self) -> None:
        self.idle()
        self._strobe(Strobe.SFRX)

    def write_patable(self, values: bytes) -> None:
        if len(values) > 8:
            raise CC1101Error('PATABLE cannot contain more than 8 values')
        self._burst_write(Register.PATABLE, values)

    def read_patable(self) -> bytes:
        return self._burst_read(Register.PATABLE, 8)

    # temporary debug helpers
    def debug_write_register(self, register: int, value: int) -> None:
        self._write_register(register, value)

    def debug_read_register(self, register: int) -> int:
        return self._read_register(register)

    def debug_burst_write(self, register: int, data: bytes) -> None:
        self._burst_write(register, data)

    def debug_burst_read(self, register: int, length: int) -> bytes:
        return self._burst_read(register, length)

    def dump_basic_status(self) -> None:
        print('VERSION =', hex(self.version()))
        print('PARTNUM =', hex(self.partnum()))
        print('MARCSTATE =', hex(self.marcstate()))
        print('TXBYTES =', self.txbytes())
        print('RXBYTES =', self.rxbytes())
        print('PATABLE =', self.read_patable())
