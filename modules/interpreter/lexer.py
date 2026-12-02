from modules.interpreter.tokens.gtoken import Token
from modules.interpreter.statics import *
from modules.interpreter.exceptions import *


class Lexer:

    def __init__(self, code):
        code = code.replace("\t","  ")
        code = code.replace("\r","  ")
        code = code.split("\n")
        self.code = code

    def Tokenize(self, expr: str) -> list[Token]:
        expr = expr.strip()
        if expr == "":
            return []
        pos = 0
        act_tok = ""
        tokens = []
        start_str = None
        in_str = False
        
        while pos <= len(expr):

            if pos < len(expr) and ((not expr[pos] in operators + [" "]) or in_str):
                act_tok += expr[pos]
                if start_str == None and expr[pos] in ['\"', "\'"]:
                    in_str = not in_str
                    start_str = expr[pos]

                elif expr[pos] == start_str:
                    in_str = not in_str
                    start_str = None
            else:
                dis = -1
                act_tok = act_tok.strip()
                tokens.append(Token(act_tok))

                if pos < len(expr):
                    dis -= 1

                p = False
                if act_tok == "":
                    tokens.pop()
                    p = True

                if dis == -2:
                    tokens.append(Token(expr[pos]))
                    while pos + 1 != len(expr) and expr[pos] + expr[pos + 1] in operators:
                        tokens[len(tokens) - 1].value += expr[pos + 1]
                        pos += 1

                if p:
                    pos += 1
                    continue

                t_token:Token = tokens[len(tokens) + dis]
                t_token.GetType(operators, keywords)
                act_tok = ""

            pos += 1

        if in_str:
            raise SintaxisException("Unterminated string: "+ act_tok)

        line_tokens = []

        for i,tok in enumerate(tokens):
            if tok.value == "#" and tok.type != STRING:
                tokens = tokens[:i]
                break
            
        for i in range(len(tokens)):
            line:Token = tokens[i]
            line.GetType(operators, keywords)
            if line.type == NIL:
                splited_tokens = self.Tokenize(line.value)
                for t in splited_tokens:
                    if t == []:
                        continue

                    line_tokens.append(t[0])
            else:
                line_tokens.append(line)
        for t in line_tokens:
            if t.type == NIL:
                raise SintaxisException(f"Sintax error with token [{t.value}]")

        return line_tokens

    def getErrs(self,  expr):
        expr = expr.split(' ')
        if len(expr) == 1:
            tk = Token(expr[0])
            tk.GetType(operators, keywords)
            return [[tk]]
        arr = []
        for x in expr:
            arr.append(self.Tokenize(x))

        return arr

    def str2Token(self,expr):
        expr = expr.strip()
        res = self.Tokenize(expr)
        li = Token(expr)
        li.type = LINE
        li.subtokens = res
        return li

    def TokenizeSource(self)-> list[Token]:
        lines = []
        p = 0
        for line in self.code:
            p += 1
            li = self.ProcessRawLine(line, p)
            if li == None:
                continue
            lines.append(li)
        return lines

    def ProcessRawLine(self, line: str, p: int):
        quote = None
        for index, char in enumerate(line):
            if quote is not None:
                if char == quote:
                    quote = None
            elif char in ("'", '"'):
                quote = char
            elif char == "#":
                line = line[:index]
                break

        line = line.strip()
        if line == "":
            return None

        t_line = self.str2Token(line)
        t_line.line = p

        for j in range(len(t_line.subtokens)):
            t_line.subtokens[j].line = p

        if len(t_line.subtokens) < 1:
            return None

        return t_line