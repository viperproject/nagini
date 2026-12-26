# Any copyright is dedicated to the Public Domain.
# http://creativecommons.org/publicdomain/zero/1.0/

from dataclasses import dataclass


class Cell:
    def __init__(self) -> None:
        self.v = 1


CELL = Cell()


@dataclass
class HeapField:
    #:: ExpectedOutput(unsupported:dataclass field default that is not a variable assigned exactly once)
    x: int = CELL.v
