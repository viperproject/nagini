# Any copyright is dedicated to the Public Domain.
# http://creativecommons.org/publicdomain/zero/1.0/

from nagini_contracts.contracts import *
from . import mod


def inc_twice(x: int) -> int:
    Ensures(Result() == x + 2)
    return mod.inc(mod.inc(x))
