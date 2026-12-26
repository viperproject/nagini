"""
Copyright (c) 2019 ETH Zurich
This Source Code Form is subject to the terms of the Mozilla Public
License, v. 2.0. If a copy of the MPL was not distributed with this
file, You can obtain one at http://mozilla.org/MPL/2.0/.
"""

import ast
import builtins
import itertools

from abc import ABCMeta
from nagini_translation.lib.constants import (
    ARBITRARY_BOOL_FUNC,
    ASSERTING_FUNC,
    COMBINE_NAME_FUNC,
    DICT_TYPE,
    END_LABEL,
    FLOAT_TYPE,
    INT_TYPE,
    IS_DEFINED_FUNC,
    LIST_TYPE,
    BYTEARRAY_TYPE,
    MAIN_METHOD_NAME,
    MAY_SET_PRED,
    NAME_DOMAIN,
    OBJECT_TYPE,
    PRIMITIVE_BOOL_TYPE,
    PRIMITIVE_INT_TYPE,
    PRIMITIVE_TYPE_TYPE,
    PSEQ_TYPE,
    PBYTESEQ_TYPE,
    PSET_TYPE,
    SET_TYPE,
    SINGLE_NAME,
    TYPE_TYPE,
)
from nagini_translation.lib.context import Context
from nagini_translation.lib.errors import rules
from nagini_translation.lib.program_nodes import (
    chain_cond_exp,
    chain_if_stmts,
    has_member,
    PythonClass,
    PythonField,
    PythonMethod,
    PythonModule,
    PythonNode,
    PythonType,
    PythonVar,
    type_text,
    UnionType,
    Exit,
    PythonTryBlock,
)
from nagini_translation.lib.resolver import get_target as do_get_target, lookup_scopes
from nagini_translation.lib.typedefs import (
    Expr,
    FuncApp,
    Info,
    Position,
    Stmt,
    StmtsAndExpr,
)
from nagini_translation.lib.util import (
    get_exit_frames,
    InvalidProgramException,
    isStr,
    member_access,
    pprint,
    string_to_int,
    UnsupportedException
)
from nagini_translation.translators.abstract import AbstractTranslator
from typing import Callable, List, Optional, Set, Tuple, Union


class CommonTranslator(AbstractTranslator, metaclass=ABCMeta):
    """
    Abstract class which all specialized translators extend. Provides some
    functionality which is needed by many or all specialized translators.
    """

    def translate_generic(self, node: ast.AST, ctx: Context) -> None:
        """
        Visitor that is used if no other visitor is implemented.
        Simply raises an exception.
        """
        raise UnsupportedException(node, f'unsupported Python construct: {node.__class__.__name__}')

    def translate_block(self, stmtlist: List['silver.ast.Stmt'],
                        position: 'silver.ast.Position',
                        info: 'silver.ast.Info') -> Stmt:
        """
        Wraps a (Python) list of (Viper) statements into a Viper block
        """
        body = []
        for stmt in stmtlist:
            body.append(stmt)
        return self.viper.Seqn(body, position, info)

    def convert_to_type(self, e: Expr, target_type, ctx: Context,
                        node: ast.AST = None) -> Expr:
        """
        Converts expression ``e`` to the Viper type ``target_type`` if said
        type is Ref, Bool or Int.
        """
        result = e
        if target_type == self.viper.Ref:
            result = self.to_ref(e, ctx)
        elif target_type == self.viper.Bool:
            result = self.to_bool(e, ctx, node)
        elif target_type == self.viper.Int:
            result = self.to_int(e, ctx)
        elif target_type == self.type_factory.type_type():
            result = self.to_pytype(e, ctx)
        return result

    def _is_pure(self, e: Expr) -> bool:
        e = self.unwrap(e)
        if isinstance(e, (self.viper.ast.And, self.viper.ast.Or)):
            return self._is_pure(e.left()) and self._is_pure(e.right())
        return e.isPure()

    def to_type(self, e: Expr, t, ctx) -> Expr:
        if t == self.viper.Ref:
            return self.to_ref(e, ctx)
        if t == self.viper.Int:
            return self.to_int(e, ctx)
        if t == self.viper.Bool:
            return self.to_bool(e, ctx)
        return e

    def to_ref(self, e: Expr, ctx: Context) -> Expr:
        """
        Converts the given expression to an expression of the Silver type Ref
        if it isn't already, either by boxing a primitive or undoing a
        previous unboxing operation.
        """
        # Avoid wrapping non-pure expressions (leads to errors within Silver's
        # Consistency object)
        if not self._is_pure(e):
            return e
        result = e
        if e.typ() == self.viper.Int:
            if (isinstance(e, self.viper.ast.FuncApp) and
                    e.funcname() == 'int___unbox__'):
                result = e.args().head()
            else:
                prim_int = ctx.module.global_module.classes[PRIMITIVE_INT_TYPE]
                result = self.get_function_call(prim_int, '__box__',
                                                [result], [None], None, ctx,
                                                position=e.pos())
        elif e.typ() == self.viper.Bool:
            if (isinstance(e, self.viper.ast.FuncApp) and
                    e.funcname() == 'bool___unbox__'):
                result = e.args().head()
            else:
                prim_bool = ctx.module.global_module.classes[PRIMITIVE_BOOL_TYPE]
                result = self.get_function_call(prim_bool, '__box__',
                                                [result], [None], None, ctx,
                                                position=e.pos())
        elif e.typ() == self.type_factory.type_type():
            if (isinstance(e, self.viper.ast.FuncApp) and
                    e.funcname() == 'type___unbox__'):
                result = e.args().head()
            else:
                prim_type = ctx.module.global_module.classes[PRIMITIVE_TYPE_TYPE]
                result = self.get_function_call(prim_type, '__box__',
                                                [result], [None], None, ctx,
                                                position=e.pos())
        return result

    def to_bool(self, e: Expr, ctx: Context, node: ast.AST = None,
                node_type: PythonType = None) -> Expr:
        """
        Converts the given expression to an expression of the Silver type Bool
        if it isn't already, either by calling __bool__ on an object and
        possibly unboxing the result, or by undoing a previous boxing operation.
        The type of e is node_type if given, else that of node.
        """
        # Avoid wrapping non-pure expressions (leads to errors within Silver's
        # Consistency object)
        if not self._is_pure(e):
            return e
        if e.typ() == self.viper.Bool:
            return e
        if e.typ() != self.viper.Ref:
            e = self.to_ref(e, ctx)
        if (isinstance(e, self.viper.ast.FuncApp) and
                e.funcname() == '__prim__bool___box__'):
            return e.args().head()
        result = e
        call_bool = True
        if node:
            if not node_type:
                node_type = self.get_type(node, ctx)
            if node_type.name == 'bool':
                call_bool = False
            if call_bool:
                result = self.get_function_call(node_type, '__bool__',
                                                [result], [None], node, ctx,
                                                position=e.pos())
        if result.typ() != self.viper.Bool:
            bool_type = ctx.module.global_module.classes['bool']
            result = self.get_function_call(bool_type, '__unbox__',
                                            [result], [None], node, ctx,
                                            position=e.pos())
        return result

    def to_int(self, e: Expr, ctx: Context,
              python_type: 'PythonType' = None) -> Expr:
        """
        Converts the given expression to an expression of the Silver type Int
        if it isn't already, either by unboxing a reference or undoing a
        previous boxing operation.
        """
        # Avoid wrapping non-pure expressions (leads to errors within Silver's
        # Consistency object)
        if not self._is_pure(e):
            return e
        if e.typ() == self.viper.Int:
            return e
        if e.typ() != self.viper.Ref:
            e = self.to_ref(e, ctx)
        if (isinstance(e, self.viper.ast.FuncApp) and
                    e.funcname() == '__prim__int___box__'):
            return e.args().head()
        result = e
        if python_type and python_type.python_class.enum and python_type.python_class.enum_type == INT_TYPE:
            unbox_name = python_type.python_class.functions['__int__'].sil_name
            result = self.viper.FuncApp(unbox_name, [result],
                                        e.pos(), self.no_info(ctx),
                                        self.viper.Int)
        else:
            int_type = ctx.module.global_module.classes[INT_TYPE]
            result = self.get_function_call(int_type, '__unbox__',
                                            [result], [None], None, ctx,
                                            position=e.pos())
        return result

    def to_pytype(self, e: Expr, ctx: Context) -> Expr:
        """
        Converts the given expression to an expression of the Silver type PyType
        if it isn't already, either by unboxing a reference or undoing a
        previous boxing operation.
        """
        # Avoid wrapping non-pure expressions (leads to errors within Silver's
        # Consistency object)
        if not self._is_pure(e):
            return e
        if e.typ() == self.type_factory.type_type():
            return e
        if e.typ() != self.viper.Ref:
            e = self.to_ref(e, ctx)
        if (isinstance(e, self.viper.ast.FuncApp) and
                    e.funcname() == 'PyType___box__'):
            return e.args().head()
        result = e
        type_type = ctx.module.global_module.classes[TYPE_TYPE]
        result = self.get_function_call(type_type, '__unbox__',
                                        [result], [None], None, ctx,
                                        position=e.pos())
        return result

    def unwrap(self, e: Expr) -> Expr:
        if isinstance(e, self.viper.ast.FuncApp):
            if (e.funcname().endswith('__box__') or
                    e.funcname().endswith('__unbox__')):
                return e.args().head()
        return e

    def to_position(
            self, node: ast.AST, ctx: Context, error_string: str=None,
            rules: rules.Rules=None) -> 'silver.ast.Position':
        """
        Extracts the position from a node, assigns an ID to the node and stores
        the node and the position in the context for it.
        """
        return self.viper.to_position(node, ctx.position, error_string, rules,
                                      ctx.module.file, py_node=ctx.current_function)

    def no_position(self, ctx: Context, error_string: str=None,
            rules: rules.Rules=None) -> 'silver.ast.Position':
        return self.to_position(None, ctx, error_string, rules)

    def to_info(self, comments: List[str], ctx: Context) -> 'silver.ast.Info':
        """
        Wraps the given comments into an Info object.
        If ctx.info is set to override the given info, returns that.
        """
        if ctx.info is not None:
            return ctx.info
        if comments:
            return self.viper.SimpleInfo(comments)
        else:
            return self.viper.NoInfo

    def no_info(self, ctx: Context) -> 'silver.ast.Info':
        return self.to_info([], ctx)

    def normalize_type(self, typ: PythonType, ctx: Context) -> PythonType:
        """
        Normalizes a type, i.e., returns the actual NoneType if it's None,
        otherwise just returns the type.
        """
        if typ is None:
            return ctx.module.global_module.classes['NoneType']
        return typ

    def is_local_variable(self, var: PythonVar, ctx: Context) -> bool:
        """
        Assuming we are currently inside an impure method, checks if the given variable is
        a local variable in the Python program (i.e. not a parameter, not a variable that
        is quantified over).
        """
        if not ctx.actual_function:
            return False
        if var.name in ctx.actual_function.args:
            return False
        return var in ctx.actual_function.locals.values()

    def get_may_set_predicate(self, rec: Expr, field: PythonField, ctx: Context,
                              pos: Position = None) -> Expr:
        """
        Creates predicate instances representing the permissions to create the given
        field on the given receiver object.
        """
        if not pos:
            pos = self.no_position(ctx)
        info = self.no_info(ctx)
        full_perm = self.viper.FullPerm(pos, info)
        id = self.viper.IntLit(self._get_string_value(field.sil_name), pos, info)
        pred = self.viper.PredicateAccess([rec, id], MAY_SET_PRED, pos, info)
        pred_acc = self.viper.PredicateAccessPredicate(pred, full_perm, pos, info)
        return pred_acc

    def check_var_defined(self, target: PythonVar, position: Position,
                        info: Info) -> Expr:
        id = self.viper.IntLit(self._get_string_value(target.sil_name), position, info)
        id_param_decl = self.viper.LocalVarDecl('id', self.viper.Int, position, info)
        is_defined = self.viper.FuncApp(IS_DEFINED_FUNC, [id], position, info,
                                        self.viper.Bool, [id_param_decl])
        return is_defined

    def set_var_defined(self, target: PythonVar, position: Position,
                        info: Info) -> Stmt:
        """
        Returns an inhale which assumes that the given local variable is now defined.
        """
        is_defined = self.check_var_defined(target, position, info)
        return self.viper.Inhale(is_defined, position, info)

    def set_global_defined(self, declaration: PythonNode, module: PythonModule,
                           node: ast.AST, ctx: Context) -> Stmt:
        """
        Returns a statement that sets the name of the given declaration to be defined
        in the given module.
        """
        pos = self.to_position(node, ctx)
        info = self.no_info(ctx)
        module_set = module.names_var[1]
        # A nested class is referred to as Outer.Inner, and that is the
        # combined name extract_identifier builds for the dependency check, so
        # it has to be defined under that name rather than under 'Inner'.
        name_parts = [declaration.name]
        scope = getattr(declaration, 'superscope', None)
        while isinstance(scope, PythonClass):
            name_parts.append(scope.name)
            scope = scope.superscope
        decl_id = None
        for name in name_parts:
            current = self.viper.IntLit(self._get_string_value(name), pos, info)
            decl_id = (current if decl_id is None
                       else self._combine_names(current, decl_id, pos, info))
        return self._set_global_defined(decl_id, module_set, pos, info)

    def _set_global_defined(self, decl_int: Expr, module_var: Expr, pos: Position,
                            info: Info) -> Stmt:
        """
        Returns a statement that sets the name of represented by the integer decl_int to
        be defined in the given set of names.
        """
        if decl_int.typ() == self.viper.Int:
            decl_int = self.viper.DomainFuncApp(SINGLE_NAME, [decl_int], self.name_type(),
                                                pos, info, NAME_DOMAIN)
        new_set = self.viper.ExplicitSet([decl_int], pos, info)
        union = self.viper.AnySetUnion(module_var, new_set, pos, info)
        return self.viper.LocalVarAssign(module_var, union, pos, info)

    def name_type(self) -> 'silver.ast.DomainType':
        """
        The Silver type of global names, for which one can check if they are defined or
        not.
        """
        return self.viper.DomainType(NAME_DOMAIN, {}, [])

    def _is_defined(self, name: Expr, module: Expr, pos: Position, info: Info) -> Expr:
        """
        Returns an expression that is true iff the name represented by the given
        expression is defined in the module represented by the other expression.
        """
        name_type = self.viper.DomainType(NAME_DOMAIN, {}, [])
        if name.typ() == self.viper.Int:
            boxed_name = self.viper.DomainFuncApp(SINGLE_NAME, [name], name_type, pos,
                                                  info, NAME_DOMAIN)
        else:
            boxed_name = name
        return self.viper.AnySetContains(boxed_name, module, pos, info)

    def _combine_names(self, prefix: Expr, name: Expr, pos: Position, info: Info) -> Expr:
        """
        Returns an expression that combines the prefix-name and the name to a new name
        that represents 'prefix.name'.
        """
        name_type = self.viper.DomainType(NAME_DOMAIN, {}, [])
        if name.typ() == self.viper.Int:
            boxed_name = self.viper.DomainFuncApp(SINGLE_NAME, [name], name_type, pos,
                                                  info, NAME_DOMAIN)
        else:
            boxed_name = name
        if prefix.typ() == self.viper.Int:
            boxed_prefix = self.viper.DomainFuncApp(SINGLE_NAME, [prefix], name_type, pos,
                                                    info, NAME_DOMAIN)
        else:
            boxed_prefix = prefix
        return self.viper.DomainFuncApp(COMBINE_NAME_FUNC, [boxed_prefix, boxed_name],
                                        name_type, pos, info, NAME_DOMAIN)

    def extract_identifier(self, ref: ast.AST, pos: Position,
                           info: Info) -> Optional[Expr]:
        """
        The name the given reference gives, if any.
        """
        decl_id = None
        for name in reversed(self._get_name_parts(ref)):
            current = self.viper.IntLit(self._get_string_value(name), pos,
                                        info)
            if decl_id is None:
                decl_id = current
            else:
                decl_id = self._combine_names(current, decl_id, pos, info)
        return decl_id

    @staticmethod
    def _is_runtime_defined(declaration: PythonNode) -> bool:
        """
        True for class declarations without a defining statement in any analyzed
        module whose name the Python runtime supplies itself (e.g. unmodeled
        builtin exception classes like ValueError). These names are defined
        before any module-level code runs, so definedness checks for them must
        trivially succeed; no module's names-set ever contains them, so an
        emitted set-membership check would be unsatisfiable instead.
        """
        cls = getattr(declaration, 'python_class', None)
        return (isinstance(cls, PythonClass) and cls.node is None and
                hasattr(builtins, cls.name))

    def named_class_deps(self, expr: ast.expr, module: PythonModule,
                         ctx: Context) -> Set[Tuple[ast.AST, PythonClass, PythonModule]]:
        """
        The classes the type expression ``expr`` names, which evaluating it reads,
        as definition dependencies.
        """
        deps = set()
        for node in ast.walk(expr):
            if isinstance(node, (ast.Name, ast.Attribute)):
                target = self.get_target(node, ctx)
                if isinstance(target, PythonClass) and not target.interface:
                    deps.add((node, target, module))
        return deps

    def _get_global_definedness_conditions(self, declaration: PythonNode,
                                           module: PythonModule, ref_node: ast.AST,
                                           ctx: Context) -> Tuple[Expr, Expr]:
        """
        Returns two boolean expressions that represent 1) if the name of the given
        declaration is defined in the given module, and 2) if all dependencies of the
        given declaration are currently defined.
        """
        msg = 'Name "' + declaration.name + '" is defined'
        pos = self.to_position(ref_node, ctx, error_string=msg)
        info = self.no_info(ctx)
        module_set = module.names_var[1]
        decl_id = self.extract_identifier(ref_node, pos, info)
        contains = self.viper.TrueLit(pos, info)
        if decl_id is not None and not self._is_runtime_defined(declaration):
            contains = self.viper.And(contains,
                                      self._is_defined(decl_id, module_set, pos, info),
                                      pos, info)
        deps = set()
        if isinstance(declaration, (PythonMethod, PythonClass)):
            called = declaration
            if isinstance(called, PythonClass):
                called = called.get_method('__init__')
            if called:
                called.add_all_call_deps(deps)
        msg = 'all dependencies of "' + declaration.name + '" are defined'
        pos = self.to_position(ref_node, ctx, error_string=msg)
        deps_defined = self.viper.TrueLit(pos, info)
        for ref, decl, mod, *conds in deps:
            if self._is_runtime_defined(decl):
                continue
            module_set = mod.names_var[1]
            decl_id = self.extract_identifier(ref, pos, info)
            if decl_id is None:
                continue
            contains_dep = self._is_defined(decl_id, module_set, pos, info)
            for cond in conds:
                # Iterate over conditions (PythonNodes); the dependency must be
                # defined if all such PythonNodes are currently defined in their
                # respective modules.
                cond_set = cond.module.names_var[1]
                cond_id = self.viper.IntLit(self._get_string_value(cond.name), pos, info)
                cond_contains = self._is_defined(cond_id, cond_set, pos, info)
                contains_dep = self.viper.Implies(cond_contains, contains_dep, pos, info)
            deps_defined = self.viper.And(deps_defined, contains_dep, pos, info)

        return contains, deps_defined

    def _get_name_parts(self, node: ast.AST) -> List[str]:
        """
        Converts an AST node representing some kind of reference to a list of strings.
        """
        while isinstance(node, ast.Subscript):
            node = node.value
        if isinstance(node, ast.Name):
            return [node.id]
        if isinstance(node, ast.Attribute):
            pref = self._get_name_parts(node.value)
            return pref + [node.attr]
        if isStr(node):
            return []
        return [node.name]

    def assert_global_defined(self, declaration: PythonNode, module: PythonModule,
                              ref_node: ast.AST, ctx: Context,
                              call_deps=True) -> List[Stmt]:
        """
        Creates assertions that check that the given declaration and all its dependencies
        are currently defined in the given module.
        """
        info = self.no_info(ctx)
        name, deps = self._get_global_definedness_conditions(declaration, module,
                                                             ref_node, ctx)
        msg = 'Name "' + declaration.name + '" is defined'
        pos = self.to_position(ref_node, ctx, error_string=msg)
        assert_name = self.viper.Assert(name, pos, info)
        if not call_deps:
            return [assert_name]
        msg = 'all dependencies of "' + declaration.name + '" are defined'
        pos = self.to_position(ref_node, ctx, error_string=msg)
        assert_deps = self.viper.Assert(deps, pos, info)
        return [assert_name, assert_deps]

    def wrap_global_defined_check(self, val: Expr, declaration: PythonNode,
                                  module: PythonModule, ref_node: ast.AST,
                                  ctx: Context) -> Expr:
        """
        Wraps the given expression into a new expression that checks that the given
        declaration and all its dependencies are currently defined in the given module.
        """
        msg = 'Name "' + declaration.name + '" is defined'
        pos = self.to_position(ref_node, ctx, error_string=msg,
                               rules=rules.GLOBAL_NAME_NOT_DEFINED)
        msg = 'all dependencies of "' + declaration.name + '" are defined'
        deps_pos = self.to_position(ref_node, ctx, error_string=msg,
                                    rules=rules.DEPENDENCIES_NOT_DEFINED)
        name, deps = self._get_global_definedness_conditions(declaration, module,
                                                             ref_node, ctx)
        return self.asserting(self.asserting(val, deps, deps_pos, ctx), name, pos, ctx)

    def asserting(self, value: Expr, assertion: Expr, position: Position,
                  ctx: Context) -> Expr:
        """
        ``value``, a reference, where ``assertion`` is checked to hold: an
        application of an asserting function, which unlike Viper's asserting
        expression reports a failure at its own position, not at the
        surrounding statement.
        """
        info = self.no_info(ctx)
        value_decl = self.viper.LocalVarDecl('val', self.viper.Ref, position, info)
        assertion_decl = self.viper.LocalVarDecl('ass', self.viper.Bool, position, info)
        return self.viper.FuncApp(ASSERTING_FUNC, [value, assertion], position, info,
                                  self.viper.Ref, [value_decl, assertion_decl])

    def not_none(self, value: Expr, value_text: str, node: ast.AST,
                 ctx: Context) -> Expr:
        """
        ``value``, ``value_text`` in the source, checked not to be None where
        ``node`` uses it; in a trigger, which is not evaluated, unchecked.
        """
        if ctx.in_trigger:
            return value
        position = self.to_position(node, ctx, error_string=value_text,
                                    rules=rules.VALUE_NONE)
        value = self.to_ref(value, ctx)
        not_none = self.viper.NeCmp(value, self.viper.NullLit(position, self.no_info(ctx)),
                                    position, self.no_info(ctx))
        return self.asserting(value, not_none, position, ctx)

    def without_none(self, value: Expr, type: PythonType, value_text: str,
                     node: ast.AST, ctx: Context) -> Tuple[Expr, PythonType]:
        """
        ``value`` of ``type`` used as a value of a type without None: if it
        may be None, checked not to be, with that type.
        """
        if isinstance(type, UnionType) and type.may_be_none():
            return self.not_none(value, value_text, node, ctx), type.non_none()
        return value, type

    def translate_without_none(self, node: ast.expr, use: ast.AST,
                               ctx: Context) -> Tuple[List[Stmt], Expr, PythonType]:
        """
        The translation and the type of ``node``, whose value ``use`` uses as
        a value of a type without None (``without_none``).
        """
        stmts, value = self.translate_expr(node, ctx)
        value, type = self.without_none(value, self.get_type(node, ctx), pprint(node),
                                        use, ctx)
        return stmts, value, type

    def is_main_method(self, ctx: Context) -> bool:
        """
        Checks if we are currently translating the 'main method', i.e., the global
        statements of the program.
        """
        if not ctx.current_function:
            return False
        return ctx.current_function.name == MAIN_METHOD_NAME

    def get_tuple_type_arg(self, arg: Expr, arg_type: PythonType, node: ast.AST,
                           ctx: Context) -> Expr:
        """
        Creates an expression of type PyType that represents the type of 'arg',
        to be handed to the constructor function for tuples. This is different
        than what's used elsewhere. For, e.g., Optional[NoneType, A, C], this
        will return
        arg == null ? NoneType : issubtype(typeof(arg), A) ? A : C
        """
        position = self.no_position(ctx)
        info = self.no_info(ctx)
        if isinstance(arg_type, UnionType):
            first_arg = self.normalize_type(arg_type.type_args[0], ctx)
            result = self.type_factory.translate_type_literal(first_arg,
                                                              position, ctx)
            for option in arg_type.type_args[1:]:
                option = self.normalize_type(option, ctx)
                check = self.type_check(arg, option, position, ctx, False)
                type_lit = self.type_factory.translate_type_literal(option,
                                                                    position,
                                                                    ctx)
                result = self.viper.CondExp(check, type_lit, result, position,
                                            info)
            return result
        arg_type = self.normalize_type(arg_type, ctx)
        type_lit = self.type_factory.translate_type_literal(arg_type,
                                                            position, ctx)
        return type_lit

    def get_func_or_method_call(self, receiver: PythonType, func_name: str,
                                args: List[Expr], arg_types: List[Expr],
                                node: ast.AST, ctx: Context) -> StmtsAndExpr:
        if receiver.splits():
            return self._split_receiver(
                receiver, func_name, None, args,
                lambda case_type, args: self.get_func_or_method_call(
                    case_type, func_name, args, arg_types, node, ctx),
                node, ctx)
        if receiver.has_function(func_name):
            call = self.get_function_call(receiver, func_name, args, arg_types, node, ctx)
            return [], call
        method = receiver.get_method(func_name)
        if method:
            assert method.type
            target_var = ctx.current_function.create_variable('target', method.type,
                                                             self.translator)
            val = target_var.ref(node, ctx)
            call = self.get_method_call(receiver, func_name, args, arg_types, [val], node,
                                        ctx)
            return call, val
        raise UnsupportedException(node, f"Unsupported function or method {func_name} in type {receiver.name}")

    def get_quantifier_lhs(self, in_expr: Expr, dom_type: PythonType, dom_arg: Expr,
                           node: ast.AST, ctx: Context, position: Position,
                           force_trigger=False) -> (Expr, Expr):
        """
        Returns a contains-expression representing whether in_expr is in dom_arg.
        To be used on the left hand side of quantifiers (and in the corresponding
        triggers):
        Forall(iter, lambda x: e)
        becomes
        forall x: <quantifier_lhs> ==> e
        Defaults to in_expr in type___sil_seq__, but used simpler expressions for known
        types to improve performance/triggering.
        Returns two expressions (trigger_lhs, body_lhs), where trigger_lhs is well-suited
        to be a trigger and body_lhs is well suited to be the the lhs of an implication
        inside a quantifier (see https://github.com/marcoeilers/nagini/pull/289).
        """
        position = position if position else self.to_position(node, ctx)
        info = self.no_info(ctx)
        res_trigger = None
        res_contains = None
        if not dom_type.splits():
            if dom_type.name in (DICT_TYPE, SET_TYPE, PSEQ_TYPE, PSET_TYPE):
                contains_constructor_trigger = self.viper.AnySetContains
                if dom_type.name == DICT_TYPE:
                    contains_constructor_trigger = self.viper.MapContains
                    map_ref_ref = self.viper.MapType(self.viper.Ref, self.viper.Ref)
                    field = self.viper.Field('dict_acc', map_ref_ref, position, info)
                    res_trigger = self.viper.FieldAccess(dom_arg, field, position, info)
                elif dom_type.name == SET_TYPE:
                    set_ref = self.viper.SetType(self.viper.Ref)
                    field = self.viper.Field('set_acc', set_ref, position, info)
                    res_trigger = self.viper.FieldAccess(dom_arg, field, position, info)
                elif dom_type.name == PSET_TYPE:
                    res_trigger = self.get_function_call(dom_type, '__unbox__', [dom_arg],
                                                 [None], node, ctx, position)
                else:
                    # PSEQ_TYPE
                    contains_constructor_trigger = self.viper.SeqContains
                    res_trigger = self.get_function_call(dom_type, '__sil_seq__', [dom_arg],
                                                 [None], node, ctx, position)
        contains_constructor = self.viper.SeqContains
        res_contains_trigger, res_contains_lhs = self.get_sequence(dom_type, dom_arg, None, node, ctx, position)

        body_result = contains_constructor(in_expr, res_contains_lhs, position, info)
        if res_trigger:
            trigger_result = contains_constructor_trigger(in_expr, res_trigger, position, info)
        else:
            trigger_result = contains_constructor(in_expr, res_contains_trigger, position, info)
        return (trigger_result, body_result)

    def get_sequence(self, receiver: PythonType, arg: Expr, arg_type: PythonType,
                     node: ast.AST, ctx: Context,
                     position: Position = None) -> (Expr, Expr):
        """
        Returns a sequence (Viper type Seq[Ref]) representing the contents of arg.
        Defaults to type___sil_seq__, but used simpler expressions for known types
        to improve performance/triggering.
        Returns two versions, one well-suited for use in a trigger, one just a
        standard expression (see https://github.com/marcoeilers/nagini/pull/289).
        """
        position = position if position else self.to_position(node, ctx)
        info = self.no_info(ctx)
        res_trigger = None
        if not receiver.splits():
            if receiver.name == LIST_TYPE:
                seq_ref = self.viper.SeqType(self.viper.Ref)
                field = self.viper.Field('list_acc', seq_ref, position, info)
                res_trigger = self.viper.FieldAccess(arg, field, position, info)
            if receiver.name == PSEQ_TYPE:
                if (isinstance(arg, self.viper.ast.FuncApp) and
                            arg.funcname() == 'PSeq___create__'):
                    args = self.viper.to_list(arg.args())
                    return args[0], args[0]
        res = self.get_function_call(receiver, '__sil_seq__', [arg], [arg_type],
                                      node, ctx, position)
        if not res_trigger:
            res_trigger = res
        return res_trigger, res

    def get_int_sequence(self, receiver: PythonType, arg: Expr,
                     node: ast.AST, ctx: Context,
                     position: Position = None) -> Expr:
        """
        Returns a sequence (Viper type Seq[Int]) representing the contents of arg.
        Defaults to type___sil_seq__, but used simpler expressions for known types
        to improve performance/triggering.
        """
        position = position if position else self.to_position(node, ctx)
        info = self.no_info(ctx)
        int_type = INT_TYPE
        if not receiver.splits():
            if receiver.name == BYTEARRAY_TYPE:
                seq_int = self.viper.SeqType(self.viper.Int)
                field = self.viper.Field('bytearray_acc', seq_int, position, info)
                res = self.viper.FieldAccess(arg, field, position, info)
                return res
            if receiver.name == PBYTESEQ_TYPE:
                if (isinstance(arg, self.viper.ast.FuncApp) and
                            arg.funcname() == 'PByteSeq___create__'):
                    args = self.viper.to_list(arg.args())
                    return args[0]

        # Fallback to getting a Seq[Ref] and then converting to Seq[Int]
        PByteSeq_class = ctx.module.global_module.classes[PBYTESEQ_TYPE]
        seq_ref_exp = self.get_function_call(receiver, '__sil_seq__', [arg], [None],
                                      node, ctx, position)
        return self.get_function_call(PByteSeq_class, '__seq_ref_to_seq_int__', [seq_ref_exp], [None],
                                      node, ctx, position)
    
    def _get_function_call(self, receiver: PythonType,
                          func_name: str, args: List[Expr],
                          arg_types: List[PythonType], node: ast.AST,
                          ctx: Context,
                          position: Position = None) -> FuncApp:
        """
        Creates a function application of the function called func_name, with
        the given receiver and arguments. Boxes arguments if necessary, and
        unboxed the result if needed as well. This method only handles receivers
        of non-union types.
        """
        if receiver:
            target_cls = receiver
            func = target_cls.get_function(func_name)
        else:
            for container in ctx.module.get_included_modules():
                if func_name in container.functions:
                    func = container.functions[func_name]
                    break
        if not func:
            if receiver and target_cls.get_method(func_name):
                msg = 'Called method is expected to be pure: ' + func_name
                raise UnsupportedException(node, msg)
            raise InvalidProgramException(node, 'unknown.function.called')
        formal_args = []
        actual_args = []
        assert len(args) == len(func.get_args())
        for arg, param, type in zip(args, func.get_args(), arg_types):
            formal_args.append(param.decl)
            if param.type.name == PRIMITIVE_BOOL_TYPE:
                actual_arg = self.to_bool(arg, ctx)
            elif param.type.name == PRIMITIVE_INT_TYPE:
                actual_arg = self.to_int(arg, ctx)
            elif param.type.name == PRIMITIVE_TYPE_TYPE:
                actual_arg = self.to_pytype(arg, ctx)
            else:
                actual_arg = self.to_ref(arg, ctx)
            actual_args.append(actual_arg)
        type = self.translate_type(func.type, ctx)
        sil_name = func.sil_name

        actual_position = position if position else self.to_position(node, ctx)
        call = self.viper.FuncApp(sil_name, actual_args,
                                  actual_position,
                                  self.no_info(ctx), type, formal_args)
        return call

    def union_split(self, node: ast.expr, ctx: Context) -> Optional[UnionType]:
        """
        The type of the receiver of ``node``, an access or a call of a member,
        if ``node`` is translated as a case split on it: a union, the member
        that of each case.
        """
        receiver, _ = member_access(node)
        if receiver is None:
            return None
        type = self.get_type(receiver, ctx)
        if (isinstance(type, UnionType) and type.splits() and
                not self.get_target(node, ctx)):
            return type
        return None

    def translate_union_cases(self, member: ast.expr, type: UnionType, node: ast.AST,
                              translate: Callable[[], StmtsAndExpr], ctx: Context,
                              fix_receiver: bool = False,
                              check_none: bool = True) -> StmtsAndExpr:
        """
        Translates ``node`` as a case split on the type of the receiver of
        ``member``, an access or a call of a member in it, of union ``type``:
        ``translate`` translates ``node`` in each case, with the receiver of
        that case's type. A receiver that may be None is a case if NoneType has
        the member, and otherwise checked not to be None; without
        ``check_none``, None is neither. With ``fix_receiver``, the receiver is
        stored in a variable first, so what ``translate`` evaluates before
        using it cannot change it.
        """
        receiver, attr = member_access(member)
        stmts, value = self.translate_expr(receiver, ctx)
        type.receiver_types(attr, node)  # Rejects a case without the member.
        if not check_none and type.may_be_none():
            type = type.non_none()

        def translate_case(values: List[Expr], types: List[PythonType]) -> StmtsAndExpr:
            with ctx.union_case(receiver, types[0], values[0]):
                return translate()

        case_stmts, result = self.split_operands(
            [(pprint(receiver), value, type)], translate_case,
            lambda case: has_member(case.python_class, attr), node, ctx,
            fix=fix_receiver)
        return stmts + case_stmts, result

    def translate_enum_cons(self, enum: PythonClass, value: Expr,
                            pos: Position, ctx: Context) -> Expr:
        """
        The member of the given enum with the given value.
        """
        value = self.to_type(value, self.viper.Int, ctx)
        return self.viper.FuncApp(enum.sil_name + '__box__', [value], pos,
                                  self.no_info(ctx), self.viper.Ref)

    def split_operands(self, operands: List[Tuple[str, Expr, PythonType]],
                       translate: Callable[[List[Expr], List[PythonType]], StmtsAndExpr],
                       defined: Callable[..., bool], node: ast.AST, ctx: Context,
                       position: Position = None, fix: bool = False) -> StmtsAndExpr:
        """
        ``translate`` of the values and types of ``operands`` of ``node``, each
        its text in the source, its value and its type, for an operation that
        ``defined`` says is defined for operands of which types: on an operand
        of a union type, a case split on its value's type, in which
        ``translate`` gets the case's type for it. An operand that may be None
        has the case NoneType unless the operation is defined for no cases
        with it None; it is then checked not to be None, as are the operands
        that are None in cases for which the operation is not defined. With
        ``fix``, the values, so checked, are stored in variables first, so what
        ``translate`` evaluates before using them cannot change them.
        """
        none_type = ctx.module.global_module.classes['NoneType']
        values = [value for _, value, _ in operands]
        optional = [type.splits() and type.may_be_none() for _, _, type in operands]
        cases = [type.value_types(none_type) for _, _, type in operands]

        def checked(index: int) -> Expr:
            return self.not_none(values[index], operands[index][0], node, ctx)

        for index in range(len(operands)):
            with_none = cases[:index] + [[none_type]] + cases[index + 1:]
            if optional[index] and not any(defined(*types)
                                           for types in itertools.product(*with_none)):
                cases[index].remove(none_type)
                values[index] = checked(index)
        stmts = []
        if fix:
            object_class = ctx.module.global_module.classes[OBJECT_TYPE]
            for index, value in enumerate(values):
                var = ctx.current_function.create_variable('operand', object_class,
                                                           self.translator)
                stmts.append(self.viper.LocalVarAssign(var.ref(), value,
                                                       self.to_position(node, ctx),
                                                       self.no_info(ctx)))
                values[index] = var.ref()

        def split(index: int, types: List[PythonType]) -> StmtsAndExpr:
            if index == len(operands):
                nones = [operand for operand, type in enumerate(types)
                         if optional[operand] and type is none_type]
                if not nones or defined(*types):
                    return translate(values, types)
                # Translated as if the operands that are None were not, which fails.
                return translate([checked(operand) if operand in nones else value
                                  for operand, value in enumerate(values)],
                                 [cases[operand][1] if operand in nones else type
                                  for operand, type in enumerate(types)])
            if len(cases[index]) == 1:
                return split(index + 1, types + cases[index])
            return self.split_cases(values[index], operands[index][0], cases[index],
                                    lambda case_type: split(index + 1, types + [case_type]),
                                    node, ctx, position)
        split_stmts, result = split(0, [])
        return stmts + split_stmts, result

    def split_cases(self, value: Expr, value_text: str, case_types: List[PythonType],
                    translate_case: Callable[[PythonType], StmtsAndExpr],
                    node: ast.AST, ctx: Context,
                    position: Position = None) -> StmtsAndExpr:
        """
        Translates a case split on the type of ``value``, which is
        ``value_text`` in the source: ``translate_case`` translates the case of
        each of ``case_types``, which are tested in order, the last one not.
        """
        position = self.to_position(node, ctx) if position is None else position
        info = self.no_info(ctx)
        cases = []
        for case_type in case_types:
            case_stmts, case_expr = translate_case(case_type)
            guard_position = self.to_position(
                node, ctx, error_string='isinstance({}, {})'.format(
                    value_text, type_text(case_type)))
            guard = self.type_check(value, case_type, guard_position, ctx)
            cases.append((guard, case_stmts, case_expr))
        exprs = [case_expr for _, _, case_expr in cases]
        has_value = any(expr is not None for expr in exprs)
        if has_value:
            # A case without a value gives None.
            exprs = [self.viper.NullLit(position, info) if expr is None else expr
                     for expr in exprs]
        if not any(case_stmts for _, case_stmts, _ in cases):
            if not has_value:
                return [], None
            if len({expr.typ() for expr in exprs}) > 1:
                exprs = [self.to_ref(expr, ctx) for expr in exprs]
            guarded_exprs = [(guard, expr) for (guard, _, _), expr in zip(cases, exprs)]
            return [], chain_cond_exp(guarded_exprs, self.viper, position, info, ctx)
        result = None
        if has_value:
            object_class = ctx.module.global_module.classes[OBJECT_TYPE]
            result = ctx.current_function.create_variable('union_result', object_class,
                                                          self.translator).ref()
        guarded_blocks = []
        for (guard, case_stmts, _), expr in zip(cases, exprs):
            if has_value:
                case_stmts = case_stmts + [self.viper.LocalVarAssign(
                    result, self.to_ref(expr, ctx), position, info)]
            guarded_blocks.append((guard, self.translate_block(case_stmts, position, info)))
        return [chain_if_stmts(guarded_blocks, self.viper, position, info, ctx)], result

    def _split_receiver(self, receiver: PythonType, name: str, function: Optional[bool],
                        args: List[Expr],
                        translate_case: Callable[[PythonType, List[Expr]], StmtsAndExpr],
                        node: ast.AST, ctx: Context,
                        position: Position = None) -> StmtsAndExpr:
        """
        A call of the special method ``name`` (a function, a method, or with
        ``function`` None either) with ``args``, the first a receiver of union
        type ``receiver``, as a split on the receiver's type: ``translate_case``
        translates it in each case, given the arguments. None is a case if
        NoneType has the method.
        """
        receiver.receiver_types(name, node)  # Rejects a case without the member.

        def defined(type: PythonType) -> bool:
            cls = type.python_class
            method = (cls.get_func_or_method(name) if function is None
                      else cls.get_function(name) if function
                      else cls.get_method(name))
            return bool(method)

        return self.split_operands(
            [(self._receiver_text(node), args[0], receiver)],
            lambda values, types: translate_case(types[0], values + list(args[1:])),
            defined, node, ctx, position)

    def _receiver_text(self, node: Optional[ast.AST]) -> str:
        """The receiver of the special method that implements ``node``."""
        return 'receiver of ' + pprint(node) if node else 'receiver'

    def get_function_call(self, receiver: PythonType,
                          func_name: str, args: List[Expr],
                          arg_types: List[PythonType], node: ast.AST,
                          ctx: Context,
                          position: Position = None) -> FuncApp:
        """
        Creates a function application of the function called func_name, with
        the given receiver and arguments. Boxes arguments if necessary, and
        unboxed the result if needed as well. A receiver that may be of
        several types gets a function application for each, with its guard
        (``_split_receiver``).
        """
        if receiver.splits():
            _, result = self._split_receiver(
                receiver, func_name, True, args,
                lambda case_type, args: ([], self.get_function_call(
                    case_type, func_name, args, arg_types, node, ctx, position)),
                node, ctx, position)
            return result
        else:
            if func_name == '__eq__':
                func_cls = receiver.get_function(func_name).cls
                if func_cls.name == OBJECT_TYPE:
                    assert len(args) == 2
                    arg1 = self.to_ref(args[0], ctx)
                    arg2 = self.to_ref(args[1], ctx)
                    return self.viper.DomainFuncApp('object___eq__', [arg1, arg2], self.viper.Bool, position,
                                                    self.no_info(ctx), '__ObjectEquality')
            if receiver.python_class.name == FLOAT_TYPE:
                if ctx.float_encoding is None:
                    import logging
                    logging.warning("Floating point operations are uninterpreted by default. To use interpreted "
                                    "floating point operations, use option --float-encoding")
            # Pass-through
            return self._get_function_call(receiver, func_name, args,
                                           arg_types, node, ctx, position)

    def _get_method_call(self, receiver: PythonType,
                        func_name: str, args: List[Expr],
                        arg_types: List[PythonType],
                        targets: List['silver.ast.LocalVarRef'],
                        node: ast.AST,
                        ctx: Context) -> List[Stmt]:
        """
        Creates a method call to the method called func_name, with the given
        receiver and arguments. Boxes arguments if necessary. This method only
        handles receivers of non-union types.
        """
        if receiver:
            target_cls = receiver
            func = target_cls.get_method(func_name)
        else:
            func = ctx.module.methods[func_name]
        if not func:
            raise InvalidProgramException(node, 'unknown.method.called')
        if func.interface and len(args) > len(func.get_args()):
            raise UnsupportedException(
                node, 'this call arity is not supported by the builtin model')
        actual_args = []
        for arg, param, _ in zip(args, func.get_args(), arg_types):
            if param.type.name == PRIMITIVE_BOOL_TYPE:
                actual_arg = self.to_bool(arg, ctx)
            elif param.type.name == '__prim__int':
                actual_arg = self.to_int(arg, ctx)
            else:
                actual_arg = self.to_ref(arg, ctx)
            actual_args.append(actual_arg)
        return self.call_method(func, actual_args, targets,
                                self.to_position(node, ctx), node, ctx)

    def get_method_call(self, receiver: PythonType,
                        func_name: str, args: List[Expr],
                        arg_types: List[PythonType],
                        targets: List['silver.ast.LocalVarRef'],
                        node: ast.AST,
                        ctx: Context) -> List[Stmt]:
        """
        Creates a method call to the method called func_name, with the given
        receiver and arguments. Boxes arguments if necessary. A receiver that
        may be of several types gets a method call for each, with its guard
        (``_split_receiver``).
        """
        if receiver.splits():
            stmts, _ = self._split_receiver(
                receiver, func_name, False, args,
                lambda case_type, args: (self.get_method_call(
                    case_type, func_name, args, arg_types, list(targets), node,
                    ctx), None),
                node, ctx)
            return stmts
        else:
            return self._get_method_call(receiver, func_name, args, arg_types,
                                         targets, node, ctx)

    def call_method(self, target: PythonMethod, args: List[Expr],
                    targets: List['silver.ast.LocalVarRef'],
                    position: 'silver.ast.Position', node: ast.AST,
                    ctx: Context) -> List[Stmt]:
        """
        Calls the impure method target, assigning its result to targets. An
        exception it raises goes to the handlers protecting node or to the
        caller.
        """
        if not target.declared_exceptions:
            return self.create_method_call_node(
                ctx, target.sil_name, args, targets, position, self.no_info(ctx),
                target_method=target, target_node=node)
        error_var = self.get_error_var(node, ctx)
        if target.type is not None and not targets:     # a discarded result takes a local, not the error var
            targets = [ctx.current_function.create_variable('discarded', target.type, self.translator).ref()]
        call = self.create_method_call_node(
            ctx, target.sil_name, args, targets + [error_var], position,
            self.no_info(ctx), target_method=target, target_node=node)
        return call + self.create_exception_catchers(
            error_var, ctx.actual_function.try_blocks, node, ctx)

    def get_error_var(self, stmt: ast.AST,
                      ctx: Context) -> 'silver.ast.LocalVarRef':
        """
        Returns the variable that holds the exception the current function is
        raising at stmt, until a handler catches it or the function is left.
        """
        if ctx.error_var is None:
            raise UnsupportedException(
                stmt, 'exception that may be raised at module level')
        return ctx.error_var.ref()

    def _get_try_block(self, node: ast.AST, ctx: Context) -> PythonTryBlock:
        for block in ctx.actual_function.try_blocks:
            if block.node is node:
                return block
        return None

    def translate_exit(self, exit: Exit, node: ast.AST,
                       ctx: Context) -> List[Stmt]:
        """
        Returns the statements that take control from node, which is being
        left by exit, to where it goes next: a handler, the entry of the
        innermost finally block around node, the loop that is left or
        continued, or the end of the function. When raising, the exception is
        in the error variable.
        """
        position = self.to_position(node, ctx)
        info = self.no_info(ctx)
        handlers = []
        target = None
        for stmt, field in get_exit_frames(node):
            if isinstance(stmt, (ast.While, ast.For)):
                if exit is Exit.BREAK:
                    target = stmt.post_label
                elif exit is Exit.CONTINUE:
                    target = stmt.end_label
            elif field != 'finalbody':
                block = self._get_try_block(stmt, ctx)
                if exit is Exit.RAISE and field == 'body':
                    handlers.extend(block.handlers)
                if block.has_finally:
                    target = ctx.get_label_name(block.entry_names[exit])
            if target:
                break
        if target:
            result = [self.viper.Goto(target, position, info)]
        else:
            result = self.translate_function_exit(exit, position, ctx)
        for handler in reversed(handlers):
            handler_pos = self.to_position(handler.node, ctx)
            condition_pos = self.to_position(
                handler.node, ctx,
                error_string='isinstance(RaisedException(), {0})'.format(
                    handler.exception.name))
            condition = self.type_check(self.get_error_var(node, ctx),
                                        handler.exception, condition_pos, ctx,
                                        inhale_exhale=False)
            goto = self.viper.Goto(ctx.get_label_name(handler.name),
                                   handler_pos, info)
            result = [self.viper.If(
                condition, self.translate_block([goto], position, info),
                self.translate_block(result, position, info), handler_pos,
                info)]
        return result

    def translate_function_exit(self, exit: Exit,
                                position: 'silver.ast.Position',
                                ctx: Context) -> List[Stmt]:
        """
        Returns the statements that leave the current function by exit, where
        NORMAL stands for control reaching the end of its body. The result
        of a return is in the result variable already.
        """
        assert exit in (Exit.NORMAL, Exit.RETURN, Exit.RAISE)
        info = self.no_info(ctx)
        function = ctx.actual_function
        result = []
        if exit is Exit.RAISE:
            if not (function.declared_exceptions or function.inline):
                error_string = '"method raises no exceptions"'
                error_pos = self.to_position(function.node, ctx, error_string)
                result.append(self.viper.Exhale(
                    self.viper.FalseLit(error_pos, info), error_pos, info))
        else:
            no_position = self.no_position(ctx)
            null = self.viper.NullLit(no_position, info)
            if exit is Exit.NORMAL and ctx.result_var:
                result.append(self.viper.LocalVarAssign(
                    ctx.result_var.ref(), null, no_position, info))
            if ctx.error_var is not None:
                result.append(self.viper.LocalVarAssign(
                    ctx.error_var.ref(), null, no_position, info))
        result.append(self.viper.Goto(ctx.get_label_name(END_LABEL), position,
                                      info))
        return result

    def var_type_check(self, name: str, type: PythonType,
                       position: 'silver.ast.Position',
                       ctx: Context, inhale_exhale: bool=True) -> Expr:
        """
        Creates an expression checking if the var with the given name
        is of the given type.
        """
        if name in ctx.var_aliases:
            obj_var = ctx.var_aliases[name].ref()
        else:
            obj_var = self.viper.LocalVar(name, self.viper.Ref,
                                          self.no_position(ctx),
                                          self.no_info(ctx))
        return self.type_check(obj_var, type, position, ctx,
                               inhale_exhale=inhale_exhale)

    def create_predicate_access(self, pred_name: str, args: List, perm: Expr,
                                node: ast.AST, ctx: Context) -> Expr:
        """
        Creates a predicate access for the predicate with the given name,
        with the given args and permission.
        """
        pred_acc = self.viper.PredicateAccess(args, pred_name,
                                              self.to_position(node, ctx),
                                              self.no_info(ctx))
        if ctx.perm_factor:
            pos = self.to_position(node, ctx)
            info = self.no_info(ctx)
            perm = self.viper.PermMul(perm, ctx.perm_factor, pos, info)
        pred_acc_pred = self.viper.PredicateAccessPredicate(pred_acc, perm,
            self.to_position(node, ctx), self.no_info(ctx))
        return pred_acc_pred

    def add_handlers_for_inlines(self, ctx: Context) -> List[Stmt]:
        stmts = []
        old_var_valiases = ctx.var_aliases
        old_lbl_aliases = ctx.label_aliases
        for (added_method, var_aliases, lbl_aliases) in ctx.added_handlers:
            ctx.var_aliases = var_aliases
            ctx.label_aliases = lbl_aliases
            ctx.inlined_calls.append(added_method)
            stmts += self.translate_try_handlers(added_method, ctx)
            ctx.inlined_calls.remove(added_method)
        ctx.added_handlers = []
        ctx.var_aliases = old_var_valiases
        ctx.label_aliases = old_lbl_aliases
        return stmts

    def _get_string_value(self, string: str) -> int:
        """
        Computes an integer value that uniquely represents the given string.
        """
        return string_to_int(string)

    def is_valid_super_call(self, node: ast.Call, container) -> bool:
        """
        Checks if a super() call is valid:
        It must either have no arguments, or otherwise the
        first arg must be a class, the second a reference to self.
        """
        if not node.args:
            return True
        elif len(node.args) == 2:
            target = do_get_target(node.args[0],
                                   container.module.get_included_modules(),
                                   container)
            return (isinstance(target, PythonClass) and
                    isinstance(node.args[1], ast.Name) and
                    (node.args[1].id == next(iter(container.args))))
        else:
            return False

    def get_target(self, node: ast.AST, ctx: Context) -> PythonModule:
        containers, container = lookup_scopes(ctx)
        return do_get_target(node, containers, container)

    def get_fresh_int_lit(self, ctx: Context) -> Expr:
        """
        Returns an integer literal with a fresh value.
        """
        return self.viper.IntLit(ctx.get_fresh_int(), self.no_position(ctx),
                                 self.no_info(ctx))

    def get_unknown_bool(self, arg: Expr, ctx: Context) -> Expr:
        """
        Returns an arbitrary but fixed boolean value that depends on the value of arg.
        """
        pos = self.no_position(ctx)
        info = self.no_info(ctx)
        fresh_int = self.get_fresh_int_lit(ctx)
        param = self.viper.LocalVarDecl('i', self.viper.Int, pos, info)
        return self.viper.FuncApp(ARBITRARY_BOOL_FUNC, [fresh_int, self.to_ref(arg, ctx)], pos, info,
                                  self.viper.Bool, [param])

    def _conjoin(self, eqs: List[Expr], pos: Position, info: Info) -> Expr:
        """
        Conjoin all expressions in the list.
        """
        return eqs[0] if len(eqs) == 1 else self.viper.And(eqs[0],
               self._conjoin(eqs[1:], pos, info), pos, info)

    def _disjoin(self, eqs: List[Expr], pos: Position, info: Info) -> Expr:
        """
        Disjoin all expressions in the list.
        """
        return eqs[0] if len(eqs) == 1 else self.viper.Or(eqs[0],
               self._disjoin(eqs[1:], pos, info), pos, info)
