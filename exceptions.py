class CC1101Error(Exception):
    pass


class InvalidFrequencyError(CC1101Error):
    pass


class InvalidDataRateError(CC1101Error):
    pass


class TimeoutError(CC1101Error):
    pass
