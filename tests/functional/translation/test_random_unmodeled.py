# Any copyright is dedicated to the Public Domain.
# http://creativecommons.org/publicdomain/zero/1.0/

from nagini_contracts.contracts import *
from typing import List
import random


def shuffled(xs: List[int]) -> None:
    Requires(list_pred(xs))
    #:: ExpectedOutput(unsupported:Unsupported builtin function 'shuffle'.)
    random.shuffle(xs)
