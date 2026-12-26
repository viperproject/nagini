# Any copyright is dedicated to the Public Domain.
# http://creativecommons.org/publicdomain/zero/1.0/

from nagini_contracts.contracts import *


def impure() -> PSeq[int]:
    return PSeq(1)


def erased_call_in_argument() -> None:
    #:: ExpectedOutput(invalid.program:invalid.ghost.call)
    if len(impure()) > 0:
        pass
