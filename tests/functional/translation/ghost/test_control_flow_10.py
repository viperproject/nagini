# Any copyright is dedicated to the Public Domain.
# http://creativecommons.org/publicdomain/zero/1.0/

from nagini_contracts.contracts import *


def impure() -> GBool:
    return True


def erased_call() -> None:
    #:: ExpectedOutput(invalid.program:invalid.ghost.call)
    if impure():
        pass
