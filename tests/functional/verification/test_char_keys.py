# Any copyright is dedicated to the Public Domain.
# http://creativecommons.org/publicdomain/zero/1.0/

from nagini_contracts.contracts import *


def lookup() -> None:
    pairs = {')': '(', ']': '['}
    s = "x)"
    assert s[1] in pairs
    assert pairs[s[1]] == '('
    assert s[0] not in pairs
    #:: ExpectedOutput(assert.failed:assertion.false)
    assert s[0] in pairs


def scan(s: str) -> int:
    pairs = {')': 1, ']': 2}
    total = 0
    for char in s:
        Invariant(Acc(dict_pred(pairs)))
        Invariant(')' in pairs and ']' in pairs)
        if char in ')]':
            total += pairs[char]
    return total


def wrong(s: str) -> int:
    pairs = {')': 1}
    for char in s:
        Invariant(Acc(dict_pred(pairs)))
        Invariant(')' in pairs and ']' not in pairs)
        if char in ')]':
            #:: ExpectedOutput(application.precondition:assertion.false)
            return pairs[char]
    return 0


def in_set(s: str) -> None:
    Requires(len(s) > 0 and s[0] == 'a')
    vowels = {'a', 'e'}
    assert s[0] in vowels
