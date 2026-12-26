# Any copyright is dedicated to the Public Domain.
# http://creativecommons.org/publicdomain/zero/1.0/

from dataclasses import dataclass
from typing import ClassVar

K = 1


@dataclass
#:: ExpectedOutput(unsupported:dataclass field x whose default is a name of the class body)
class ClassName:
    K: ClassVar[int] = 5
    x: int = K
