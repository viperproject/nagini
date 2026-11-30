# Any copyright is dedicated to the Public Domain.
# http://creativecommons.org/publicdomain/zero/1.0/

from typing import Callable


def apply(f: Callable, x: int) -> int:
    #:: ExpectedOutput(assert.failed:assertion.false)
    assert x > 0
    return x
