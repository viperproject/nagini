# Any copyright is dedicated to the Public Domain.
# http://creativecommons.org/publicdomain/zero/1.0/


def cond() -> bool:
    return True


b = cond()
if b:
    class C:
        pass

#:: ExpectedOutput(assert.failed:assertion.false)
CAlias = C
