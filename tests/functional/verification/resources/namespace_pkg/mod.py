# Any copyright is dedicated to the Public Domain.
# http://creativecommons.org/publicdomain/zero/1.0/

from nagini_contracts.contracts import *


def inc(x: int) -> int:
    Ensures(Result() == x + 1)
    return x + 1
