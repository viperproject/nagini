# Any copyright is dedicated to the Public Domain.
# http://creativecommons.org/publicdomain/zero/1.0/

from dataclasses import dataclass

K = 1


@dataclass
#:: ExpectedOutput(unsupported:dataclass field x whose default is a name of the class body)
class PropertyName:
    @property
    def K(self) -> int:
        return 3

    x: object = K
