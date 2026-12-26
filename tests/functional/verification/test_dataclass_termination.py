# Any copyright is dedicated to the Public Domain.
# http://creativecommons.org/publicdomain/zero/1.0/

from dataclasses import dataclass, field
from nagini_contracts.contracts import *
from nagini_contracts.obligations import MustTerminate


@dataclass(frozen=True)
class Frozen:
    x: int


@dataclass
class Mutable:
    x: int
    xs: list[int] = field(default_factory=list)


@dataclass
class Terminating:
    x: int

    def __post_init__(self) -> None:
        Requires(MustTerminate(1))


@dataclass
class Unbounded:
    x: int

    def __post_init__(self) -> None:
        pass


class PlainSub(Unbounded):
    pass


@dataclass
class DataSub(Unbounded):
    y: int


@dataclass
class Rejecting:
    x: int

    def __post_init__(self) -> None:
        Requires(False)


class RejectingSub(Rejecting):
    pass


def make_frozen(x: int) -> Frozen:
    Requires(MustTerminate(2))
    Ensures(Result().x == x)
    return Frozen(x)


def make_mutable(x: int) -> Mutable:
    Requires(MustTerminate(2))
    Ensures(Acc(Result().x) and Result().x == x)
    return Mutable(x)


def make_terminating(x: int) -> Terminating:
    Requires(MustTerminate(2))
    return Terminating(x)


def make_unbounded(x: int) -> Unbounded:
    Requires(MustTerminate(2))
    #:: ExpectedOutput(leak_check.failed:caller.has_unsatisfied_obligations)
    return Unbounded(x)


def make_without_obligation(x: int) -> Frozen:
    Ensures(Result().x == x)
    return Frozen(x)


def make_in_loop(n: int) -> None:
    Requires(MustTerminate(3))
    i = 0
    while i < n:
        Invariant(MustTerminate(n - i))
        f = Frozen(i)
        i += 1


def make_plain_sub(x: int) -> None:
    Requires(MustTerminate(2))
    #:: ExpectedOutput(leak_check.failed:caller.has_unsatisfied_obligations)
    PlainSub(x)


def make_data_sub(x: int) -> None:
    Requires(MustTerminate(2))
    #:: ExpectedOutput(leak_check.failed:caller.has_unsatisfied_obligations)
    DataSub(x, x)


def make_rejecting_sub(x: int) -> None:
    #:: ExpectedOutput(call.precondition:assertion.false)
    RejectingSub(x)


def make_with_smallest_measure(x: int) -> Frozen:
    Requires(MustTerminate(1))
    #:: ExpectedOutput(leak_check.failed:caller.has_unsatisfied_obligations)
    return Frozen(x)


def not_vacuous(x: int) -> None:
    Frozen(x)
    Mutable(x)
    #:: ExpectedOutput(assert.failed:assertion.false)
    assert False
