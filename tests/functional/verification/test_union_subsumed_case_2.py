# Any copyright is dedicated to the Public Domain.
# http://creativecommons.org/publicdomain/zero/1.0/

from typing import List, Optional
from nagini_contracts.contracts import *


def of_list(xs: List[Optional[object]]) -> None:
    Requires(list_pred(xs))
    r = tuple(xs)
    assert len(r) == len(xs)
    #:: ExpectedOutput(assert.failed:assertion.false)
    assert False
