# Any copyright is dedicated to the Public Domain.
# http://creativecommons.org/publicdomain/zero/1.0/

from nagini_contracts.contracts import *


class MyException(Exception):
    pass


class MyKeyError(KeyError):
    pass


class MyInterrupt(BaseException):
    pass


def parent() -> int:
    Ensures(Result() == 1)
    try:
        raise ZeroDivisionError()
    except ArithmeticError:
        return 1


def parent_wrong() -> int:
    #:: ExpectedOutput(postcondition.violated:assertion.false)
    Ensures(Result() == 2)
    Exsures(ZeroDivisionError, True)
    try:
        raise ZeroDivisionError()
    except ArithmeticError:
        return 1


def declared_parent() -> None:
    Exsures(LookupError, True)
    raise KeyError()


def user_subclass() -> int:
    Ensures(Result() == 1)
    try:
        raise MyKeyError()
    except LookupError:
        return 1


def user_subclass_wrong() -> int:
    #:: ExpectedOutput(postcondition.violated:assertion.false)
    Ensures(Result() == 2)
    try:
        raise MyKeyError()
    except LookupError:
        return 1


def user_base_subclass() -> None:
    Ensures(False)
    Exsures(MyInterrupt, True)
    try:
        raise MyInterrupt()
    except Exception:
        pass


def user_base_subclass_caught() -> int:
    Ensures(Result() == 1)
    try:
        raise MyInterrupt()
    except BaseException:
        return 1


def alias() -> int:
    Ensures(Result() == 1)
    try:
        raise OSError()
    except IOError:
        return 1


def base(e: MyException) -> None:
    assert isinstance(e, BaseException)


def not_an_exception() -> None:
    Ensures(False)
    Exsures(KeyboardInterrupt, True)
    try:
        raise KeyboardInterrupt()
    except Exception:
        pass


def not_an_exception_wrong() -> None:
    Ensures(False)
    #:: ExpectedOutput(postcondition.violated:assertion.false)
    Exsures(KeyboardInterrupt, False)
    try:
        raise KeyboardInterrupt()
    except Exception:
        pass


def bare() -> int:
    Ensures(Result() == 1)
    try:
        raise KeyboardInterrupt()
    except:
        return 1


def bare_wrong() -> int:
    #:: ExpectedOutput(postcondition.violated:assertion.false)
    Ensures(Result() == 2)
    try:
        raise KeyboardInterrupt()
    except:
        return 1


def through_finally() -> None:
    #:: ExpectedOutput(postcondition.violated:assertion.false)
    Exsures(KeyboardInterrupt, False)
    try:
        raise KeyboardInterrupt()
    finally:
        pass
