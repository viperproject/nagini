# Any copyright is dedicated to the Public Domain.
# http://creativecommons.org/publicdomain/zero/1.0/

from nagini_contracts.contracts import *
from typing import TypeVar

T = TypeVar('T')


def main() -> int:
    T: GInt = 3
    #:: ExpectedOutput(invalid.program:invalid.ghost.assign)
    x = T + 1
    return x
