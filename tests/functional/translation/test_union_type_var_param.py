# Any copyright is dedicated to the Public Domain.
# http://creativecommons.org/publicdomain/zero/1.0/

from typing import Optional, TypeVar


U = TypeVar('U')


#:: ExpectedOutput(unsupported:type variable U that no parameter's type determines)
def f(val: Optional[U]) -> None:
    pass
