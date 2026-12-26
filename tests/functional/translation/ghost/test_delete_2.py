# Any copyright is dedicated to the Public Domain.
# http://creativecommons.org/publicdomain/zero/1.0/

from nagini_contracts.contracts import *
from typing import Dict


def delete_ghost_index(d: Dict[int, int], gi: GInt) -> None:
    Requires(Acc(dict_pred(d)))
    # The deletion happens at runtime, where the index does not exist.
    #:: ExpectedOutput(invalid.program:invalid.ghost.delete)
    del d[gi]
