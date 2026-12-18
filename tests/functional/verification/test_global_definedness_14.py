# Any copyright is dedicated to the Public Domain.
# http://creativecommons.org/publicdomain/zero/1.0/

from typing import List


#:: ExpectedOutput(assert.failed:assertion.false)
def element(a: List[A]) -> int:  # noqa: F821
    return 12


class A:
    pass
