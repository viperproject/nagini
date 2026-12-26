# Any copyright is dedicated to the Public Domain.
# http://creativecommons.org/publicdomain/zero/1.0/

from dataclasses import dataclass


class Base:
    def __init__(self, a: int) -> None:
        self.a = a


@dataclass
#:: ExpectedOutput(unsupported:dataclass without fields whose superclass has an __init__ with arguments)
class Sub(Base):
    pass
