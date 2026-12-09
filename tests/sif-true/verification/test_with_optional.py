# Any copyright is dedicated to the Public Domain.
# http://creativecommons.org/publicdomain/zero/1.0/

from typing import Optional
from nagini_contracts.contracts import *


class CM:
    def __init__(self) -> None:
        pass

    def __enter__(self) -> int:
        return 1

    def __exit__(self, t: Optional[type], e: Optional[Exception], tb: Optional[object]) -> int:
        return 0


def with_known(cm: Optional[CM]) -> None:
    Requires(cm is not None)
    with cm as v:
        pass


def with_none(cm: Optional[CM]) -> None:
    #:: ExpectedOutput(expression.undefined:value.none)
    with cm as v:
        pass
