# Any copyright is dedicated to the Public Domain.
# http://creativecommons.org/publicdomain/zero/1.0/

from dataclasses import dataclass

M = 1


@dataclass
class Reassigned:
    #:: ExpectedOutput(unsupported:dataclass field default that is not a variable assigned exactly once)
    x: int = M


M = 2
