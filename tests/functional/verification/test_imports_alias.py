# Any copyright is dedicated to the Public Domain.
# http://creativecommons.org/publicdomain/zero/1.0/

from nagini_contracts.contracts import *
from resources.test_imports_alias_file import B, BAlias, Ints


def first(xs: Ints) -> int:
    Requires(Acc(list_pred(xs)) and len(xs) > 0)
    return xs[0]


def make() -> BAlias:
    return BAlias()


b = make()
assert isinstance(b, B)
#:: ExpectedOutput(assert.failed:assertion.false)
assert not isinstance(b, B)
