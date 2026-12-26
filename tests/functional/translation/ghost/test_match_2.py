# Any copyright is dedicated to the Public Domain.
# http://creativecommons.org/publicdomain/zero/1.0/

from nagini_contracts.contracts import *


def return_captured_element(a: int, g: GInt) -> int:
    match a, g:
        case x, y:
            pass
    #:: ExpectedOutput(invalid.program:invalid.ghost.return)
    return x
