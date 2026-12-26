# Any copyright is dedicated to the Public Domain.
# http://creativecommons.org/publicdomain/zero/1.0/

from typing import Dict


def keys(d: Dict[int, int]) -> int:
    #:: ExpectedOutput(unsupported:unpacking a value of type dict)
    a, b = d
    return a
