# Any copyright is dedicated to the Public Domain.
# http://creativecommons.org/publicdomain/zero/1.0/


class B:
    pass


def defined(b: B | None) -> int:
    return 12


#:: ExpectedOutput(assert.failed:assertion.false)
def union(a: B | A) -> int:  # noqa: F821
    return 12


class A:
    pass
