# Any copyright is dedicated to the Public Domain.
# http://creativecommons.org/publicdomain/zero/1.0/

from dataclasses import dataclass, field
from typing import Dict, List, Optional, Set
from nagini_contracts.contracts import *


@dataclass
class Graph:
    name: int
    nodes: List[int] = field(default_factory=list)
    labels: Dict[int, 'Graph'] = field(default_factory=dict)
    seen: Set[int] = field(default_factory=set)
    entry: Optional[int] = None


@dataclass(frozen=True)
class Frozen:
    labels: Dict[str, int] = field(default_factory=dict)
    seen: Set[int] = field(default_factory=set)


def test_empty() -> None:
    g = Graph(1)
    assert len(g.nodes) == 0 and len(g.labels) == 0 and len(g.seen) == 0
    assert 3 not in g.labels and 3 not in g.seen
    #:: ExpectedOutput(assert.failed:assertion.false)
    assert 3 in g.labels


def test_own() -> None:
    a = Graph(1)
    b = Graph(2)
    a.labels[3] = b
    a.seen.add(4)
    assert a.labels[3] is b and a.labels[3].name == 2
    assert 4 in a.seen
    assert 3 not in b.labels and 4 not in b.seen
    #:: ExpectedOutput(assert.failed:assertion.false)
    assert a.labels is b.labels


def test_given() -> None:
    d = {'a': 1}
    f = Frozen(d)
    g = Frozen(d, {5})
    f.labels['b'] = 2
    assert g.labels['b'] == 2 and f.labels is d
    assert 5 in g.seen and 5 not in f.seen
    #:: ExpectedOutput(assert.failed:assertion.false)
    assert 5 in f.seen
