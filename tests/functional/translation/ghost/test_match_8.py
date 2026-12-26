# Any copyright is dedicated to the Public Domain.
# http://creativecommons.org/publicdomain/zero/1.0/

from nagini_contracts.contracts import *


def rebind_caught_exception(g: GInt) -> None:
    Exsures(Exception, True)
    try:
        raise Exception()
    except Exception as e:
        #:: ExpectedOutput(invalid.program:invalid.ghost.match)
        match e:
            case e if g > 0:
                pass
        raise e
