# Any copyright is dedicated to the Public Domain.
# http://creativecommons.org/publicdomain/zero/1.0/

from nagini_contracts.contracts import *


def longer_than_the_subject(a: int, b: int, c: int) -> int:
    match (a, b), c:  #:: ExpectedOutput(unsupported:starred patterns not yet supported)
        case (x, *rest, y), z:
            return x
        case _:
            return 0
