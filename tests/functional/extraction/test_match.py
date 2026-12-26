# Any copyright is dedicated to the Public Domain.
# http://creativecommons.org/publicdomain/zero/1.0/

from nagini_contracts.contracts import *
from typing import List


def regular_match(a: int, b: int) -> int:
    gi: GInt = 0
    match a, b:
        case 0, y if y > 3:
            gi = y
            return y
        case x, 0:
            gi = x
        case _:
            pass
    return a


def ghost_match(a: int, g: GInt) -> int:
    seen: GInt = 0
    match a, g:
        case 0, y if y > 3:
            seen = y
        case x, _:
            seen = x
    match a:
        case z if g > 0:
            seen = z
    return a


def ghost_matches_share_a_name(g: GInt, h: GInt) -> None:
    seen: GInt = 0
    match g:
        case y:
            seen = y
    match h:
        case y:
            seen = y


@Ghost
def in_ghost_function(a: int) -> int:
    match a:
        case y if y > 3:
            return y
        case _:
            return 0


def ghost_guards_share_a_name(a: int, b: int, g: GInt) -> int:
    seen: GInt = 0
    match a:
        case y if g > 0 and y > 0:
            seen = y
    match b:
        case y if g > 1:
            seen = y
    return a


def ghost_match_and_loop_share_a_name(g: GInt, gs: List[GInt]) -> None:
    match g:
        case y:
            pass
    for y in gs:
        pass


def regular_matches_share_a_name(a: int, b: int) -> int:
    match a:
        case y if y > 0:
            return y
    match b:
        case y:
            return y


def may_raise() -> None:
    Exsures(Exception, True)
    raise Exception()


def ghost_code_in_handler_uses_name(a: int, xs: List[int], g: GInt) -> int:
    seen: GInt = 0
    try:
        if g > 0:
            for z in xs:
                seen = z
            match a:
                case y:
                    seen = y
        may_raise()
    except Exception:
        seen = y + 1
    return a


@Ghost
def rebind_parameter(a: int, xs: List[int]) -> int:
    match xs[0]:
        case a:
            pass
    for a in xs:
        pass
    return a


def ghost_calls_with_builtins(xs: List[int], g: PSeq[int]) -> int:
    if len(g) > len(xs) and max(xs[0], 1) > 0:
        Assert(True)
    n: GInt = len(g) + abs(xs[0])
    ys = [x + 1 for x in xs]
    return len(ys)


def comprehension_and_ghost_code_share_a_name(xs: List[int], g: GInt, gs: List[GInt]) -> int:
    ys = [x for x in xs]
    zs = [z for z in xs]
    match g:
        case x:
            pass
    for z in gs:
        pass
    return len(ys) + len(zs)
