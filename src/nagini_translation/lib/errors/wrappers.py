"""
Copyright (c) 2019 ETH Zurich
This Source Code Form is subject to the terms of the Mozilla Public
License, v. 2.0. If a copy of the MPL was not distributed with this
file, You can obtain one at http://mozilla.org/MPL/2.0/.
"""

"""Wrappers for Scala error objects."""


import functools
import os

from typing import Any, List, NamedTuple, Optional

import jpype

from nagini_translation.lib import config
from nagini_translation.lib.constants import BUILTIN_PREDICATE_FIELDS
from nagini_translation.lib.errors.messages import (
    ERRORS,
    REASONS,
    REQUIRED_PERMISSION,
    VAGUE_REASONS,
)
from nagini_translation.lib.errors.rules import Rules


class TranslationError(NamedTuple):
    """
    An error that stops the translation (invalid program, unsupported, type
    error). ``line`` is 1-based and ``col`` a 0-based column (the Python AST
    ``col_offset`` convention, which is also what Nagini stores in Viper
    positions); the end is exclusive and there if known. Without a line the
    error has no position.
    """
    file: str
    line: Optional[int]
    col: int
    end_line: Optional[int]
    end_col: Optional[int]
    message: str
    code: str

    def string(self, ide_mode: bool) -> str:
        """
        In IDE mode this mirrors the layout produced for verification errors
        by :meth:`Error.string` (``file:line:col:line_end:col_end: error:
        message``), so an IDE/LSP frontend can parse translation and
        verification errors uniformly; it emits ``col + 1`` to match the
        columns Viper reports. Without IDE mode it is ``message (file@line.col)``
        with the file's base name, as Viper gives it.
        """
        if self.line is None:
            return self.message
        if ide_mode:
            return '{0}:{1}:{2}:{3}:{4}: error: {5}'.format(
                self.file, self.line, self.col + 1,
                self.line if self.end_line is None else self.end_line,
                (self.col if self.end_col is None else self.end_col) + 1,
                self.message)
        return '{0} ({1}@{2}.{3})'.format(
            self.message, os.path.basename(self.file), self.line, self.col)


def _class_tag(name: str) -> 'scala.reflect.ClassTag':
    return jpype.JClass('scala.reflect.ClassTag').apply(jpype.JClass(name))


def annotation(node: 'ast.Node', key: str) -> Optional[str]:
    """The first value of the node's annotation with the given key, if it has one."""
    info = node.info().getUniqueInfo(_class_tag('viper.silver.ast.AnnotationInfo'))
    if info.isDefined() and info.get().values().contains(key):
        return str(info.get().values().get(key).get().head())
    return None


@functools.lru_cache(maxsize=None)
def _source_lines(file: str) -> List[str]:
    with open(file) as f:
        return f.read().splitlines()


def _source_text(node: 'viper.silver.parser.PNode') -> Optional[str]:
    """The source text of a parse node that lies on one line."""
    start, end = node.pos()._1(), node.pos()._2()
    if start.line() != end.line():
        return None
    line = _source_lines(str(start.file()))[start.line() - 1]
    return line[start.column() - 1:end.column() - 1]


def required_permission(node: 'ast.Node') -> Optional[str]:
    """
    For the location of a clause acc(x.f, a) of a method m of the library, where
    f is the field of a built-in predicate p: the reason that names the access
    Acc(p(x), a) m requires.
    """
    info = node.info().getUniqueInfo(_class_tag('viper.silver.ast.SourcePNodeInfo'))
    if not info.isDefined():
        return None
    location = info.get().sourcePNode()
    predicates = {field: pred for pred, field in BUILTIN_PREDICATE_FIELDS.items()}
    if (not isinstance(location, jpype.JClass('viper.silver.parser.PFieldAccess')) or
            str(location.idnref().name()) not in predicates):
        return None
    clause = location.getAncestor(_class_tag('viper.silver.parser.PAccPred'))
    method = location.getAncestor(_class_tag('viper.silver.parser.PMethod'))
    if not (clause.isDefined() and method.isDefined() and clause.get().loc().equals(location)):
        return None
    perm = clause.get().permExp()
    receiver = _source_text(location.rcv())
    amount = _source_text(perm.get()) if perm.isDefined() else ''
    if receiver is None or amount is None:
        return None
    access = '{}({})'.format(predicates[str(location.idnref().name())], receiver)
    return REQUIRED_PERMISSION.format(
        method=method.get().idndef().name(),
        access='Acc({})'.format(access + (', ' + amount if amount else '')))


class Position:
    """Wrapper around ``AbstractSourcePosition``."""

    def __init__(self, position: 'ast.AbstractSourcePosition') -> None:
        self._position = position
        if hasattr(position, 'id'):
            self.node_id = position.id()
        else:
            self.node_id = None

    # Errors surfaced for internal verifier exceptions carry ``NoPosition``,
    # which has none of the accessors below — every property must degrade
    # instead of raising while an error is being rendered.

    @property
    def file_name(self) -> str:
        """Return ``file``."""
        if not hasattr(self._position, 'file'):
            return '<no position>'
        return self._position.file().toString()

    @property
    def line(self) -> int:
        """Return ``start.line``."""
        if not hasattr(self._position, 'line'):
            return 0
        return self._position.line()

    @property
    def column(self) -> int:
        """Return ``start.column``."""
        if not hasattr(self._position, 'column'):
            return 0
        return self._position.column()

    @property
    def line_end(self) -> int:
        """Return ``end.line``."""
        if hasattr(self._position, 'end') and self._position.end().isDefined():
            return self._position.end().get().line()
        return self.line

    @property
    def column_end(self) -> int:
        """Return ``end.column``."""
        if hasattr(self._position, 'end') and self._position.end().isDefined():
            return self._position.end().get().column()
        return self.column

    def __str__(self) -> str:
        return str(self._position)


class Reason:
    """Wrapper around ``AbstractErrorReason``."""

    def __init__(self, reason_id: str, reason: 'AbstractErrorReason',
                 node: 'ast.Node' = None, vias: List[Any] = None,
                 reason_string: str = None) -> None:
        self._reason = reason
        self._node = node
        self._reason_string = reason_string
        self.identifier = reason_id
        self.vias = vias
        self.offending_node = reason.offendingNode()
        self.position = Position(self.offending_node.pos())

    def __str__(self) -> str:
        return self.string(False)

    def _library_explanation(self) -> Optional[str]:
        """
        What the library's contract says about a reason in it: the message of
        its @error annotation, and unless diagnostics are plain, that of its
        @explanation annotation (the messages upstream Nagini does not have) or
        for missing permission the access it requires.
        """
        try:
            error = annotation(self.offending_node, 'error')
            if error is not None or config.plain_diagnostics:
                return error
            error = annotation(self.offending_node, 'explanation')
            if error is None and self.identifier == 'insufficient.permission':
                return required_permission(self.offending_node)
            return error
        except Exception:
            return None  # a formatter must never turn an error into a crash

    def string(self, show_viper_reason: bool) -> str:
        """
        Creates a string representation of this reason including a reference to the Python
        AST node that caused it.
        If no such node is available, either returns a partial message that describes the
        kind of error in general, or outputs the concrete Viper-level description of the
        error, depending on the parameter ``show_viper_reason``.
        """
        reason = self._reason_string or self._node
        if reason is None and self.identifier in VAGUE_REASONS:
            explanation = self._library_explanation()
            if explanation is not None:
                return explanation
            elif not show_viper_reason:
                return VAGUE_REASONS[self.identifier]
            else:
                return self._reason.readableMessage()
        handler = REASONS.get(self.identifier)
        if handler is not None:
            try:
                return handler(reason)
            except Exception:
                pass  # a formatter must never turn an error into a crash
        if hasattr(self._reason, 'readableMessage'):
            return self._reason.readableMessage()
        return str(self._reason)


class Error:
    """Wrapper around ``AbstractVerificationError``."""

    def __init__(self, error: 'AbstractVerificationError', rules: Rules,
                 reason_item: Any, node: 'ast.Node' = None,
                 vias: List[Any] = None, inputs: List[Any] = None,
                 bcs: List[str] = None) -> None:

        # Translate error id.
        viper_reason = error.reason() if hasattr(error, 'reason') else None
        error_id = error.id() if hasattr(error, 'id') else error.getClass().getSimpleName()
        if viper_reason is not None:
            reason_id = viper_reason.id()
            key = error_id, reason_id
            if key in rules:
                error_id, reason_id = rules[key]
        else:
            reason_id = None

        # Construct object.
        self._error = error
        self._node = node
        self._vias = vias
        self._inputs = inputs
        self.identifier = error_id
        if viper_reason is not None and reason_item:
            self.reason = Reason(
                reason_id, viper_reason, reason_item.node,
                reason_item.vias, reason_item.reason_string)
        elif viper_reason is not None:
            self.reason = Reason(reason_id, viper_reason)
        else:
            self.reason = None
        self.position = Position(error.pos() if hasattr(error, 'pos') else None)
        self.bcs = bcs

    def pos(self) -> 'ast.AbstractSourcePosition':
        """Get position.

        .. todo:: Marco

            This method is only for compatibility with current testing
            infrastructure and should be removed.
        """
        return self._error.pos()

    @property
    def full_id(self) -> str:
        """Full error identifier."""
        if self.reason is None:
            return self.identifier
        return '{}:{}'.format(self.identifier, self.reason.identifier)

    @property
    def offending_node(self) -> 'ast.Node':
        """AST node where the error occurred."""
        return self._error.offendingNode()

    @property
    def readable_message(self) -> str:
        """Readable error message."""
        return self._error.readableMessage()

    @property
    def bcs_string(self) -> str:
        if not self.bcs:
            return ""
        return ".\nBranch conditions: \n  " + "\n  ".join(self.bcs)

    @property
    def position_string(self) -> str:
        """Full error position as a string."""
        vias = self.reason.vias or self._vias or []
        vias_string = ''.join(
            ', via {0} at {1}'.format(reason, pos)
            for reason, pos in vias)
        return '{}{}'.format(self.position, vias_string)

    @property
    def message(self) -> str:
        """Human readable error message."""
        if self._node:
            handler = ERRORS.get(self.identifier)
            if handler is not None:
                try:
                    return handler(self._node)
                except Exception:
                    pass  # a formatter must never turn an error into a crash
        # If we don't have a node (or no message template for this error id),
        # fall back to the original Silver message, it's better than nothing.
        if hasattr(self._error, 'text'):
            return self._error.text()
        if hasattr(self._error, 'readableMessage'):
            return self._error.readableMessage()
        return str(self._error)

    def __str__(self) -> str:
        return self.string(False, False)

    def string(self, ide_mode: bool, show_viper_errors: bool) -> str:
        """
        Format error.

        Creates an appropriate error message (referring to the
        responsible Python code) for the given Viper error.

        The error format is either optimized for human readability or uses the same format
        as IDE-mode Viper error messages, depending on the first parameter.
        The second parameter determines if the message may show Viper-level error
        explanations if no Python-level explanation is available.
        """
        if self.reason is None:
            if 'Timeout' in self._error.getClass().getSimpleName():
                return 'Verification timed out'
            return self._error.readableMessage()
        if ide_mode:
            return '{0}:{1}:{2}:{3}:{4}: error: {5} {6}'.format(
                self.position.file_name,
                self.position.line, self.position.column + 1, self.position.line_end, self.position.column_end + 1,
                self.message, self.reason)
        else:
            if self._inputs is not None:
                return '{0} {1} ({2}){3}.\n{4}'.format(
                    self.message, self.reason.string(show_viper_errors), self.position_string, self.bcs_string,
                    str(self._inputs))
            else:
                return '{0} {1} ({2}){3}'.format(
                    self.message, self.reason.string(show_viper_errors), self.position_string, self.bcs_string)
