# Any copyright is dedicated to the Public Domain.
# http://creativecommons.org/publicdomain/zero/1.0/

from nagini_contracts.contracts import *


def may_raise() -> None:
    Exsures(Exception, True)
    raise Exception()


def read_in_call_in_handler(g: GInt) -> int:
    try:
        #:: ExpectedOutput(invalid.program:invalid.ghost.match)
        match g:
            case y:
                pass
        may_raise()
    except Exception:
        return abs(y)
    return 0
