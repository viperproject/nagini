# Any copyright is dedicated to the Public Domain.
# http://creativecommons.org/publicdomain/zero/1.0/

from nagini_contracts.contracts import *
from typing import List

GList = List[int]
MarkGhost(GList)


def delete_through_ghost(xs: List[int]) -> None:
    Requires(Acc(list_pred(xs)) and len(xs) > 0)
    ghost: GList = xs
    # The deletion would not happen at runtime.
    #:: ExpectedOutput(invalid.program:invalid.ghost.delete)
    del ghost[0]
