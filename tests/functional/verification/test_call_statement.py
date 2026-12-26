# Any copyright is dedicated to the Public Domain.
# http://creativecommons.org/publicdomain/zero/1.0/

from nagini_contracts.contracts import *


@Pure
def positive(x: int) -> bool:
    return x > 0


def unused_int(s: str) -> None:
    len(s)


def unused_bool(x: object) -> None:
    isinstance(x, int)
    positive(3)


def unused_ref(l: list[int]) -> None:
    Requires(Acc(list_pred(l)) and len(l) > 0)
    Ensures(Acc(list_pred(l)) and len(l) == Old(len(l)) - 1)
    l.pop()


def unused_in_loop(s: str) -> None:
    Exsures(ValueError, True)
    for ch in s:
        if not 0x20 <= ord(ch) <= 0x7E:
            ord(ch)
            raise ValueError()


def precondition_checked(s: str) -> None:
    #:: ExpectedOutput(application.precondition:assertion.false)
    ord(s)


def not_vacuous(s: str) -> None:
    len(s)
    #:: ExpectedOutput(assert.failed:assertion.false)
    assert False
