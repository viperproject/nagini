# Any copyright is dedicated to the Public Domain.
# http://creativecommons.org/publicdomain/zero/1.0/

from typing import Optional, TypeVar


class A:
    pass


T = TypeVar('T', bound=Optional[A])


#:: ExpectedOutput(unsupported:type variable T whose bound is a union)
def ident(x: T) -> T:
    return x
