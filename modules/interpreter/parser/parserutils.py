
from modules.interpreter.statics import *
from modules.interpreter.exceptions import *
from modules.interpreter.tokens.tokens_utils import IsOperator, is_unary

def getPrio(value):
    if value.data.get("neg", False):
        return 5
    op = value.value
    if op == "or":
        return 0
    if op == "and":
        return 1
    if op in ("==", "!=", "<", "<=", ">", ">=", "=>", "<=>"):
        return 2
    if op in ("+", "-"):
        return 3
    if op in ("<<", ">>", "%", "*", "/"):
        return 4
    if op in ("**", "!"):
        return 5
    if op == "=":
        return -1
    return -1

def asign(a, b, mem):
    a.value = b.value
    mem.alloc(a.name, a)
   
    
def UnaryOP(a,op):
    return una[op.value](a)

operations = {
    "+":lambda a, b: a.value + b.value,
    "-":lambda a, b: a.value - b.value,
    "*":lambda a, b: a.value * b.value,
    "/":lambda a, b: a.value // b.value,
    "<<":lambda a,b: a.value << b.value,
    ">>":lambda a,b: a.value >> b.value,
    "**":lambda a,b: a.value ** b.value,
    "not":lambda a:  not a.value,
    "or":lambda a, b: int(bool(a.value) or bool(b.value)),
    "xor":lambda a, b: a.value ^ b.value,
    "and":lambda a, b: int(bool(a.value) and bool(b.value)),
    "!=": lambda a, b: a.value != b.value,
    "==": lambda a, b: a.value == b.value,
    "<=": lambda a, b: a.value <= b.value,
    ">=": lambda a, b: a.value >= b.value,
    "<": lambda a, b: a.value < b.value,
    ">": lambda a, b: a.value > b.value,
    "%": lambda a, b: a.value % b.value,
    "=>": lambda a,b: (not a.value) | b.value,
    "<=>": lambda a,b: ((not a.value) | b.value) ^ ((not b.value) | a.value),
    "=": asign
}
def isdelim(s):
    return True if s == " " else False

def _not(a):
    return not a.value

def neg(a):
    return  -a.value

def plus(a):
    return a.value


una = {
    "-": neg,
    "+": plus,
    "not": _not
}


def process_op(b,a,op, mem):
    if op.value == "=":
        return operations[op.value](a,b,mem)
    if op.value in ("and", "or"):
        return operations[op.value](a, b)
    astr = bool(a.type & STRING) or isinstance(a.value, str)
    bstr = bool(b.type & STRING) or isinstance(b.value, str)
    anum = bool(a.type & NUMBER) or isinstance(a.value, int)
    bnum = bool(b.type & NUMBER) or isinstance(b.value, int)
    if op.value in ("==", "!="):
        if astr != bstr:
            raise ExpresionException(f"Invalid operation [{op.value}] with incompatible types")
    elif not (anum and bnum):
        raise ExpresionException(f"Invalid operation [{op.value}] with incompatible types")
    return operations[op.value](a,b)
