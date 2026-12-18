# Any copyright is dedicated to the Public Domain.
# http://creativecommons.org/publicdomain/zero/1.0/

from typing import Dict

from nagini_contracts.contracts import *


def g(a: int, b: int = 0) -> int:
    return a + b


def f(d: Dict[str, int]) -> int:
    #:: ExpectedOutput(unsupported:unpacking a dict into keyword arguments)
    return g(1, **d)
