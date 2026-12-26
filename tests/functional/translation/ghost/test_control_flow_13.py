# Any copyright is dedicated to the Public Domain.
# http://creativecommons.org/publicdomain/zero/1.0/

from nagini_contracts.contracts import *
from typing import List


y = 0


@Ghost
def rebind_global(xs: List[int]) -> None:
    global y
    #:: ExpectedOutput(invalid.program:invalid.ghost.For)
    for y in xs:
        pass
