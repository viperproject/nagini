# Any copyright is dedicated to the Public Domain.
# http://creativecommons.org/publicdomain/zero/1.0/

from typing import List, TypeAlias, TypeVar


class B:
    pass


BAlias = B
Bs = List[B]
BAnnotated: TypeAlias = B
T = TypeVar('T')


def make() -> BAlias:
    return BAlias()


def make_all() -> Bs:
    return [B()]


def make_annotated() -> BAnnotated:
    return BAnnotated()


def ident(x: T) -> T:
    return x


class D:
    def make(self) -> BAlias:
        return BAlias()


b = make()


#:: ExpectedOutput(assert.failed:assertion.false)
def make_c() -> CAlias:  # noqa: F821
    return C()


class C:
    pass


CAlias = C
