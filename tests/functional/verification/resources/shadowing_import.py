# Any copyright is dedicated to the Public Domain.
# http://creativecommons.org/publicdomain/zero/1.0/

from nagini_contracts.contracts import *
from resources.shadowing_import_helpers import abs


@Pure
def exported() -> bool:
    return abs(-3) == 42
