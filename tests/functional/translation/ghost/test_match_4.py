# Any copyright is dedicated to the Public Domain.
# http://creativecommons.org/publicdomain/zero/1.0/

from nagini_contracts.contracts import *


def impure() -> int:
    return 1


def erased_call(g: GInt) -> None:
    #:: ExpectedOutput(invalid.program:invalid.ghost.call)
    match impure():
        case x if g > 3:
            pass
