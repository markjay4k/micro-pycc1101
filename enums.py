from enum import IntEnum


class Modulation(IntEnum):
    FSK2 = 0
    GFSK = 1
    ASK_OOK = 3
    MSK = 7


class PacketFormat(IntEnum):
    NORMAL = 0
    SYNCHRONOUS = 1
    RANDOM = 2
    ASYNCHRONOUS = 3
