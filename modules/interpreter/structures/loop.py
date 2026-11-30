from modules.interpreter.parser.parser import Parser
from modules.interpreter.tokens.gtoken import Token
from modules.interpreter.statics import *
import modules.interpreter.tokens.tokens_utils as tk_utils
from modules.interpreter.exceptions import *
from modules.interpreter.structures.structure import *

class Loop(Structure):
    def __init__(self, lines, parent = None):
        super().__init__(lines[1:], parent)
        base = lines[0]
        self.base_token = base
        self.line = base.line
        self.type = LOOP
        self.name = "__LOOP__"
        self.expr = base.subtokens[1 : ]
        self.ip = 0

    def __dict__(self):
        di = super().__dict__()
        del di["value"]
        del di["data"]
        return di

    def copy(self):
        lo = Loop.__new__(Loop)
        lo.base_token = self.base_token.copy()
        lo.type = LOOP
        lo.ip = 0
        lo.data = self.data.copy()
        lo.value = self.value
        lo.expr = [x.copy() for x in self.expr]
        lo.name = self.name
        lo.line = self.line
        lo.forced = self.forced
        lo.subtokens = [x.copy() for x in self.subtokens]
        return lo

    def Execute(self, parser):  
            if len(self.subtokens) == 0:
                return CONTINUE,None #* Si cambio CONTINUE por NORMAL, se evitan los bucles infinitos
            if self.ip == 0 and not self.forced:
                if not self.EvalCond(parser):
                    return NORMAL,None
                
            if self.forced == True:
                self.forced = False
    
            expr=self.subtokens[self.ip]
            code, val = expr.Execute(parser)        
            if not(code & NORMAL):
                return code,val
            self.ip = (self.ip + 1) % len(self.subtokens)

            return CONTINUE|USES_TURN, None

    def EvalCond(self,parser: Parser):
        opcode, val = parser.EvalExpr(self.expr)
        return val.value