# Any copyright is dedicated to the Public Domain.
# http://creativecommons.org/publicdomain/zero/1.0/


class C:
    pass


def cond() -> bool:
    return True


b = cond()
if b:
    CAlias = C


#:: ExpectedOutput(assert.failed:assertion.false)
def f() -> CAlias:
    return C()
