# Any copyright is dedicated to the Public Domain.
# http://creativecommons.org/publicdomain/zero/1.0/

from nagini_contracts.contracts import *
from enum import IntEnum
from resources import enum_same_name


class Color(IntEnum):
    RED = 0
    BLACK = 1 + 1


assert Color.RED == 0
assert Color.BLACK == 2
assert isinstance(Color.RED, Color)

assert enum_same_name.Color.RED == 5

LIMIT = 3
assert LIMIT == 3

#:: ExpectedOutput(assert.failed:assertion.false)
assert False
