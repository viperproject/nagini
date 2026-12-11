from nagini_contracts.contracts import *
from resources.shadowing_import_helpers import abs


@Pure
def exported() -> bool:
    return abs(-3) == 42
