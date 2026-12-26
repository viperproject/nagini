# Any copyright is dedicated to the Public Domain.
# http://creativecommons.org/publicdomain/zero/1.0/

from dataclasses import dataclass, field
from typing import Dict
from nagini_contracts.contracts import *


def dict() -> Dict[int, int]:
    Ensures(Acc(dict_pred(Result())) and 1 in Result())
    return {1: 1}


@dataclass
class A:
    #:: ExpectedOutput(unsupported:default_factory that is not a builtin class)
    d: Dict[int, int] = field(default_factory=dict)
