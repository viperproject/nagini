"""
Copyright (c) 2026 ETH Zurich
This Source Code Form is subject to the terms of the Mozilla Public
License, v. 2.0. If a copy of the MPL was not distributed with this
file, You can obtain one at http://mozilla.org/MPL/2.0/.
"""


"""Service-level tests for verification options: --ignore-global,
--disable-branch-conditions, obligation auto-detection, per-request Viper
backend arguments, and include_viper."""

import threading

import pytest

from nagini_translation.lib import config
from nagini_translation.service import Refused


_TOPLEVEL_ASSERT_SRC = (
    "from nagini_contracts.contracts import *\n\n"
    "assert False\n"
)

_BRANCH_ERROR_SRC = (
    "from nagini_contracts.contracts import *\n\n"
    "def f(x: int) -> None:\n"
    "    if x > 0:\n"
    "        assert False\n"
)

_NO_OBLIGATIONS_SRC = (
    "from nagini_contracts.contracts import *\n\n"
    "def f(a: int) -> int:\n"
    "    Requires(a >= 0)\n"
    "    Ensures(Result() >= a)\n"
    "    return a\n"
)

_MUST_TERMINATE_OK_SRC = (
    "from nagini_contracts.contracts import *\n"
    "from nagini_contracts.obligations import MustTerminate\n\n"
    "def f(n: int) -> int:\n"
    "    Requires(MustTerminate(1))\n"
    "    return n\n"
)

_MUST_TERMINATE_BAD_SRC = (
    "from nagini_contracts.contracts import *\n"
    "from nagini_contracts.obligations import MustTerminate\n\n"
    "def rec(n: int) -> int:\n"
    "    Requires(MustTerminate(1))\n"
    "    return rec(n)\n"
)


_SLOW_THEN_FAILING_SRC = (
    "from nagini_contracts.contracts import *\n\n"
    "def slow(a: int, b: int, c: int, d: int) -> None:\n"
    "    Requires(a > 1 and b > 1 and c > 1 and d > 1)\n"
    + "".join("    Assert(a * b * c * d + {0} > a * b + {0})\n".format(i) for i in range(150))
    + "    Assert(a > 1000)\n"
)

_QUICK_FAILING_SRC = (
    "from nagini_contracts.contracts import *\n\n"
    "def quick(x: int) -> None:\n"
    "    Assert(x > 0)\n"
)


def _write(tmp_path, name, src):
    p = tmp_path / name
    p.write_text(src)
    return str(p)


# -- --ignore-global --------------------------------------------------------

def test_ignore_global_toggles_toplevel_verification(service, tmp_path):
    without = _write(tmp_path, "toplevel_a.py", _TOPLEVEL_ASSERT_SRC)
    with_ignore = _write(tmp_path, "toplevel_b.py", _TOPLEVEL_ASSERT_SRC)
    # By default the top-level statements are verified, so the false assert fails.
    result = service.verify(without)
    assert not result.success
    assert any(d.code == "assert.failed:assertion.false" for d in result.diagnostics)
    # With ignore_global, top-level statements are skipped, so it verifies.
    assert service.verify(with_ignore, ignore_global=True).success


# -- --disable-branch-conditions --------------------------------------------

def test_disable_branch_conditions_reported_then_suppressed(service, tmp_path):
    original = service.current_options()
    try:
        service.reconfigure(disable_branch_conditions=False)
        on = service.verify(_write(tmp_path, "bc_on.py", _BRANCH_ERROR_SRC))
        assert not on.success
        # The failing assert is under `if x > 0`, so the branch condition is
        # reported.
        assert any(d.branch_conditions for d in on.diagnostics)

        service.reconfigure(disable_branch_conditions=True)
        off = service.verify(_write(tmp_path, "bc_off.py", _BRANCH_ERROR_SRC))
        assert not off.success
        assert all(not d.branch_conditions for d in off.diagnostics)
    finally:
        service.reconfigure(
            disable_branch_conditions=original["disableBranchConditions"])


# -- obligation auto-detection ----------------------------------------------

def test_obligations_autodetected_per_program(service, tmp_path):
    # A program without obligations: the encoding is auto-detected as
    # unnecessary and it verifies.
    assert service.verify(
        _write(tmp_path, "no_obligations.py", _NO_OBLIGATIONS_SRC)).success

    # A program with a satisfiable MustTerminate obligation: the encoding must be
    # (re-)enabled -- not left disabled from the previous no-obligation program
    # -- and it verifies.
    assert service.verify(
        _write(tmp_path, "must_terminate_ok.py", _MUST_TERMINATE_OK_SRC)).success

    # A MustTerminate obligation that cannot hold (non-terminating recursion)
    # must fail -- which it can only detect if the obligation encoding is active.
    bad = service.verify(
        _write(tmp_path, "must_terminate_bad.py", _MUST_TERMINATE_BAD_SRC))
    assert not bad.success
    assert bad.diagnostics


# -- per-request viper args ---------------------------------------------------

def test_viper_args_reach_the_backend_command_line(service, tmp_path):
    original = service.current_options()
    try:
        service.reconfigure(disable_branch_conditions=True)
        # Baseline: the service-wide option suppresses branch conditions.
        off = service.verify(_write(tmp_path, "va_off.py", _BRANCH_ERROR_SRC))
        assert not off.success
        assert all(not d.branch_conditions for d in off.diagnostics)
        # Re-enabling the flag through per-request viper_args overrides it,
        # which proves the arguments end up on the backend command line.
        on = service.verify(
            _write(tmp_path, "va_on.py", _BRANCH_ERROR_SRC),
            viper_args=["--enableBranchconditionReporting"])
        assert not on.success
        assert any(d.branch_conditions for d in on.diagnostics)
    finally:
        service.reconfigure(
            disable_branch_conditions=original["disableBranchConditions"])


def test_viper_args_invalid_option_fails_cleanly(service, tmp_path):
    result = service.verify(
        _write(tmp_path, "va_bad.py", _NO_OBLIGATIONS_SRC),
        viper_args=["--no-such-silicon-option"])
    assert not result.success


def test_prover_out_of_memory_is_a_crash(service, tmp_path):
    path = _write(tmp_path, "oom.py", _NO_OBLIGATIONS_SRC)
    capped = ["--proverConfigArgs=memory_max_size=1", "--disableCaching"]
    result = service.verify(path, viper_args=capped)
    assert result.crashed and not result.success
    [diag] = result.diagnostics
    assert diag.code == "verifier.crashed"
    assert "memory limit of 1 MB" in diag.message
    # Plain diagnostics keep the backend's crash.
    config.plain_diagnostics = True
    try:
        plain = service.verify(path, viper_args=capped)
    finally:
        config.plain_diagnostics = False
    assert plain.crashed
    assert plain.diagnostics[0].code == "verifier.crashed"


_UNFINISHED_SRC = (
    "from nagini_contracts.contracts import *\n\n"
    "def quick(x: int) -> int:\n"
    "    Ensures(Result() == x + 1)\n"
    "    return x + 1\n\n"
    "def wrong(x: int) -> int:\n"
    "    Ensures(Result() > x + 1)\n"
    "    return x + 1\n\n"
    "def slow(a: int, b: int, c: int, n: int) -> None:\n"
    "    Requires(a > 0 and b > 0 and c > 0 and n > 2)\n"
    "    Requires(n < 6)\n"
    "    Assert(a * a * a * a * a + b * b * b * b * b != c * c * c * c * c"
    " or a * b * c * n * n != a * a * b + 7 * c * c * n)\n"
)


def test_members_of_a_finished_run(service, tmp_path):
    path = _write(tmp_path, "members_done.py", _UNFINISHED_SRC)
    result = service.verify(path, selected=["quick", "wrong"])
    assert result.members == {"quick": "passed", "wrong": "failed"}


def test_members_leave_out_the_methods_a_selection_only_calls(service, tmp_path):
    path = _write(tmp_path, "members_callee.py",
                  "from nagini_contracts.contracts import *\n\n"
                  "def helper(x: int) -> int:\n"
                  "    Ensures(Result() > x + 5)\n"
                  "    return x + 1\n\n"
                  "def shaky(x: int) -> int:\n"
                  "    Requires(10 // x > 0)\n"
                  "    return x\n\n"
                  "def user(x: int) -> int:\n"
                  "    Requires(0 < x and x < 10)\n"
                  "    return helper(x) + shaky(x)\n")
    assert service.verify(path).members == {"helper": "failed", "shaky": "failed",
                                            "user": "passed"}
    # Of the methods user calls only the contracts are checked: helper's body is
    # not, shaky's precondition is not well-formed.
    assert service.verify(path, selected=["user"]).members == {"shaky": "failed",
                                                               "user": "passed"}


def test_timeout_says_how_far_each_member_got(service, tmp_path):
    path = _write(tmp_path, "members_cut.py", _UNFINISHED_SRC)
    cut = ["--timeout=15", "--disableCaching"]
    result = service.verify(path, viper_args=cut)
    assert result.members == {"quick": "passed", "wrong": "failed", "slow": "inFlight"}
    # The error of the member that failed before the timeout is reported too.
    assert sorted(d.code for d in result.diagnostics) == [
        "TimeoutOccurred", "postcondition.violated:assertion.false"]
    assert not any(d.recorded_only for d in result.diagnostics)
    # With one verifier a second slow member is queued behind the first.
    two = _write(tmp_path, "members_queued.py",
                 _UNFINISHED_SRC + _UNFINISHED_SRC[_UNFINISHED_SRC.index("def slow("):]
                 .replace("def slow(", "def slow2(").replace("+ 7 *", "+ 9 *"))
    queued = service.verify(two, viper_args=cut + ["--numberOfParallelVerifiers=1"])
    assert sorted(queued.members[m] for m in ("slow", "slow2")) == ["inFlight", "notStarted"]
    # Plain diagnostics record that error for the archive only.
    config.plain_diagnostics = True
    try:
        plain = service.verify(path, viper_args=cut)
    finally:
        config.plain_diagnostics = False
    assert plain.members == result.members
    assert [d.code for d in plain.diagnostics if not d.recorded_only] == ["TimeoutOccurred"]
    assert [d.code for d in plain.diagnostics if d.recorded_only] == [
        "postcondition.violated:assertion.false"]


def test_a_request_with_other_backend_options_is_refused(service, tmp_path,
                                                        wait_until_in_flight):
    # Silicon's configuration is process-global: a job started next to one with
    # other options would change that job's per-check budget mid-run.
    slow = _write(tmp_path, "gate_slow.py", _SLOW_THEN_FAILING_SRC)
    quick = _write(tmp_path, "gate_quick.py", _QUICK_FAILING_SRC)
    results = {}

    def run(path, budget, token=None):
        results[path] = service.verify(path, viper_args=[
            "--assertTimeout=%d" % budget, "--smtStateOnError", "--disableCaching"],
            job_token=token)

    first = threading.Thread(target=run, args=(slow, 5000, "slow"))
    first.start()
    assert wait_until_in_flight(["slow"]), "the slow job did not start in time"
    with pytest.raises(Refused):
        run(quick, 500)
    run(quick, 5000)  # the same options run beside it
    first.join()
    run(quick, 500)
    budgets = lambda r: [d.debug["failingCheck"]["budgetMs"] for d in r.diagnostics]
    assert budgets(results[slow]) == [5000]
    assert budgets(results[quick]) == [500]


# -- selection ----------------------------------------------------------------

_PROPERTIES_SRC = (
    "from nagini_contracts.contracts import *\n\n"
    "class Cell:\n"
    "    def __init__(self) -> None:\n"
    "        self.v = 1\n"
    "        Ensures(Acc(self.v))\n\n"
    "    @property\n"
    "    def right(self) -> int:\n"
    "        Requires(Acc(self.v))\n"
    "        return self.v\n\n"
    "    @right.setter\n"
    "    def right(self, n: int) -> None:\n"
    "        Requires(Acc(self.v))\n"
    "        Ensures(Acc(self.v) and self.v == n)\n"
    "        self.v = n\n\n"
    "    @property\n"
    "    def wrong(self) -> int:\n"
    "        Ensures(Result() == 7)\n"
    "        return 1\n")


def test_a_selected_property_is_verified(service, tmp_path):
    path = _write(tmp_path, "props.py", _PROPERTIES_SRC)
    right = service.verify(path, selected=["Cell.right"])
    assert right.success
    wrong = service.verify(path, selected=["Cell.wrong"])
    assert not wrong.success and "wrong" in wrong.diagnostics[0].message


def test_a_selected_overriding_predicate_is_verified(service, tmp_path):
    path = _write(tmp_path, "family.py", (
        "from nagini_contracts.contracts import *\n\n"
        "class Cell:\n"
        "    def __init__(self) -> None:\n"
        "        self.v = 1\n"
        "        Ensures(Acc(self.v))\n\n"
        "    @Predicate\n"
        "    def inv(self) -> bool:\n"
        "        return Acc(self.v)\n\n"
        "class Sub(Cell):\n"
        "    @Predicate\n"
        "    def inv(self) -> bool:\n"
        "        return self.v > 0\n\n"
        "class Unframed(Cell):\n"
        "    def __init__(self) -> None:\n"
        "        self.w = 1\n\n"
        "    @Predicate\n"
        "    def inv(self) -> bool:\n"
        "        return self.w > 0\n"))
    for selected in ("Cell", "Sub.inv", "Unframed.inv"):
        result = service.verify(path, selected=[selected])
        assert not result.success and not result.translation_failed
        assert "Predicate inv might not be well-formed" in result.diagnostics[0].message


def test_a_selected_name_of_nothing_is_an_error(service, tmp_path):
    path = _write(tmp_path, "unknown.py", _PROPERTIES_SRC)
    for selected in (["nope"], ["Cell.right", "nope"]):
        result = service.verify(path, selected=selected)
        assert not result.success and result.translation_failed
        assert "nothing to verify is called nope" in result.diagnostics[0].message


# -- include_viper ------------------------------------------------------------

def test_include_viper_returns_translated_program(service, tmp_path):
    result = service.verify(_write(tmp_path, "iv.py", _NO_OBLIGATIONS_SRC),
                            include_viper=True)
    assert result.success
    assert "method" in result.viper_program
    # Off by default, and then absent from the serialized result.
    default = service.verify(_write(tmp_path, "iv2.py", _NO_OBLIGATIONS_SRC))
    assert default.viper_program is None
    assert "viperProgram" not in default.to_dict()
