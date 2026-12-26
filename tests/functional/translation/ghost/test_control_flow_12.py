# Any copyright is dedicated to the Public Domain.
# http://creativecommons.org/publicdomain/zero/1.0/

from nagini_contracts.contracts import *
from typing import List


def regular_loop_in_ghost_code(lst: List[int], g: GInt) -> int:
    x = 0
    if g > 0:
        #:: ExpectedOutput(invalid.program:invalid.ghost.For)
        for x in lst:
            pass
    return x
