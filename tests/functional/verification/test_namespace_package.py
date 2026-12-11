# Any copyright is dedicated to the Public Domain.
# http://creativecommons.org/publicdomain/zero/1.0/

# namespace_pkg and its sub have no __init__.py.
from nagini_contracts.contracts import *
import resources.namespace_pkg.mod
import resources.namespace_pkg.sub
from resources.namespace_pkg import mod, user as U
from resources.namespace_pkg.sub import deep
from resources.namespace_pkg.sub.deep import dec


def client() -> None:
    assert resources.namespace_pkg.mod.inc(1) == 2
    assert mod.inc(1) == 2
    assert U.inc_twice(1) == 3
    assert deep.dec(1) == 0 and dec(1) == 0
    #:: ExpectedOutput(assert.failed:assertion.false)
    assert U.inc_twice(1) == 4
