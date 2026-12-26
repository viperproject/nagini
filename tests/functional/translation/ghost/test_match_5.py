# Any copyright is dedicated to the Public Domain.
# http://creativecommons.org/publicdomain/zero/1.0/

from nagini_contracts.contracts import *


class Cell:
    def __init__(self) -> None:
        self.g: GInt = 1
        Ensures(Acc(self.g))


def match_ghost_field(c: Cell) -> int:
    Requires(Acc(c.g))
    match c:
        case Cell(g=1):
            #:: ExpectedOutput(invalid.program:invalid.ghost.return)
            return 1
    return 0
