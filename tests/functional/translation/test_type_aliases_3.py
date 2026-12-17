# Any copyright is dedicated to the Public Domain.
# http://creativecommons.org/publicdomain/zero/1.0/

from nagini_contracts.contracts import *
from typing import TypeAlias


class B:
    pass


class A:
    #:: ExpectedOutput(invalid.program:local.type.alias)
    KB: TypeAlias = B
