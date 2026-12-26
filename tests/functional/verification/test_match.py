"""
Copyright (c) 2019 ETH Zurich
This Source Code Form is subject to the terms of the Mozilla Public
License, v. 2.0. If a copy of the MPL was not distributed with this
file, You can obtain one at http://mozilla.org/MPL/2.0/.
"""
from typing import Optional, Tuple

from nagini_contracts.contracts import *


def match_true(x: bool) -> bool:
    Ensures(Result() == x)
    match x:
        case True:
            return True
        case False:
            return False


def match_true_postcond(x: bool) -> bool:
    Ensures(Implies(x == False, Result() == True))
    match x:
        case False:
            return True
        case _:
            return False


def match_true_wrong_postcond(x: bool) -> bool:
    #:: ExpectedOutput(postcondition.violated:assertion.false)
    Ensures(Implies(x == True, Result() == False))
    match x:
        case True:
            return True
        case _:
            return False


# bool is a subtype of int, so `x: int` could hold True (and True == 1).
# The isinstance guard is required to tell the verifier x is a plain int.
def int_one_does_not_match_true(x: int) -> int:
    Requires(not isinstance(x, bool))
    Requires(x == 1)
    Ensures(Result() == 0)
    match x:
        case True:
            return 1
        case _:
            return 0


def true_matches_true(x: bool) -> int:
    Requires(x == True)
    Ensures(Result() == 1)
    match x:
        case True:
            return 1
        case _:
            return 0


def match_value(x: int) -> int:
    Ensures(Result() == 0 or Result() == 1)
    match x:
        case 0:
            return 0
        case _:
            return 1


def match_value_postcond(x: int) -> int:
    Ensures(Result() == 0 or Result() == 1)
    Ensures(Implies(x == 0, Result() == 0))
    match x:
        case 0:
            return 0
        case _:
            return 1


def match_none(x: object) -> bool:
    Ensures(Result() == (x is None))
    match x:
        case None:
            return True
        case _:
            return False


def match_wildcard(x: int) -> int:
    Ensures(Result() == x)
    match x:
        case _:
            return x


def match_capture(x: int) -> int:
    Ensures(Result() == x)
    match x:
        case y:
            return y


def match_class_int(x: object) -> bool:
    Ensures(Result() == isinstance(x, int))
    match x:
        case int():
            return True
        case _:
            return False


def match_or(x: int) -> int:
    Ensures(Result() == 0 or Result() == x)
    Ensures(Implies(x == 0 or x == 1, Result() == 0))
    match x:
        case 0 | 1:
            return 0
        case _:
            return x


def match_guard(x: int) -> int:
    Ensures(Result() >= 0)
    match x:
        case y if y > 0:
            return y
        case _:
            return 0


def match_as(x: int) -> int:
    Ensures(Result() == x)
    match x:
        case int() as y:
            return y


def match_multi_case(x: int) -> int:
    Ensures(Result() >= 0)
    Ensures(Result() <= 2)
    match x:
        case 0:
            return 0
        case 1:
            return 1
        case _:
            return 2


# --- Soundness: wrong postconditions must be rejected ---

def match_value_wrong_postcond(x: int) -> int:
    Ensures(Result() == 0 or Result() == 1)
    #:: ExpectedOutput(postcondition.violated:assertion.false)
    Ensures(Implies(x == 0, Result() == 1))
    match x:
        case 0:
            return 0
        case _:
            return 1


def match_none_wrong_postcond(x: object) -> bool:
    #:: ExpectedOutput(postcondition.violated:assertion.false)
    Ensures(Result() == True)
    match x:
        case None:
            return True
        case _:
            return False


def match_guard_wrong_postcond(x: int) -> int:
    #:: ExpectedOutput(postcondition.violated:assertion.false)
    Ensures(Result() > 0)
    match x:
        case y if y > 0:
            return y
        case _:
            return 0


def match_or_wrong_postcond(x: int) -> int:
    #:: ExpectedOutput(postcondition.violated:assertion.false)
    Ensures(Implies(x == 1, Result() == 1))
    match x:
        case 0 | 1:
            return 0
        case _:
            return x


# --- Soundness: wrong postcondition for class pattern ---

def match_class_wrong_postcond(x: object) -> bool:
    #:: ExpectedOutput(postcondition.violated:assertion.false)
    Ensures(Result() == False)
    match x:
        case int():
            return True
        case _:
            return False


# --- Soundness: pattern conditions known inside case bodies ---

def match_value_cond_in_branch(x: int) -> None:
    match x:
        case 0:
            assert x == 0
        case _:
            pass


def match_value_cond_wrong_in_branch(x: int) -> None:
    match x:
        case 0:
            #:: ExpectedOutput(assert.failed:assertion.false)
            assert x == 1
        case _:
            pass


def match_capture_value_in_branch(x: int) -> None:
    match x:
        case y:
            assert y == x


def match_capture_value_wrong_in_branch(x: int) -> None:
    match x:
        case y:
            #:: ExpectedOutput(assert.failed:assertion.false)
            assert y != x


def match_class_cond_in_branch(x: object) -> None:
    match x:
        case int():
            assert isinstance(x, int)
        case _:
            pass


def match_class_cond_wrong_in_branch(x: object) -> None:
    match x:
        case int():
            #:: ExpectedOutput(assert.failed:assertion.false)
            assert not isinstance(x, int)
        case _:
            pass


def match_class_else_cond_in_branch(x: object) -> None:
    match x:
        case int():
            pass
        case _:
            assert not isinstance(x, int)


def match_class_else_cond_wrong_in_branch(x: object) -> None:
    match x:
        case int():
            pass
        case _:
            #:: ExpectedOutput(assert.failed:assertion.false)
            assert isinstance(x, int)


def match_none_cond_in_branch(x: object) -> None:
    match x:
        case None:
            assert x is None
        case _:
            pass


def match_guard_cond_in_branch(x: int) -> None:
    match x:
        case y if y > 0:
            assert y > 0
        case _:
            pass


# --- Definedness: variables defined only in some cases ---
#:: ExpectedOutput(carbon)(postcondition.violated:assertion.false)
def match_capture_undefined_after(x: int) -> int:
    match x:
        case 0:
            pass
        case y:
            pass
    #:: ExpectedOutput(expression.undefined:undefined.local.variable)
    return y


def match_capture_defined_in_all(x: int) -> int:
    Ensures(Result() >= 0)
    match x:
        case 0:
            y = 0
        case _:
            y = 1
    return y


# When a precondition makes one case unreachable, the verifier can prove that
# a variable bound only in the other case is always defined after the match.
def match_capture_guaranteed(x: int) -> int:
    Requires(x != 0)
    Ensures(Result() == x)
    match x:
        case 0:
            pass
        case y:
            pass
    return y


def match_madness() -> None:
    to_match = 1
    res = 0
    match to_match:
        case True:
            assert False
        case _:
            res = 7
    assert res == 7

def match_madness_2() -> None:
    to_match = True
    res = 0
    match to_match:
        case 1:
            res = 7
        case _:
            assert False
    assert res == 7

class Point:
    def __init__(self, x: int, y: int) -> None:
        self.x = x
        self.y = y
        Ensures(Acc(self.x) and Acc(self.y) and self.x is x and self.y is y)

def match_madness_3() -> None:
    p = Point(3,4)
    res = 0
    match 4:
        case p.x:
            assert False
        case p.y:
            res = 7
        case _:
            assert False
    assert res == 7

@Inline
def inlined_capture(x: int) -> int:
    match x:
        case 1:
            return 5
        case y:
            return y


def calls_inlined_capture() -> None:
    assert inlined_capture(3) == 3
    assert inlined_capture(1) == 5
    #:: ExpectedOutput(assert.failed:assertion.false)
    assert inlined_capture(4) == 3


# --- Guards: evaluated on the names the pattern binds, which stay bound ---

def match_guard_false_binds(x: int) -> int:
    Requires(x == 2)
    Ensures(Result() == 2)
    y = 0
    match x:
        case y if y > 3:
            return 7
        case _:
            return y


def match_guard_false_binds_wrong(x: int) -> int:
    Requires(x == 2)
    #:: ExpectedOutput(postcondition.violated:assertion.false)
    Ensures(Result() == 0)
    y = 0
    match x:
        case y if y > 3:
            return 7
        case _:
            return y


def match_guard_not_reached_does_not_bind(x: int) -> int:
    Requires(x == 2)
    Ensures(Result() == 5)
    y = 5
    match x:
        case 3 as y if y > 0:
            return 7
        case _:
            return y


def match_guard_class_attribute() -> None:
    y = 0
    p = Point(10, 4)
    res = 0
    match p:
        case Point(x=y) if y > 3:
            res = 1
        case _:
            res = 2
    assert res == 1


def match_guard_class_attribute_wrong() -> None:
    y = 0
    p = Point(10, 4)
    res = 0
    match p:
        case Point(x=y) if y > 3:
            res = 1
        case _:
            res = 2
    #:: ExpectedOutput(assert.failed:assertion.false)
    assert res == 2


def match_guards_in_order(x: int) -> int:
    Ensures(Implies(x > 10, Result() == 1))
    Ensures(Implies(x > 5 and x <= 10, Result() == 2))
    Ensures(Implies(x <= 5, Result() == 3))
    match x:
        case y if y > 10:
            return 1
        case y if y > 5:
            return 2
        case _:
            return 3


def match_guard_class_twice(x: object) -> int:
    Ensures(Implies(not isinstance(x, int), Result() == 1))
    match x:
        case int() as y if y > 3:
            return y
        case int() as y:
            return 0
        case _:
            return 1


# --- Tuple patterns ---

def match_tuple(a: int, b: int) -> int:
    Ensures(Implies(a == 0 and b == 0, Result() == 1))
    Ensures(Implies(a == 0 and b != 0, Result() == b))
    Ensures(Implies(a == 1 and b > 3, Result() == b + 1))
    Ensures(Implies(a == 1 and b <= 3, Result() == 9))
    Ensures(Implies(a != 0 and a != 1, Result() == 9))
    match a, b:
        case 0, 0:
            return 1
        case 0, b:
            return b
        case 1, c if c > 3:
            return c + 1
        case _, _:
            return 9


def match_tuple_wrong(a: int, b: int) -> int:
    #:: ExpectedOutput(postcondition.violated:assertion.false)
    Ensures(Implies(a == 0, Result() == 1))
    match a, b:
        case 0, 0:
            return 1
        case _, _:
            return 9


def match_tuple_guard_wrong(a: int, b: int) -> int:
    Requires(b == 5)
    #:: ExpectedOutput(postcondition.violated:assertion.false)
    Ensures(Implies(a == 1, Result() == 9))
    c = 0
    match a, b:
        case 1, c if c > 3:
            return c
        case _:
            return 9


def match_tuple_swap(a: int, b: int) -> Tuple[int, int]:
    Ensures(Result()[0] == Old(b) and Result()[1] == Old(a))
    match a, b:
        case b, a:
            return a, b


def match_tuple_parameter(t: Tuple[int, Tuple[Optional[int], str]]) -> str:
    Ensures(Implies(t[0] == 3 and t[1][0] is None, Result() == t[1][1]))
    Ensures(Implies(t[0] != 3, Result() == 'other'))
    match t:
        case [3, (None, s)]:
            return s
        case (3, (n, _)) if n is not None:
            return 'some'
        case _:
            return 'other'


def match_tuple_or(a: int, b: int) -> bool:
    Ensures(Result() == ((a == 1 or a == 2) and b == 3))
    match a, b:
        case 1 | 2, 3:
            return True
    return False


def match_tuple_capture_undefined_after(a: int, b: int) -> int:
    match a, b:
        case 0, c:
            pass
        case _:
            pass
    #:: ExpectedOutput(expression.undefined:undefined.local.variable)
    return c
