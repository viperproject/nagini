"""
Copyright (c) 2019 ETH Zurich
This Source Code Form is subject to the terms of the Mozilla Public
License, v. 2.0. If a copy of the MPL was not distributed with this
file, You can obtain one at http://mozilla.org/MPL/2.0/.
"""

import ast

from nagini_contracts.contracts import CONTRACT_FUNCS
from nagini_translation.lib.constants import (
    COVARIANT_TYPES,
    BOOL_TYPE,
    BUILTINS,
    BYTES_TYPE,
    BYTEARRAY_TYPE,
    DICT_LIKE_TYPES,
    DICT_TYPE,
    ELLIPSIS_TYPE,
    FLOAT_TYPE,
    INT_TYPE,
    LIST_TYPE,
    OBJECT_TYPE,
    LEFT_OPERATOR_FUNCTIONS,
    RIGHT_OPERATOR_FUNCTIONS,
    PMSET_TYPE,
    PSEQ_TYPE,
    PBYTESEQ_TYPE,
    PSET_TYPE,
    RANGE_TYPE,
    SET_TYPE,
    STRING_TYPE,
    TUPLE_TYPE,
    TYPE_TYPE,
    UNARY_OPERATOR_FUNCTIONS,
)
from nagini_translation.lib.context import Context
from nagini_translation.lib.program_nodes import (
    ContainerInterface,
    GenericType,
    MethodType,
    OptionalType,
    PythonClass,
    PythonField,
    PythonIOOperation,
    PythonMethod,
    PythonModule,
    PythonNode,
    PythonType,
    PythonVarBase,
    tuple_type,
    type_text,
    TypeVar,
    union_of,
    UnionType,
)
from nagini_translation.lib.util import (
    binds_locally,
    get_func_name,
    InvalidProgramException,
    isBytes,
    isEllipsis,
    isNameConstant,
    isNum,
    isStr,
    member_access,
    pow_operation,
    span,
    UNKNOWN_ELEMENT_TYPE,
    UnsupportedException,
)
from typing import Callable, List, Optional, Tuple, Union


def lookup_scopes(ctx: 'Context') -> Tuple[List[ContainerInterface], PythonNode]:
    """
    Returns the scopes in which a name of the code being translated is looked
    up, innermost first, and the function or module that contains that code.
    """
    container = ctx.actual_function if ctx.actual_function else ctx.module
    in_method = isinstance(container, PythonMethod) and container.cls
    classes = []
    current_class = container.cls if in_method else ctx.current_class
    while current_class:
        # Innermost first, so that a nested class shadows an enclosing one.
        classes.append(current_class)
        superscope = current_class.superscope
        current_class = superscope if isinstance(superscope, PythonClass) else None
    if isinstance(container, (PythonMethod, PythonIOOperation)):
        own = [container] + container.module.get_included_modules()
    else:
        own = container.get_included_modules()
    if in_method:
        # A class body is no scope of its methods; they look there last, for
        # its type variables, which no module holds.
        return [ctx] + own + classes, container
    return [ctx] + classes + own, container


def name_scope(name: ast.AST, types: Optional['TypeInfo']) -> Optional[str]:
    """
    The scope of what ``name`` refers to: 'local' for a variable of a function,
    lambda or comprehension it is in, by Python's scoping (``binds_locally``;
    mypy binds a read before the function assigns the name outside it); else
    as mypy resolved it: 'member' (a class body's), 'global' or 'builtin'
    (Python's or typing's); None if mypy has no record of the name, e.g. one in
    a type or one Nagini made.
    """
    if isinstance(name, ast.Name) and binds_locally(name):
        return 'local'
    position = span(name)
    file = getattr(name, 'file', None)
    binding = types.name_binding(file, position) if types and file and position else None
    if binding is None:
        return None
    scope, fullname = binding
    if scope == 'global' and fullname.startswith(('builtins.', 'typing.')):
        return 'builtin'
    return scope


def resolves_to_builtin(name: ast.AST, types: 'TypeInfo') -> Optional[bool]:
    """
    Whether ``name`` refers to a builtin (``name_scope``); None if mypy has no
    record of the name.
    """
    scope = name_scope(name, types)
    return None if scope is None else scope == 'builtin'


def get_target(node: ast.AST,
               containers: List[ContainerInterface],
               container: PythonNode, type: bool = False) -> Optional[PythonNode]:
    """
    Finds the PythonNode that the given ``node`` refers to, e.g. a PythonClass
    or a PythonVar, if the immediate container (e.g. a PythonMethod) of the node
    is ``container``, by looking in the given ``containers`` (can be e.g.
    PythonMethods, the Context, PythonModules, etc).
    If the ``type`` parameter is set, will also consider string literals as potential
    references.
    """
    module = next((cont for cont in containers if isinstance(cont, PythonModule)), None)
    if isinstance(node, ast.Name):
        scope = name_scope(node, module.types if module else None)
        if scope == 'local':
            containers = [cont for cont in containers
                          if not isinstance(cont, (PythonModule, PythonClass))]
        elif scope == 'builtin':
            # Nagini's scopes hold names that Python's do not, such as a
            # class's in its methods.
            containers = [module.global_module]
        elif scope in ('global', 'member'):
            classes = [cont for cont in containers if isinstance(cont, PythonClass)]
            others = [cont for cont in containers if not isinstance(cont, PythonClass)]
            if scope == 'member':
                # Read in a class body.
                return find_entry(node.id, True, classes + others)
            # A class holds no global, but the type variables no module holds.
            entry = find_entry(node.id, True, others)
            if entry is None:
                entry = find_entry(node.id, True, classes)
                entry = entry if isinstance(entry, TypeVar) else None
            return entry
        return find_entry(node.id, True, containers)
    elif type and isStr(node):
        result = find_entry(node.value, True, containers)
        if result is None:
            # The string may be a type expression like 'Box[V, K]' rather
            # than a plain name; parse it and resolve the expression.
            try:
                parsed = ast.parse(node.value, mode='eval').body
            except SyntaxError:
                return None
            if not isStr(parsed):
                return get_target(parsed, containers, container, True)
        return result
    elif isinstance(node, ast.Call):
        # For calls, we return the type of the result of the call
        if isinstance(node.func, ast.Call):
            if get_func_name(node.func) == 'IOExists':
                return module.global_module.classes[BOOL_TYPE]
        func_name = get_func_name(node)
        if (container and func_name == 'Result' and
                isinstance(container, PythonMethod)):
            # Result() does not refer to a declaration. It used to return the
            # method's return type here, but now that types are ordinary
            # objects that would make Result() translate to a type literal.
            return None
        builtin = not module or resolves_to_builtin(node.func, module.types) is not False
        if (container and func_name == 'super' and builtin and
                isinstance(container, PythonMethod)):
            # Return the type of the current method's superclass
            return container.cls.superclass
        elif func_name == 'cast' and builtin:
            return None
        func_target = get_target(node.func, containers, container)
        if isinstance(func_target, PythonType):
            # this is a constructor call, it's not pointing at an actual PythonNode
            return None
        else:
            return func_target
    elif isinstance(node, ast.Attribute):
        # Find the type of the LHS, so that we can look through its members.
        lhs = get_type(node.value, containers, container)
        if isinstance(lhs, UnionType) and lhs.splits():
            # The member is that of each case, except a predicate family of
            # their common superclass.
            return lhs.common_superclass().get_predicate(node.attr)
        if isinstance(lhs, GenericType) and lhs.name == 'type':
            # For direct references to type objects, we want to lookup things
            # defined in the class. So instead of type[C], we want to look in
            # class C directly here.
            lhs = lhs.type_args[0]
            if isinstance(lhs, UnionType):
                raise UnsupportedException(node, 'attribute of the type of a value of '
                                                 'type {}'.format(type_text(lhs)))
        if isinstance(lhs, PythonClass) and lhs.name == TYPE_TYPE:
            lhs = get_target(node.value, containers, container)
        if isinstance(lhs, (GenericType, TypeVar)):
            # Use the class, since we want to look for members.
            lhs = lhs.python_class
        # Now collect all containers we have to look through
        containers = []
        if isinstance(lhs, PythonModule):
            # We have to look through all included modules as well, but not
            # through the global one, since it makes no sense to refer to
            # global stuff by looking in a different module
            containers.extend(lhs.get_included_modules(include_global=False))
        else:
            containers.append(lhs)
        while (isinstance(containers[-1], PythonClass) and
                   containers[-1].superclass):
            # If we're looking in a class, add all superclasses as well.
            containers.append(containers[-1].superclass)
        return find_entry(node.attr, False, containers)
    elif isinstance(node, ast.Subscript):
        # This might be a type literal like List[int]
        if isinstance(node.value, ast.Name):
            module = next(cont for cont in containers
                          if isinstance(cont, PythonModule))
            type_class = None
            if node.value.id == 'Dict':
                type_class = module.global_module.classes[DICT_TYPE]
            if node.value.id == 'Set':
                type_class = module.global_module.classes[SET_TYPE]
            if node.value.id == 'List':
                type_class = module.global_module.classes[LIST_TYPE]
            if node.value.id == 'Tuple':
                type_class = module.global_module.classes[TUPLE_TYPE]
            if node.value.id == 'Type':
                # typing.Type[C]; the lower case type[C] resolves through the
                # generic lookup below, since `type` is an actual class.
                type_class = module.global_module.classes[TYPE_TYPE]
            if not type_class:
                possible_class = get_target(node.value, containers, container)
                if isinstance(possible_class, PythonType):
                    type_class = possible_class
            if type_class:
                fixed_size = True
                # Look up the type arguments. Also consider string arguments.
                if isinstance(node.slice, ast.Tuple):
                    if len(node.slice.elts) == 2 and isEllipsis(node.slice.elts[1]):
                        args = [get_target(node.slice.elts[0], containers, container, True)]
                        fixed_size = False
                    else:
                        args = [get_target(arg, containers, container, True)
                                for arg in node.slice.elts]
                else:
                    args = [get_target(node.slice, containers, container, True)]
                return GenericType(type_class, args, fixed_size)
            if node.value.id == 'Optional':
                option = get_target(node.slice, containers, container, True)
                if option is None:
                    return None
                return OptionalType(option)
            if node.value.id == 'Union':
                if isinstance(node.slice, ast.Tuple):
                    elts = [get_target(e, containers, container, True)
                            for e in node.slice.elts]
                    return UnionType(elts)
                else:
                    return get_target(node.slice, containers, container, True)

    else:
        return None


def find_entry(target_name: str, only_top: bool,
               containers: List[ContainerInterface]) -> Optional[PythonNode]:
    """
    Returns the PythonNode identified by the given name in the given containers.
    """
    for lhs in containers:
        if lhs:
            options = lhs.get_contents(only_top=only_top)
            if target_name in options:
                return options[target_name]
    return None


def get_type(node: ast.AST, containers: List[ContainerInterface],
             container: PythonNode) -> Optional[PythonType]:
    """
    If ``node`` is an expression, returns its type, assuming that the immediate
    container (e.g. a PythonMethod) of the node is ``container``, by looking in
    the given ``containers`` (can be e.g. PythonMethods, the Context,
    PythonModules, etc). For primitive values, returns the boxed version.
    Returns None if the type is void.
    """
    result = _do_get_type(node, containers, container)
    if isinstance(result, PythonType):
        result = result.try_box()
    return result


def _do_get_type(node: ast.AST, containers: List[ContainerInterface],
                 container: PythonNode) -> Optional[PythonType]:
    """
    Does the actual work for get_type without boxing the type.
    """
    ctx = containers[0] if containers else None
    if isinstance(ctx, Context) and node in ctx.case_types:
        return ctx.case_types[node]
    if isinstance(container, (PythonIOOperation, PythonMethod)):
        module = container.module
        current_function = container
    else:
        module = container
        current_function = None
    target = get_target(node, containers, container)
    if not target:
        receiver, attr = member_access(node)
        rectype = receiver and get_type(receiver, containers, container)
        if isinstance(rectype, UnionType) and rectype.splits():
            if not isinstance(ctx, Context):
                # Without a context, as in the analyzer, it is not known.
                return None
            types = []
            for case_type in rectype.receiver_types(attr, node):
                with ctx.union_case(receiver, case_type):
                    types.append(_do_get_type(node, containers, container))
            return union_of(types)
    if target:
        if isinstance(target, PythonVarBase):
            return target.get_specific_type(node)
        if isinstance(target, (PythonMethod, PythonField)):
            receiver = _receiver_type(node, target, containers, container)
            return access_type(target, node, receiver, module)
        if isinstance(target, PythonIOOperation):
            return module.global_module.classes[BOOL_TYPE]

        if isinstance(target, (PythonType, PythonModule)):
            if (isinstance(node, ast.Call) and
                    isinstance(target, PythonClass) and
                    target.takes_type_args):
                return _generic_constructor_type(node, target, module, containers,
                                                 container)
            if isinstance(node, ast.Call) or isinstance(target, PythonModule):
                # Only a reference to a class is a class object. A call yields
                # whatever the call returns, and a module is not a type at all,
                # so neither may be wrapped in Type[...] here.
                return target
            type_class = module.global_module.classes[TYPE_TYPE]
            return GenericType(type_class, [target])
    if isinstance(node, (ast.Attribute, ast.Name)):
        if (isinstance(node, ast.Name) and node.id == 'Ellipsis' and
                resolves_to_builtin(node, module.types) is not False):
            return module.global_module.classes[ELLIPSIS_TYPE]
        # All these cases should be handled by get_target, so if we get here,
        # the node refers to something unknown in the given context.
        return None
    if isinstance(node, ast.Constant):
        if isinstance(node.value, str):
            return module.global_module.classes[STRING_TYPE]
        elif isinstance(node.value, bytes):
            return module.global_module.classes[BYTES_TYPE]
        elif isinstance(node.value, bool):
            return module.global_module.classes[BOOL_TYPE]
        elif isinstance(node.value, int):
            return module.global_module.classes[INT_TYPE]
        elif isinstance(node.value, float):
            return module.global_module.classes[FLOAT_TYPE]
        elif node.value is None:
            return module.global_module.classes['NoneType']
        elif node.value is ...:
            return module.global_module.classes[ELLIPSIS_TYPE]
        else:
            raise UnsupportedException(node, f"Unsupported constant value type {type(node.value)}")
    if isinstance(node, (ast.JoinedStr, ast.FormattedValue)):
        return module.global_module.classes[STRING_TYPE]
    if isNum(node):
        if isinstance(node.value, int):
            return module.global_module.classes[INT_TYPE]
        if isinstance(node.value, float):
            return module.global_module.classes[FLOAT_TYPE]
    elif isinstance(node, ast.Tuple):
        typ = _recorded_type(node, module)
        if typ is not None:
            return typ
        return tuple_type(module.global_module.classes[TUPLE_TYPE],
                          [get_type(arg, containers, container) for arg in node.elts])
    elif isinstance(node, ast.Subscript):
        return get_subscript_type(node, module, containers, container)
    elif isStr(node):
        return module.global_module.classes[STRING_TYPE]
    elif isBytes(node):
        return module.global_module.classes[BYTES_TYPE]
    elif isinstance(node, ast.Compare):
        return module.global_module.classes[BOOL_TYPE]
    elif isinstance(node, ast.BoolOp):
        # And and Or always return one of their operands, so we use the common
        # supertype of all arguments. Operands with no value type (bare
        # predicate accesses like list_pred(xs) in assertion positions) do
        # not contribute to the value type.
        # TODO: We could also use a union type, but since support for e.g.
        # calling methods on those isn't amazing yet, we don't do that yet.
        operand_types = [get_type(operand, containers, container)
                         for operand in node.values]
        valued = [t for t in operand_types if t is not None]
        if not valued:
            return None
        return common_supertype(valued)
    elif isinstance(node, ast.List):
        return _get_collection_literal_type(node, ['elts'], LIST_TYPE, module,
                                            containers, container)
    elif isinstance(node, ast.Set):
        return _get_collection_literal_type(node, ['elts'], SET_TYPE, module,
                                            containers, container)
    elif isinstance(node, ast.Dict):
        return _get_collection_literal_type(node, ['keys', 'values'], DICT_TYPE,
                                            module, containers, container)
    elif isinstance(node, ast.IfExp):
        body_type = get_type(node.body, containers, container)
        else_type = get_type(node.orelse, containers, container)
        return pairwise_supertype(body_type, else_type)
    elif (isinstance(node, (ast.BinOp, ast.UnaryOp)) and
            _recorded_type(node, module) is not None):
        return _recorded_type(node, module)
    elif isinstance(node, ast.BinOp):
        left_type = get_type(node.left, containers, container)
        right_type = get_type(node.right, containers, container)
        return _per_case([left_type, right_type],
                        lambda left, right: _binary_operator_type(node, left, right))
    elif isinstance(node, ast.UnaryOp):
        if isinstance(node.op, ast.Not):
            return module.global_module.classes[BOOL_TYPE]
        operand_type = get_type(node.operand, containers, container)
        return _per_case([operand_type],
                        lambda operand: _unary_operator_type(node, operand))
    elif isNameConstant(node):
        if (node.value is True) or (node.value is False):
            return module.global_module.classes[BOOL_TYPE]
        elif node.value is None:
            return module.global_module.classes['NoneType']
        else:
            raise UnsupportedException(node)
    elif isinstance(node, ast.Call):
        return _get_call_type(node, module, current_function, containers,
                              container)
    elif isinstance(node, (ast.ListComp, ast.SetComp, ast.DictComp)):
        expected = {ast.ListComp: LIST_TYPE, ast.SetComp: SET_TYPE,
                    ast.DictComp: DICT_TYPE}[type(node)]
        comp_type = assigned_type(node, expected, containers, container)
        if comp_type:
            return comp_type
        raise UnsupportedException(node, 'Comprehensions must be directly '
                                       'assigned to a local variable of the '
                                       'matching collection type.')
    else:
        raise UnsupportedException(node)


def _recorded_type(node: ast.AST, module: PythonModule) -> Optional[PythonType]:
    """
    The type mypy inferred for ``node``, as the analyzer recorded it
    (PythonModule.expr_types); None for a node it did not record.
    """
    return module.expr_types.get(span(node))


def _get_collection_literal_type(node: ast.AST, arg_fields: List[str],
                                 coll_type: str, module: PythonModule,
                                 containers: List[ContainerInterface],
                                 container: PythonNode) -> PythonType:
    """
    Assuming ``node`` is a collection literal, ``coll_type`` is the type of the
    collection (e.g. 'list'), and ``arg_fields`` contains the fields of the
    literal which contain the contents of the literal (e.g. 'keys' and 'values'
    for a dict), returns the type of the collection: the one mypy inferred if
    the analyzer recorded it, else the elements' common supertype.
    """
    recorded = _recorded_type(node, module)
    if recorded is not None:
        return recorded
    if all(getattr(node, arg_field) for arg_field in arg_fields):
        args = []
        for arg_field in arg_fields:
            arg_types = [get_type(arg, containers, container) for arg in
                         getattr(node, arg_field)]
            args.append(common_supertype(arg_types))
    else:
        object_class = module.global_module.classes[OBJECT_TYPE]
        args = [object_class for arg_field in arg_fields]
    return GenericType(module.global_module.classes[coll_type],
                       args)


def _generic_constructor_type(node: ast.Call, cls: PythonClass, module: PythonModule,
                              containers: List[ContainerInterface],
                              container: PythonNode) -> PythonType:
    """
    The type of ``node``, a call of the constructor of ``cls``, a class whose types
    have type arguments: the one mypy inferred from the arguments and the context,
    but for tuple().
    """
    if cls.name == TUPLE_TYPE:
        return _tuple_call_type(node, cls, module, containers, container)
    recorded = _recorded_type(node, module)
    if recorded is not None:
        return recorded
    if cls.name in (PSEQ_TYPE, PSET_TYPE, PMSET_TYPE) and node.args:
        arg_types = [get_type(arg, containers, container) for arg in node.args]
        return GenericType(cls, [common_supertype(arg_types)])
    raise InvalidProgramException(node, 'generic.constructor.without.type')


def _tuple_call_type(node: ast.Call, tuple_class: PythonClass, module: PythonModule,
                     containers: List[ContainerInterface],
                     container: PythonNode) -> Optional[GenericType]:
    """
    The type of ``node``, a call of tuple(): a tuple of any length of what
    iterating over its argument gives (CallTranslator._translate_tuple), the
    element type Nagini checks the argument to have, rather than the one mypy
    infers from the context; the empty tuple's without an argument.
    """
    if not node.args:
        return GenericType(tuple_class, [])
    arg_type = get_type(node.args[0], containers, container)
    if arg_type is None:
        # The argument refers to something unknown, which its translation reports.
        return None
    if isinstance(arg_type, UnionType) and arg_type.may_be_none():
        arg_type = arg_type.non_none()
    return GenericType(tuple_class, [get_iteration_type(arg_type, module, node)],
                       exact_length=False)


def _get_call_type(node: ast.Call, module: PythonModule,
                   current_function: PythonMethod,
                   containers: List[ContainerInterface],
                   container: PythonNode) -> PythonType:
    call_target = get_target(node.func, containers, container)
    if (isinstance(call_target, PythonClass) and
            call_target is module.global_module.classes[TYPE_TYPE] and
            len(node.args) == 1 and not node.keywords):
        # type(x) is the built-in that yields x's runtime type, not a call to
        # the constructor of the generic class `type`. The runtime type of x is
        # x's static type or a subclass of it, i.e. the result is Type[type(x)].
        arg_type = get_type(node.args[0], containers, container)
        return GenericType(call_target, [arg_type])
    if isinstance(call_target, PythonMethod):
        receiver = _receiver_type(node, call_target, containers, container)
        if receiver is not None:
            return access_type(call_target, node, receiver, module)
    if isinstance(call_target, PythonClass) and call_target.takes_type_args:
        return _generic_constructor_type(node, call_target, module, containers,
                                         container)
    if isinstance(call_target, PythonType):
        # constructor call
        return call_target
    func_name = get_func_name(node)
    if func_name == 'super':
        if len(node.args) == 2:
            return module.classes[node.args[0].id].superclass
        elif not node.args:
            return container.cls.superclass
        else:
            raise InvalidProgramException(node, 'invalid.super.call')
    if func_name in ('len', 'id'):
        return module.global_module.classes[INT_TYPE]
    if func_name == 'pow' and isinstance(node.func, ast.Name):
        return get_type(pow_operation(node), containers, container)
    if func_name in ('token', 'ctoken', 'MustTerminate', 'MustRelease'):
        return module.global_module.classes[BOOL_TYPE]
    if func_name == PSEQ_TYPE:
        return _get_collection_literal_type(node, ['args'], PSEQ_TYPE, module,
                                            containers, container)
    if func_name == PSET_TYPE:
        return _get_collection_literal_type(node, ['args'], PSET_TYPE, module,
                                            containers, container)
    if func_name == PMSET_TYPE:
        return _get_collection_literal_type(node, ['args'], PMSET_TYPE, module,
                                            containers, container)
    if func_name == 'enumerate':
        if len(node.args) not in (1, 2):
            raise UnsupportedException(node, 'enumerate only supported with one or two args.')
        list_type = module.global_module.classes[LIST_TYPE]
        int_type = module.global_module.classes[INT_TYPE]
        tuple_type = module.global_module.classes[TUPLE_TYPE]
        arg_type = get_type(node.args[0], containers, container)
        iterable_type = get_iteration_type(arg_type, module, node)
        return GenericType(list_type, [GenericType(tuple_type,
                                                   [int_type, iterable_type])])
    if isinstance(node.func, ast.Name):
        if node.func.id in CONTRACT_FUNCS:
            if node.func.id  == 'Result':
                return current_function.type
            elif node.func.id  == 'ResultT':
                return get_target(node.args[0], containers, container)
            elif node.func.id == 'RaisedException':
                ctxs = [cont for cont in containers if
                        hasattr(cont, 'var_aliases')]
                ctx = ctxs[0] if ctxs else None
                assert ctx
                assert ctx.current_contract_exception is not None
                return ctx.current_contract_exception
            elif node.func.id in ('Acc', 'Rd', 'Wildcard', 'Read', 'Implies', 'Forall', 'IOForall', 'Exists',
                                  'Forall2', 'Forall3', 'Forall4', 'Forall5', 'Forall6',
                                  'MayCreate', 'MaySet', 'Low', 'LowVal', 'LowEvent', 'LowExit', 'isNaN'):
                return module.global_module.classes[BOOL_TYPE]
            elif node.func.id == 'Declassify':
                return None
            elif node.func.id == 'Old':
                return get_type(node.args[0], containers, container)
            elif node.func.id == 'Unfolding':
                return get_type(node.args[1], containers, container)
            elif node.func.id == 'ToSeq':
                arg_type = get_type(node.args[0], containers, container)
                seq_class = module.global_module.classes[PSEQ_TYPE]
                content_type = get_iteration_type(arg_type, module, node)
                return GenericType(seq_class, [content_type])
            elif node.func.id == 'ToByteSeq':
                return module.global_module.classes[PBYTESEQ_TYPE]
            elif node.func.id == 'ToSet':
                arg_type = get_type(node.args[0], containers, container)
                set_class = module.global_module.classes[PSET_TYPE]
                content_type = get_iteration_type(arg_type, module, node)
                return GenericType(set_class, [content_type])
            elif node.func.id == 'ToMS':
                arg_type = get_type(node.args[0], containers, container)
                ms_class = module.global_module.classes[PMSET_TYPE]
                content_type = get_iteration_type(arg_type, module, node)
                return GenericType(ms_class, [content_type])
            elif node.func.id == 'Previous':
                arg_type = get_type(node.args[0], containers, container)
                list_class = module.global_module.classes[PSEQ_TYPE]
                return GenericType(list_class, [arg_type])
            elif node.func.id in ('getArg', 'getOld', 'getMethod'):
                object_class = module.global_module.classes[OBJECT_TYPE]
                return object_class
            elif node.func.id == 'Let':
                body_type = get_target(node.args[1], containers, container)
                if isinstance(body_type, PythonType):
                    return body_type
                raise InvalidProgramException(node, 'invalid.let')
            elif node.func.id == 'Reveal':
                return get_type(node.args[0], containers, container)
            else:
                raise UnsupportedException(node)
        elif node.func.id in BUILTINS:
            if node.func.id in ('isinstance', BOOL_TYPE):
                return module.global_module.classes[BOOL_TYPE]
            elif node.func.id == 'cast':
                return get_target(node.args[0],
                                  containers, container)
            else:
                raise UnsupportedException(node)
        if name_scope(node.func, module.types) == 'local':
            return None
        if node.func.id in module.classes:
            return module.classes[node.func.id]
        elif module.get_func_or_method(node.func.id) is not None:
            target = module.get_func_or_method(node.func.id)
            return access_type(target, node, None, module)
    elif isinstance(node.func, ast.Attribute):
        rectype = get_type(node.func.value, containers, container)
        if isinstance(rectype, PythonType):
            target = rectype.get_func_or_method(node.func.attr)
            if target is None:
                raise UnsupportedException(
                    node, "Unsupported builtin function '{}'.".format(node.func.attr))
            return access_type(target, node, rectype, module)
    else:
        raise UnsupportedException(node)


def _per_case(types: List[PythonType],
              type_of: Callable[..., PythonType]) -> PythonType:
    """
    ``type_of`` of operands of types ``types``: of an operand of a union type,
    the union of it over the cases of that union.
    """
    for index, type in enumerate(types):
        if type.splits():
            return union_of([_per_case(types[:index] + [case] + types[index + 1:], type_of)
                             for case in type.case_types()])
    return type_of(*types)


def operator_method(op: ast.operator, left_type: PythonType,
                    right_type: PythonType) -> Optional[Tuple[PythonMethod, bool]]:
    """
    The special method a binary operator ``op`` on operands of types
    ``left_type`` and ``right_type`` calls, and whether it is the right
    operand's reflected one: the reflected one first if the right operand's
    class is a subclass of the left one's that overrides it. That of a builtin
    sequence for ``*`` is its ``__mul__``, which does the same.
    """
    left_name = LEFT_OPERATOR_FUNCTIONS[type(op)]
    if left_type == right_type or isinstance(right_type, TypeVar):
        func = left_type.get_func_or_method(left_name)
        return (func, False) if func else None
    right_name = RIGHT_OPERATOR_FUNCTIONS[type(op)]
    right_func = right_type.get_compatible_func_or_method(right_name, [right_type, left_type])
    if right_func and right_type.issubtype(left_type):
        base_right_func = left_type.get_compatible_func_or_method(right_name,
                                                                  [right_type, left_type])
        if right_func.overrides or base_right_func is None:
            return right_func, True
    left_func = left_type.get_compatible_func_or_method(left_name, [left_type, right_type])
    if left_func:
        return left_func, False
    if right_func:
        return right_func, True
    if isinstance(op, ast.Mult) and right_type.name in (LIST_TYPE, STRING_TYPE, BYTES_TYPE):
        repeat = right_type.get_compatible_func_or_method(left_name, [right_type, left_type])
        if repeat:
            return repeat, True
    return None


def _binary_operator_type(node: ast.BinOp, left_type: PythonType,
                          right_type: PythonType) -> PythonType:
    selected = operator_method(node.op, left_type, right_type)
    if selected is None:
        raise UnsupportedException(node, 'Unsupported operator')
    func, reflected = selected
    return member_type(func, right_type if reflected else left_type, node)


def _unary_operator_type(node: ast.UnaryOp, operand_type: PythonType) -> PythonType:
    func = operand_type.get_func_or_method(UNARY_OPERATOR_FUNCTIONS[type(node.op)])
    if func is None:
        raise UnsupportedException(node, 'Unsupported operator')
    return member_type(func, operand_type, node)


def _receiver_type(node: ast.AST, target: Union[PythonMethod, PythonField],
                   containers: List[ContainerInterface],
                   container: PythonNode) -> Optional[PythonType]:
    """
    The type of the receiver of ``node``, a member access or call of ``target``;
    None if it has none, or a module. A method called through a class, as in
    ``list.copy(xs)``, has its first argument as the receiver.
    """
    member = node.func if isinstance(node, ast.Call) else node
    if not isinstance(member, ast.Attribute):
        return None
    value = get_target(member.value, containers, container)
    if isinstance(value, PythonModule):
        return None
    if (isinstance(value, (PythonClass, GenericType)) and
            not isinstance(member.value, ast.Call) and isinstance(node, ast.Call) and
            node.args and isinstance(target, PythonMethod) and
            target.method_type is MethodType.normal):
        return get_type(node.args[0], containers, container)
    return get_type(member.value, containers, container)


def member_type(member: Union[PythonMethod, PythonField], receiver: Optional[PythonType],
                node: ast.AST) -> Optional[PythonType]:
    """
    The type of ``member``, a field or the result of a method, on a receiver of
    type ``receiver`` (None for none): its declared type with the values the
    receiver's type gives the type variables of its class (Self included),
    and for those of a method's own their bounds; on a union, the union over
    its cases.
    """
    if member.type is None or not member.type.contains_type_var():
        return member.type
    if receiver is not None and receiver.splits():
        return _per_case([receiver], lambda case: member_type(member, case, node))
    type_args = receiver.get_bound_type_vars() if receiver is not None else {}
    if (member.cls and member.cls.interface and
            any(var not in type_args for var in member.cls.type_vars.values())):
        # Nothing but a receiver's type arguments binds a built-in class's
        # type variables.
        raise UnsupportedException(
            node, 'Unsupported reference to generic type without type arguments.')
    if isinstance(member, PythonMethod):
        type_args.update({var: var.bound for var in member.type_vars.values()})
    return member.type.substitute(type_args)


def access_type(target: Union[PythonMethod, PythonField], node: ast.AST,
                receiver: Optional[PythonType], module: PythonModule) -> Optional[PythonType]:
    """
    The type of ``node``, a call or read of ``target`` on a receiver of type
    ``receiver`` (None for none): the one mypy inferred, if recorded, as it is
    for a member with type variables of its own; else its ``member_type``.
    """
    recorded = _recorded_type(node, module)
    if recorded is not None:
        return recorded
    return member_type(target, receiver, node)


def get_subscript_type(node: ast.Subscript, module: PythonModule,
                        containers: List[ContainerInterface],
                        container: PythonNode) -> PythonType:
    value_type = get_type(node.value, containers, container)
    if value_type is None:
        # The subscripted expression refers to something unknown in the given
        # context (see _do_get_type).
        return None
    def subscript_type(value: PythonType) -> PythonType:
        if isinstance(node.slice, ast.Slice) and value.name == TUPLE_TYPE:
            # The type of a tuple slice is the one of the variable it is assigned to.
            tuple_type = assigned_type(node, TUPLE_TYPE, containers, container)
            if tuple_type:
                return tuple_type
        return _case_subscript_type(value, module, node)
    return _per_case([value_type], subscript_type)


def assigned_type(node: ast.expr, expected: str, containers: List[ContainerInterface],
                  container: PythonNode) -> Optional[GenericType]:
    """
    The type, without None, of the variable ``node`` is directly assigned to,
    if one of class ``expected``.
    """
    parent = getattr(node, '_parent', None)
    if not (isinstance(parent, (ast.Assign, ast.AnnAssign)) and node is parent.value):
        return None
    target = parent.targets[0] if isinstance(parent, ast.Assign) else parent.target
    type = get_type(target, containers, container)
    if isinstance(type, UnionType) and type.may_be_none():
        type = type.non_none()
    if isinstance(type, GenericType) and not type.splits() and type.python_class.name == expected:
        return type
    return None


def _get_subscript_type(value_type: PythonType, module: PythonModule,
                        node: ast.Subscript) -> PythonType:
    """The type of ``node``, a subscript of a value of type ``value_type``."""
    return _per_case([value_type], lambda value: _case_subscript_type(value, module, node))


def _case_subscript_type(value_type: PythonType, module: PythonModule,
                         node: ast.Subscript) -> PythonType:
    if isinstance(value_type, TypeVar):
        return _case_subscript_type(value_type.bound, module, node)
    if value_type.name == TUPLE_TYPE:
        if isinstance(node.slice, ast.Slice):
            raise UnsupportedException(node, 'tuple slicing')
        if (isinstance(node.slice, ast.UnaryOp) and
                isinstance(node.slice.op, ast.USub) and
                isNum(node.slice.operand)):
            return _item_type(value_type, -node.slice.operand.value, module, node)
        elif isNum(node.slice):
            return _item_type(value_type, node.slice.value, module, node)
    elif isinstance(node.slice, ast.Slice):
        return value_type
    return _element_type(value_type, module, node)


def get_item_type(value_type: PythonType, index: int, module: PythonModule,
                  node: ast.AST) -> PythonType:
    """The type of the element at ``index`` of a value of type ``value_type``."""
    return _per_case([value_type], lambda value: _item_type(value, index, module, node))


def _item_type(value_type: PythonType, index: int, module: PythonModule,
               node: ast.AST) -> PythonType:
    if value_type.name == TUPLE_TYPE:
        args = value_type.type_args
        if -len(args) <= index < len(args):
            return args[index]
    return _element_type(value_type, module, node)


def _element_type(value_type: PythonType, module: PythonModule,
                  node: ast.AST) -> PythonType:
    """
    The type of an element of a value of type ``value_type`` at an index not
    known; ``node`` is the position for errors.
    """
    if isinstance(value_type, TypeVar):
        return _element_type(value_type.bound, module, node)
    if value_type.name == TUPLE_TYPE:
        args = value_type.type_args
        if not args:
            # Tuple[()] has no elements, so no element type is ever observed.
            return module.global_module.classes[OBJECT_TYPE]
        # As mypy has it: the union of the element types that are not subtypes
        # of another one.
        return union_of([arg for arg in args
                         if not any(arg.issubtype(other) and not other.issubtype(arg)
                                    for other in args)])
    elif value_type.name == LIST_TYPE:
        return _type_arg(value_type, 0, node)
    elif value_type.name == SET_TYPE:
        return _type_arg(value_type, 0, node)
    elif value_type.name in DICT_LIKE_TYPES:
        # FIXME: This is very unfortunate, but right now we cannot handle this
        # generically, so we have to hard code these two cases for the moment.
        return _type_arg(value_type, 1, node)
    elif value_type.name in (RANGE_TYPE, BYTES_TYPE, BYTEARRAY_TYPE, PBYTESEQ_TYPE):
        return module.global_module.classes[INT_TYPE]
    elif value_type.name == PSEQ_TYPE:
        return _type_arg(value_type, 0, node)
    elif value_type.name == PSET_TYPE:
        return _type_arg(value_type, 0, node)
    elif value_type.name == PMSET_TYPE:
        return _type_arg(value_type, 0, node)
    elif value_type.get_func_or_method('__getitem__'):
        return member_type(value_type.get_func_or_method('__getitem__'), value_type, node)
    else:
        raise UnsupportedException(
            node, 'the elements of a value of type {}'.format(type_text(value_type)))


def _type_arg(value_type: PythonType, index: int, node: ast.AST) -> PythonType:
    """
    The type argument of ``value_type`` at ``index``, which a generic class named
    without its arguments does not have.
    """
    if not isinstance(value_type, GenericType):
        raise UnsupportedException(node, UNKNOWN_ELEMENT_TYPE)
    return value_type.type_args[index]


def get_iteration_type(value_type: PythonType, module: PythonModule,
                       node: ast.AST) -> PythonType:
    """The type of an element iteration over a value of type ``value_type`` gives."""
    def iteration_type(value_type: PythonType) -> PythonType:
        if isinstance(value_type, TypeVar):
            return iteration_type(value_type.bound)
        if value_type.name in DICT_LIKE_TYPES:
            # FIXME: This is very unfortunate, but right now we cannot handle this
            # generically, so we have to hard code these two cases for the moment.
            return _type_arg(value_type, 0, node)
        return _element_type(value_type, module, node)
    return _per_case([value_type], iteration_type)


def common_supertype(types: List[PythonType]) -> Optional[PythonType]:
    """
    Returns the common supertype of all types in the list. The list may not
    be empty.
    """
    assert types
    if len(types) == 1:
        return types[0]
    current = types[0]
    for new in types[1:]:
        current = pairwise_supertype(current, new)
    return current


def pairwise_supertype(t1: PythonType, t2: PythonType) -> Optional[PythonType]:
    """
    Returns the common supertype of 't1' and 't2', if any.
    """
    if t1.issubtype(t2):
        return t2
    if t2.issubtype(t1):
        return t1
    if isinstance(t1, UnionType) or isinstance(t2, UnionType):
        return union_of([t1, t2])
    if (isinstance(t1, GenericType) and isinstance(t2, GenericType) and
            t1.python_class is t2.python_class and
            t1.python_class.name in COVARIANT_TYPES and
            len(t1.type_args) == len(t2.type_args) and
            t1.exact_length == t2.exact_length):
        # For a covariant constructor the supertype can be formed argument-wise,
        # e.g. the common supertype of Type[bool] and Type[str] is Type[object].
        args = [pairwise_supertype(a1, a2)
                for a1, a2 in zip(t1.type_args, t2.type_args)]
        if all(arg is not None for arg in args):
            return GenericType(t1.python_class, args, t1.exact_length)
    if (not t1.superclass and not t2.superclass):
        return None
    if not t1.superclass:
        return pairwise_supertype(t2.superclass, t1)
    return pairwise_supertype(t2, t1.superclass)