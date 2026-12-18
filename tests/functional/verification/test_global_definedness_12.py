# Any copyright is dedicated to the Public Domain.
# http://creativecommons.org/publicdomain/zero/1.0/

from typing import List, Optional, Union


class B:
    pass


def defined(b: Union[B, None], bs: List[B]) -> Optional[B]:
    return None


def forward(a: Union['A', B], aa: List['A']) -> int:
    return 12


#:: ExpectedOutput(assert.failed:assertion.false)
def union(a: Union[A, B]) -> int:  # noqa: F821
    return 12


class A:
    pass
