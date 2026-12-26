"""
Copyright (c) 2026 ETH Zurich
This Source Code Form is subject to the terms of the Mozilla Public
License, v. 2.0. If a copy of the MPL was not distributed with this
file, You can obtain one at http://mozilla.org/MPL/2.0/.
"""


import asyncio
import copy
import json
import os
import sys
import tempfile

from types import SimpleNamespace

import pytest

pytest.importorskip("mcp")

from mcp.server.mcpserver.exceptions import ToolError
from mcp.server.mcpserver.tools import Tool

from nagini_translation import mcp_server
from nagini_translation.lib import config
from nagini_translation.lib.errors.messages import INVALID_PROGRAM_MESSAGES


_DIAG_KEYS = {"file", "startLine", "startCol", "endLine", "endCol", "severity",
              "code", "source", "message"}


def _tool_result_payload(result):
    """Extract the JSON dict a tool returned from an MCP CallToolResult."""
    structured = getattr(result, "structuredContent", None)
    if isinstance(structured, dict):
        return structured
    for content in result.content:
        if getattr(content, "type", None) == "text":
            return json.loads(content.text)
    raise AssertionError("no textual content in tool result")


def _run_stdio_smoke(pass_file, record_dir):
    """Drive the server as a real MCP client would: spawn it as a subprocess and
    talk to it over stdio. Returns (tool names, verify result, server stderr)."""
    from mcp import ClientSession, StdioServerParameters
    from mcp.client.stdio import stdio_client

    params = StdioServerParameters(
        command=sys.executable,
        args=["-m", "nagini_translation.mcp_server", "--log", "WARNING",
              "--record-dir", record_dir],
        # Inherit the parent environment so JAVA_HOME / jar paths reach the JVM,
        # just as an MCP client is expected to pass them through.
        env=dict(os.environ),
    )

    async def _go(errlog):
        async with stdio_client(params, errlog=errlog) as (read, write):
            async with ClientSession(read, write) as session:
                await asyncio.wait_for(session.initialize(), timeout=180)
                tools = await session.list_tools()
                names = {tool.name for tool in tools.tools}
                result = await asyncio.wait_for(
                    session.call_tool("verify_file", {"path": pass_file},
                                      meta={"client/callId": "call-1"}),
                    timeout=300)
                return names, result

    with tempfile.TemporaryFile(mode="w+") as errlog:
        names, result = asyncio.run(_go(errlog))
        errlog.seek(0)
        server_stderr = errlog.read()
    return names, result, server_stderr


def test_stdio_transport_end_to_end_and_clean_shutdown(pass_file, tmp_path):
    # Integration smoke test over the actual stdio transport and process
    # lifecycle (the in-process tool-call tests below never exercise those).
    # Starts its own JVM/ViperServer, so it is skipped if that is unavailable.
    pytest.importorskip("mcp.client.stdio")
    try:
        names, result, server_stderr = _run_stdio_smoke(pass_file, str(tmp_path))
    except Exception as e:  # pragma: no cover - environment dependent
        pytest.skip("MCP stdio server could not be started: {}".format(e))

    # The full tool surface is advertised over the wire.
    assert {"verify_file", "verify_method", "verify_snippet",
            "configure", "cancel", "flush_cache"}.issubset(names)

    # A structured result round-trips through the transport, not just in-process.
    payload = _tool_result_payload(result)
    assert payload["success"] is True
    assert payload["diagnostics"] == []

    # The request's _meta is recorded with the attempt.
    with open(tmp_path / "attempt-0001" / "meta.json") as f:
        assert json.load(f)["requestMeta"] == {"client/callId": "call-1"}

    # Closing the client pipe shuts the server down cleanly; in particular it
    # must not trip the "I/O operation on closed file" flush error on exit.
    assert "I/O operation on closed file" not in server_stderr
    assert "Traceback (most recent call last)" not in server_stderr


def test_verify_file_reports_structured_failure(service, fail_file):
    mcp_server._service = service
    result = asyncio.run(mcp_server.verify_file(fail_file))
    assert result["success"] is False
    assert result["diagnostics"]
    diag = result["diagnostics"][0]
    assert _DIAG_KEYS.issubset(diag.keys())
    assert "postcondition" in diag["code"]
    assert diag["startLine"] == 5  # Nagini-native 1-indexed line


def test_verify_file_success(service, pass_file):
    mcp_server._service = service
    result = asyncio.run(mcp_server.verify_file(pass_file))
    assert result["success"] is True
    assert result["diagnostics"] == []


def test_verify_method_restricts_to_one_method(service, fail_file):
    mcp_server._service = service
    result = asyncio.run(mcp_server.verify_method(fail_file, "add"))
    assert "success" in result
    assert "diagnostics" in result


def test_verify_method_excludes_error_outside_selection(service, mixed_file):
    """Selecting a method must ignore verification errors in other methods."""
    mcp_server._service = service
    # Baseline: verifying the whole file surfaces the error in `failing`.
    full = asyncio.run(mcp_server.verify_file(mixed_file))
    assert full["success"] is False
    assert any("postcondition" in d["code"] for d in full["diagnostics"])
    # Selecting only the correct method excludes the error in `failing`.
    ok = asyncio.run(mcp_server.verify_method(mixed_file, "passing"))
    assert ok["success"] is True
    assert ok["diagnostics"] == []
    # Selecting the faulty method still reports its error.
    bad = asyncio.run(mcp_server.verify_method(mixed_file, "failing"))
    assert bad["success"] is False
    assert any("postcondition" in d["code"] for d in bad["diagnostics"])


def test_verify_snippet_inline_code(service, pass_src):
    mcp_server._service = service
    result = asyncio.run(mcp_server.verify_snippet(pass_src))
    assert result["success"] is True


def test_verify_snippet_inline_failure(service, fail_src):
    mcp_server._service = service
    result = asyncio.run(mcp_server.verify_snippet(fail_src))
    assert result["success"] is False
    assert any("postcondition" in d["code"] for d in result["diagnostics"])


def _full_and_plain(src):
    """The one diagnostic of the snippet, with full and with plain diagnostics."""
    [full] = asyncio.run(mcp_server.verify_snippet(src))["diagnostics"]
    config.plain_diagnostics = True
    try:
        [plain] = asyncio.run(mcp_server.verify_snippet(src))["diagnostics"]
    finally:
        config.plain_diagnostics = False
    assert plain["code"] == full["code"]
    return full, plain


def test_library_precondition_failure_reports_its_error_message(service):
    mcp_server._service = service
    full, plain = _full_and_plain(
        "def f() -> None:\n"
        "    l = [1, 2, 3]\n"
        "    l[-1] = 0\n")
    assert full["code"] == "call.precondition:assertion.false"
    assert full["reason"] == plain["reason"] == "List index may be negative."
    assert os.path.basename(full["reasonFile"]) == "list.sil"
    assert not {"reasonPosition", "reasonFile"} & plain.keys()


def test_library_precondition_failure_reports_its_explanation_unless_plain(service):
    mcp_server._service = service
    full, plain = _full_and_plain(
        "def f() -> None:\n"
        "    l = [1, 2, 3]\n"
        "    del l[-1]\n")
    assert full["code"] == "call.precondition:assertion.false"
    assert full["reason"] == "List index may be negative."
    assert plain["reason"] == ""


def test_invalid_program_reports_its_message_and_unless_plain_its_explanation(service):
    mcp_server._service = service
    full, plain = _full_and_plain(
        "from nagini_contracts.contracts import *\n\n"
        "@Ghost\n"
        "def f(i: int) -> None:\n"
        "    assert i == 0\n")
    assert full["message"] == plain["message"] == (
        "Invalid program: Use the Assert contract function when working with ghost elements.")
    full, plain = _full_and_plain(
        "from nagini_contracts.contracts import *\n\n"
        "def f(x: int) -> None:\n"
        "    Requires(Old(x) > 0)\n")
    assert full["message"].startswith("Invalid program: Old() appears in a precondition.")
    assert plain["message"] == "Invalid program: invalid.contract.call"
    full, plain = _full_and_plain(
        "from nagini_contracts.contracts import *\n\n"
        "@Pure\n"
        "def f(x: int) -> int:\n"
        "    Ensures(Result() == Old(x))\n"
        "    return x\n")
    assert full["message"] == "Invalid program: " + INVALID_PROGRAM_MESSAGES["old.in.pure"]
    assert plain["message"] == "Invalid program: old.in.pure"


def test_library_permission_failure_names_the_access_unless_plain(service):
    mcp_server._service = service
    full, plain = _full_and_plain(
        "from typing import List\n"
        "from nagini_contracts.contracts import *\n\n"
        "def f(a: List[int], b: List[int]) -> None:\n"
        "    Requires(Acc(list_pred(a)) and Acc(list_pred(b), 1/200))\n"
        "    a.extend(b)\n")
    assert full["code"] == "call.precondition:insufficient.permission"
    assert full["reason"] == ("There might be insufficient permission: "
                              "list_extend requires Acc(list_pred(other), 1/100).")
    assert plain["reason"] == "There might be insufficient permission."


def test_translation_error_in_an_imported_module_names_its_file(service, tmp_path):
    mcp_server._service = service
    helper = tmp_path / "helper.py"
    helper.write_text(
        "def total(xs: list[int]) -> int:\n"
        "    s = 0\n\n\n"
        "    async def inner() -> None:\n"
        "        pass\n"
        "    return s\n")
    main = tmp_path / "main.py"
    main.write_text(
        "from helper import total\n\n\n"
        "def main() -> int:\n"
        "    return total([1])\n")
    result = asyncio.run(mcp_server.verify_file(str(main), base_dir=str(tmp_path)))
    [diag] = result["diagnostics"]
    assert diag["code"] == "unsupported"
    assert (diag["file"], diag["startLine"], diag["endLine"]) == (str(helper), 5, 6)


def test_an_exception_group_is_unsupported(service):
    mcp_server._service = service
    result = asyncio.run(mcp_server.verify_snippet(
        "def f() -> None:\n"
        "    raise ExceptionGroup('', [ValueError()])\n"))
    [diag] = result["diagnostics"]
    assert (diag["code"], diag["message"]) == ("unsupported", "Not supported: exception groups")


def test_flush_cache_and_cancel_are_callable(service):
    mcp_server._service = service
    assert mcp_server.flush_cache() == {"flushed": True}
    cancelled = mcp_server.cancel()
    assert cancelled["cancelled"] is True


def test_options_to_kwargs_maps_and_filters():
    from nagini_translation.service import options_to_kwargs
    kw = options_to_kwargs({"verifier": "carbon", "intBitopsSize": 16,
                            "z3Path": None, "unknownKey": 1})
    assert kw == {"verifier_backend": "carbon", "int_bitops_size": 16}
    assert options_to_kwargs(None) == {}


def test_configure_switches_backend_and_service_stays_usable(service, pass_src):
    mcp_server._service = service
    try:
        assert mcp_server.configure({"verifier": "carbon"})["verifier"] == "carbon"
        assert mcp_server.configure({"verifier": "silicon"})["verifier"] == "silicon"
    finally:
        # Restore the shared session service for other tests.
        service.reconfigure(verifier_backend="silicon")
    # Verification still works after reconfiguration.
    result = asyncio.run(mcp_server.verify_snippet(pass_src))
    assert result["success"] is True


def test_configure_ignores_unknown_and_null_options(service):
    mcp_server._service = service
    effective = mcp_server.configure({"unknownKey": 1, "z3Path": None})
    # Returns the effective configuration without error; nothing changed.
    assert effective["verifier"] == "silicon"


def test_configure_reload_option_then_verify(service, pass_file, fail_file):
    # A reload-triggering option via the configure tool, then verification still
    # produces correct results.
    mcp_server._service = service
    original = service.current_options()
    try:
        effective = mcp_server.configure({"intBitopsSize": 16})
        assert effective["intBitopsSize"] == 16
        assert asyncio.run(mcp_server.verify_file(pass_file))["success"] is True
        assert asyncio.run(mcp_server.verify_file(fail_file))["success"] is False
    finally:
        service.reconfigure(int_bitops_size=original["intBitopsSize"])



def test_configure_mypy_path_finds_imported_module(service, tmp_path):
    mcp_server._service = service
    lib = tmp_path / "lib"
    lib.mkdir()
    (lib / "on_path.py").write_text("def five() -> int:\n    return 5\n")
    main = tmp_path / "main.py"
    main.write_text("import on_path\n\n\ndef f() -> int:\n    return on_path.five()\n")
    original = config.mypy_path
    try:
        assert mcp_server.configure({"mypyPath": str(lib)})["mypyPath"] == str(lib)
        assert asyncio.run(mcp_server.verify_file(str(main)))["success"] is True
    finally:
        config.mypy_path = original


_TOPLEVEL_ASSERT_SRC = (
    "from nagini_contracts.contracts import *\n\nassert False\n"
)
_BRANCH_ERROR_SRC = (
    "from nagini_contracts.contracts import *\n\n"
    "def f(x: int) -> None:\n    if x > 0:\n        assert False\n"
)


def test_verify_ignore_global_via_tool(service):
    mcp_server._service = service
    # Top-level statements verified by default -> the false assert fails.
    assert asyncio.run(mcp_server.verify_snippet(_TOPLEVEL_ASSERT_SRC))["success"] is False
    # ignore_global param skips them -> verifies.
    assert asyncio.run(
        mcp_server.verify_snippet(_TOPLEVEL_ASSERT_SRC, ignore_global=True))["success"] is True


def test_verify_viper_args_and_include_viper_via_tool(service, pass_src):
    mcp_server._service = service
    result = asyncio.run(mcp_server.verify_snippet(
        pass_src, viper_args=["--timeout=300"], include_viper=True))
    assert result["success"] is True
    assert "method" in result["viperProgram"]
    # The (large) Viper program is only included on request.
    assert "viperProgram" not in asyncio.run(mcp_server.verify_snippet(pass_src))


def test_configure_disable_branch_conditions_via_tool(service):
    mcp_server._service = service
    original = service.current_options()
    try:
        mcp_server.configure({"disableBranchConditions": False})
        on = asyncio.run(mcp_server.verify_snippet(_BRANCH_ERROR_SRC))
        assert on["success"] is False
        assert any(d["branchConditions"] for d in on["diagnostics"])

        mcp_server.configure({"disableBranchConditions": True})
        off = asyncio.run(mcp_server.verify_snippet(_BRANCH_ERROR_SRC))
        assert off["success"] is False
        assert all(not d["branchConditions"] for d in off["diagnostics"])
    finally:
        service.reconfigure(
            disable_branch_conditions=original["disableBranchConditions"])


def test_a_timeout_the_clients_limit_cannot_hold_is_refused(service, pass_src, monkeypatch):
    mcp_server._service = service
    monkeypatch.setenv(mcp_server.TOOL_TIMEOUT_ENV, "120000")  # 60 s with the hard-wall grace
    call = lambda timeout: asyncio.run(
        mcp_server.verify_snippet(pass_src, viper_args=["--timeout=%d" % timeout]))
    with pytest.raises(ToolError, match="at most 60 seconds.*asks for 61"):
        call(61)
    with pytest.raises(ToolError, match="asks for no limit"):
        call(0)
    assert call(60)["success"]
    assert asyncio.run(mcp_server.verify_snippet(pass_src))["success"]


def test_plain_tools_hide_the_viper_level_parameters_and_take_them():
    for tool in (mcp_server.verify_file, mcp_server.verify_method, mcp_server.verify_snippet):
        full, plain = Tool.from_function(tool), Tool.from_function(mcp_server._plain_tool(tool))
        assert set(plain.parameters["properties"]) == \
            set(full.parameters["properties"]) - set(mcp_server.PLAIN_HIDDEN)
        assert "viper_args" in plain.parameters["properties"]
        assert set(plain.fn_metadata.arg_model.model_fields) == \
            set(full.fn_metadata.arg_model.model_fields)
        assert not any(name in plain.description for name in mcp_server.PLAIN_HIDDEN)
        # The tools name no backend argument: the skills and the README do.
        for t in (full, plain):
            assert not any(flag in t.description + str(t.parameters)
                           for flag in ("--timeout", "assertTimeout", "disableCaching"))


def test_an_oversized_result_keeps_the_heap_and_the_excerpt():
    size = mcp_server._RESULT_BUDGET
    debug = {
        "failedAssertion": "x@1@01 == y@2@01", "reasonUnknown": "(incomplete quantifiers)",
        "quantifiers": [{"vars": ["i"], "triggers": [["f(i)"]], "body": "x@1@01 " * size}],
        "state": {"store": "x -> x@1@01", "heap": ["C(x@1@01) # W"], "oldHeaps": {"old": []}},
        "viperExcerpt": {"member": "m", "kind": "method", "viper": "v" * 10_000, "quantified": []}}

    def slim(**fields):
        result = {"success": False, "diagnostics": [{"debug": {**copy.deepcopy(debug), **fields}}]}
        [diagnostic] = mcp_server._slim_debug(result)["diagnostics"]
        assert mcp_server._size(result) <= size
        return diagnostic["debug"]

    slimmed = slim()
    assert slimmed["state"] == debug["state"]
    assert slimmed["viperExcerpt"] == debug["viperExcerpt"]
    [quantifier] = slimmed["quantifiers"]
    assert quantifier["triggers"] == [["f(i)"]] and len(quantifier["body"]) < 500

    slimmed = slim(viperExcerpt={**debug["viperExcerpt"], "viper": "v" * 2 * size})
    assert slimmed["state"]["heap"] == debug["state"]["heap"]
    assert slimmed["viperExcerpt"]["viper"].startswith("v" * 20_000)
    assert {"quantifiers", "state.oldHeaps"} <= slimmed["omitted"].keys()


def test_inspect_fits_large_texts_and_heaps_and_says_what_is_cut(tmp_path, monkeypatch):
    lines = ["line %d" % i for i in range(20_000)]
    heap = ["C(x@%d@01) # W" % i for i in range(10_000)]
    debug = {"viperExcerpt": {"viper": "\n".join(lines)}, "state": {"oldHeaps": {"old": heap}}}
    (tmp_path / "1").mkdir()
    (tmp_path / "1" / "result.json").write_text(json.dumps({"diagnostics": [{"debug": debug}]}))
    monkeypatch.setattr(mcp_server, "_service", SimpleNamespace(record_dir=str(tmp_path)))

    def inspect(field, **kwargs):
        out = mcp_server.inspect(str(tmp_path / "1"), fields=[field], **kwargs)
        assert mcp_server._size(out) <= mcp_server._RESULT_BUDGET
        [(name, value)] = out["fields"].items()
        assert name in out["omitted"]
        return value

    assert len(inspect("viperExcerpt.viper")) > mcp_server._EXCERPT_CHARS
    assert inspect("viperExcerpt.viper", contains="line 15000").startswith("line 15000\n")
    assert inspect("viperExcerpt.viper", contains="line 99999") == ""
    assert inspect("state.oldHeaps")[-1] == heap[-1]
