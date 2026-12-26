"""
Copyright (c) 2019 ETH Zurich
This Source Code Form is subject to the terms of the Mozilla Public
License, v. 2.0. If a copy of the MPL was not distributed with this
file, You can obtain one at http://mozilla.org/MPL/2.0/.
"""

import ast
import json
import os

DEFAULT_CLIENT_SOCKET = "tcp://localhost:5555"
# Bind to loopback only so the server is not reachable from the network.
DEFAULT_SERVER_SOCKET = "tcp://127.0.0.1:5555"


LITERALS = ['True', 'False', 'None']

BUILTINS = ['cast',
            'int',
            'float',
            'isinstance',
            'bool',
            'id',
            'len',
            'str',
            'set',
            'super',
            'range',
            'type',
            'list',
            'tuple',
            'enumerate',
            'bytearray',
            'bytes',
            'pow']

EXTENDABLE_BUILTINS = [
    'object',
    'BaseException',
    'Exception',
    'BaseLock',
    'Lock',
    'int',
    'IntEnum'
]

THREADING = ['Thread']

# The built-in predicates that stand for the permission to a field of the
# library, with that field.
BUILTIN_PREDICATE_FIELDS = {
    'list_pred': 'list_acc',
    'set_pred': 'set_acc',
    'dict_pred': 'dict_acc',
    'bytearray_pred': 'bytearray_acc',
}

BUILTIN_PREDICATES = list(BUILTIN_PREDICATE_FIELDS) + ['MayStart', 'ThreadPost']

FUNCTION_DOMAIN_NAME = 'Function'

MAY_SET_PRED = '_MaySet'

IS_DEFINED_FUNC = '_isDefined'

ASSUMING_FUNC = '_assuming'

ASSERTING_FUNC = '_asserting'

NAME_QUANTIFIER_VAR = '_name'

COMBINE_NAME_FUNC = '_combine'

GLOBAL_IS_DEFINED_FUNC = '_isDefinedG'

CHECK_DEFINED_FUNC = '_checkDefined'

GLOBAL_CHECK_DEFINED_FUNC = '_checkDefinedG'

ARBITRARY_BOOL_FUNC = '_int_to_bool'

JOINABLE_FUNC = '_joinable'

THREAD_POST_PRED = '_thread_post'

THREAD_START_PRED = '_thread_start'

THREAD_DOMAIN = 'Thread'

METHOD_ID_DOMAIN = 'ThreadingID'

GET_ARG_FUNC = 'getArg'

GET_OLD_FUNC = 'getOld'

GET_METHOD_FUNC = 'getMethod'

GLOBAL_VAR_FIELD = '_val'

NAME_DOMAIN = '_Name'

COMBINED_NAME_ACCESSOR = '_get_combined_name'

COMBINED_PREFIX_ACCESSOR = '_get_combined_prefix'

SINGLE_NAME = '_single'

INTERNAL_NAMES = [
    'FuncTriple',
    'ft_get1',
    'ft_get2',
    'ft_get2',
    'ft_create',
    'A1',
    'A2',
    'A3',
    'PyType',
    'extends_',
    'issubtype',
    'isnotsubtype',
    'typeof',
    'get_type_arg1',
    'get_type_arg2',
    'get_type_nargs0',
    'get_type_nargs1',
    'issubtype_transitivity',
    'issubtype_reflexivity',
    'extends_implies_subtype',
    'issubtype_exclusion',
    'issubtype_exclusion_2',
    'issubtype_exclusion_propagation',
    'Thread',
    JOINABLE_FUNC,
    THREAD_POST_PRED,
    THREAD_START_PRED,
    METHOD_ID_DOMAIN,
    GET_ARG_FUNC,
    GET_OLD_FUNC,
    GET_METHOD_FUNC,
    MAY_SET_PRED,
    IS_DEFINED_FUNC,
    CHECK_DEFINED_FUNC,
    FUNCTION_DOMAIN_NAME,
    ARBITRARY_BOOL_FUNC,
    GLOBAL_VAR_FIELD,
    NAME_QUANTIFIER_VAR,
    COMBINE_NAME_FUNC,
    NAME_DOMAIN,
    COMBINED_NAME_ACCESSOR,
    COMBINED_PREFIX_ACCESSOR,
    SINGLE_NAME,
    '_is_single',
    '_is_combined',
    '_ObjectId',
    '_object_id',
    '_object_id_inv',
    'm',     # the following are used in various
    'X',     # places in the resources/... files.
    'Y',
    'id',
    't',
    'g',
    'x',
    'n',
    'n1',
    'n2',
    'Low',
    'key',
    'guard',
    'value',
    ASSUMING_FUNC,
    ASSERTING_FUNC
]

VIPER_KEYWORDS = [
    'result',
    'Int',
    'Perm',
    'Bool',
    'Ref',
    'Rational',
    'true',
    'false',
    'null',
    'import',
    'method',
    'function',
    'predicate',
    'program',
    'domain',
    'axiom',
    'var',
    'returns',
    'field',
    'define',
    'wand',
    'requires',
    'ensures',
    'invariant',
    'fold',
    'unfold',
    'inhale',
    'exhale',
    'new',
    'assert',
    'assume',
    'package',
    'apply',
    'elseif',
    'goto',
    'label',
    'fresh',
    'constraining',
    'Seq',
    'Set',
    'Multiset',
    'union',
    'intersection',
    'setminus',
    'subset',
    'unfolding',
    'in',
    'folding',
    'applying',
    'packaging',
    'old',
    'lhs',
    'let',
    'forall',
    'exists',
    'forperm',
    'acc',
    'wildcard',
    'write',
    'none',
    'epsilon',
    'perm',
    'unique',
    'range',
    'domain',
    'Map']

LEGAL_MAGIC_METHODS = {
    '__eq__',
    '__ne__',
    '__gt__',
    '__ge__',
    '__lt__',
    '__le__',

    '__add__',
    '__sub__',
    '__mul__',
    '__matmul__',
    '__truediv__',
    '__floordiv__',
    '__mod__',
    '__divmod__',
    '__pow__',
    '__lshift__',
    '__rshift__',
    '__and__',
    '__or__',
    '__xor__',
    
    '__neg__',
    '__pos__',
    '__invert__',
  

    '__radd__',
    '__rsub__',
    '__rmul__',
    '__rmatmul__',
    '__rtruediv__',
    '__rfloordiv__',
    '__rmod__',
    '__rdivmod__',
    '__rpow__',
    '__rlshift__',
    '__rrshift__',
    '__rand__',
    '__rxor__',
    '__ror__',

    '__init__',
    '__post_init__',
    '__enter__',
    '__exit__',
    '__str__',
    '__repr__',
    '__len__',
    '__bool__',
    '__format__',
    '__hash__',

    '__getitem__',
    '__setitem__',
    '__delitem__',
    '__contains__',

    '__iadd__',
    '__isub__',
    '__imul__',
    '__imatmul__',
    '__itruediv__',
    '__ifloordiv__',
    '__imod__',
    '__ipow__',
    '__ilshift__',
    '__irshift__',
    '__iand__',
    '__ior__',
    '__ixor__',
}

RESULT_NAME = '_res'

ERROR_NAME = '_err'

END_LABEL = '__end'

LIST_TYPE = 'list'

RANGE_TYPE = 'range'

PSEQ_TYPE = 'PSeq'

PBYTESEQ_TYPE = 'PByteSeq'

PSET_TYPE = 'PSet'

PMSET_TYPE = 'PMultiset'

TUPLE_TYPE = 'tuple'

DICT_TYPE = 'dict'

DICT_LIKE_TYPES = (DICT_TYPE, 'defaultdict', 'ExpiringDict')

SET_TYPE = 'set'

STRING_TYPE = 'str'

BYTES_TYPE = 'bytes'

BYTEARRAY_TYPE = 'bytearray'

INT_TYPE = 'int'

PERM_TYPE = 'perm'

FLOAT_TYPE = 'float'

BOOL_TYPE = 'bool'

ELLIPSIS_TYPE = 'EllipsisType'
TYPE_TYPE = 'type'

# The largest arity of tuple.sil's tuple constructors.
TUPLE_MAX_ARITY = 9

# Type constructors whose type arguments are covariant rather than invariant:
# Tuple[A, B] and Type[C] both accept subtypes in argument position.
COVARIANT_TYPES = {TUPLE_TYPE, TYPE_TYPE}

PRIMITIVE_PREFIX = '__prim__'

PRIMITIVE_INT_TYPE = PRIMITIVE_PREFIX + INT_TYPE

PRIMITIVE_PERM_TYPE = PRIMITIVE_PREFIX + PERM_TYPE

PRIMITIVE_BOOL_TYPE = PRIMITIVE_PREFIX + BOOL_TYPE

PRIMITIVE_SEQ_TYPE = PRIMITIVE_PREFIX + 'Seq'

PRIMITIVE_SET_TYPE = PRIMITIVE_PREFIX + 'Set'

PRIMITIVE_MSET_TYPE = PRIMITIVE_PREFIX + 'Multiset'

PRIMITIVE_TYPE_TYPE = 'PyType'


OBJECT_TYPE = 'object'

CALLABLE_TYPE = 'Callable'

PRIMITIVES = {PRIMITIVE_INT_TYPE, PRIMITIVE_BOOL_TYPE, PRIMITIVE_SEQ_TYPE,
              PRIMITIVE_SET_TYPE, CALLABLE_TYPE, PRIMITIVE_MSET_TYPE, PRIMITIVE_TYPE_TYPE}

BOXED_PRIMITIVES = {INT_TYPE, BOOL_TYPE}

NAME_VAR = '__name__'

FILE_VAR = '__file__'

MODULE_VARS = (NAME_VAR, FILE_VAR)

MAIN_METHOD_NAME = '__main__'

MYPY_SUPERCLASSES = {
    'Sized',
}

EVAL_IO_SIGNATURE = ('eval_io', 'func', 'arg', 'result')

# Types of mypy that are represented by a built-in class in Nagini, with the
# type arguments of the representation, as templates (Analyzer._template_type)
# of the mypy type's.
TYPE_ALIASES = {
    # We cheat and represent type enumerate as a list of pairs.
    'builtins.enumerate': (LIST_TYPE, [(TUPLE_TYPE, [INT_TYPE, 0])]),
    # Nothing but int is supported as an index.
    'typing.SupportsIndex': (INT_TYPE, []),
    'typing_extensions.SupportsIndex': (INT_TYPE, []),
    # What d.keys() and d.values() give.
    '_collections_abc.dict_keys': (SET_TYPE, [0]),
    '_collections_abc.dict_values': (LIST_TYPE, [1]),
}

IGNORED_IMPORTS = {'__future__',
                   '_importlib_modulespec',
                   'abc',
                   'builtins',
                   'dataclasses',
                   'enum',
                   'nagini_contracts',
                   'nagini_contracts.adt',
                   'nagini_contracts.contracts',
                   'nagini_contracts.io_contracts',
                   'nagini_contracts.obligations',
                   'nagini_contracts.thread',
                   'sys',
                   'types',
                   'typing',
                   'typing_extensions'
                   }

with open(os.path.join(os.path.dirname(os.path.dirname(__file__)), 'resources',
                       'builtins.json')) as _builtins:
    _NATIVE = json.load(_builtins)

# The modules whose members are modeled in Silver, as builtins.json declares them under
# `modules`: an import binds those members, and the module's own file is neither checked
# nor translated.
NATIVE_MODULES = frozenset(_NATIVE['modules'])

# The classes builtins.json models.
NATIVE_CLASSES = frozenset(_NATIVE) - {'global', 'modules'}

IGNORED_MODULE_NAMES = {
    '_importlib_modulespec': [],
    'abc': [],
    'builtins': [],
    'dataclasses': [],
    'enum': [],
    'nagini_contracts': [],
    'nagini_contracts.contracts': [],
    'nagini_contracts.io_contracts': [],
    'nagini_contracts.obligations': ['BaseLock'],
    'sys': [],
    'types': [],
    'typing': [],
}

COMPARISON_FUNCTIONS = {
    ast.Eq: '__eq__',
    ast.NotEq: '__ne__',
    ast.Gt: '__gt__',
    ast.GtE: '__ge__',
    ast.Lt: '__lt__',
    ast.LtE: '__le__',
}

UNARY_OPERATOR_FUNCTIONS = {
    ast.UAdd: '__pos__',
    ast.USub: '__neg__',
    ast.Invert: '__invert__',
}

LEFT_OPERATOR_FUNCTIONS = {
    ast.Add: '__add__',
    ast.Sub: '__sub__',
    ast.Mult: '__mul__',
    ast.MatMult: '__matmul__',
    ast.Div: '__truediv__',
    ast.FloorDiv: '__floordiv__',
    ast.Mod: '__mod__',
    ast.Pow: '__pow__',
    ast.LShift: '__lshift__',
    ast.RShift: '__rshift__',
    ast.BitAnd: '__and__',
    ast.BitOr: '__or__',
    ast.BitXor: '__xor__',
}

INPLACE_OPERATOR_FUNCTIONS = {
    ast.Add: '__iadd__',
    ast.Sub: '__isub__',
    ast.Mult: '__imul__',
    ast.MatMult: '__imatmul__',
    ast.Div: '__itruediv__',
    ast.FloorDiv: '__ifloordiv__',
    ast.Mod: '__imod__',
    ast.Pow: '__ipow__',
    ast.LShift: '__ilshift__',
    ast.RShift: '__irshift__',
    ast.BitAnd: '__iand__',
    ast.BitOr: '__ior__',
    ast.BitXor: '__ixor__',
}

RIGHT_OPERATOR_FUNCTIONS = {
    ast.Add: '__radd__',
    ast.Sub: '__rsub__',
    ast.Mult: '__rmul__',
    ast.MatMult: '__rmatmul__',
    ast.Div: '__rtruediv__',
    ast.FloorDiv: '__rfloordiv__',
    ast.Mod: '__rmod__',
    ast.Pow: '__rpow__',
    ast.LShift: '__rlshift__',
    ast.RShift: '__rrshift__',
    ast.BitAnd: '__rand__',
    ast.BitOr: '__ror__',
    ast.BitXor: '__rxor__',
}