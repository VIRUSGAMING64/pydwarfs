
#* Types
NIL = 0
NUMBER = 1
STRING = 2
POINTER = 4
OPERATOR = 8
VARIABLE = 16
KEYWORD = 32
LINE = 64
CODE = 128
COMMENT = 256
CONDITION = 512
LOOP = 1024
LABEL = 2048
GOTO = 4096
FUNCTION = 8192
FUNCCALL = 16384
ASIGNMENT = 32768
USES_TURN = 65536

#* OPCODES
NORMAL = 1
FINDING = 2
RETURNING = 4
CONTINUE = 8

P0 = [
    "=",
    "==",
    "<=>",
    "=>",
    "!=",
    "<=",
    ">=",
    "<",
    ">",
    "not",
]

P1 = [    
    "and",
    "or",
    "xor",
    "+",
    "-",
]

P2 = [
    "<<",
    ">>",
    "%",
    "*",
    "/",
]

P3 = [
    "**",
]

operators =  [
    "!",
    ")",
    "(",
    "]",
    "[",
    ",",
    "#"
]

unarysops = [
    "not", "-", "+"
]

operators += P0 + P1 + P2 + P3

keywords = [
    "goto",
    "if",
    "while",
    "func",
    "var",
    "for",
    "end"

]

maths = {
    "=":"=",
    "<":"=",
    ">":"=",
    "=": ">",
    ">": ">",
    "<": "<",
    "*": "*"
}
