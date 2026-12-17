# Any copyright is dedicated to the Public Domain.
# http://creativecommons.org/publicdomain/zero/1.0/

"""The module's docstring."""

from nagini_contracts.contracts import *


class A:
    __doc__ = 'the class attribute'

    @Pure
    def m(self) -> str:
        #:: ExpectedOutput(unsupported:name '__doc__')
        return __doc__
