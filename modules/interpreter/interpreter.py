from modules.interpreter.lexer import *
from modules.interpreter.ast import *
from modules.interpreter.memory import *

def void():
    pass

class Interpreter:
    ast:AstBuilder = None
    line:int = 0
    memory: Memory = None

    def copy(self):
        iner = Interpreter()
        iner.memory = self.memory.copy()
        iner.line = self.line
        iner.ast = self.ast.copy() 
        iner.start_pos = self.start_pos
             
        iner.parser = Parser(iner.memory)
        return iner

    def __dict__(self):
        di = {
            "memory": self.memory.__dict__(),
            "line": self.line,
            "start_pos": self.start_pos,
            "ast": self.ast.__dict__()
        }
        return di

    def __init__(self, rawSrc="", filename = "__file__"):
        if rawSrc == "":
            if filename == "__file__": return 
            with open(filename, "r", encoding="utf-8") as f:
                rawSrc = f.read()
        self.start_pos = -1
        self.memory = Memory()
        errors = {}
        attrs = [
            "creature", 
            "faction", 
            "health", 
            "vision", 
            "lifespan"
        ]
        lexed = Lexer(rawSrc)
        self.ast = AstBuilder(lexed.TokenizeSource())
        self.ast.ExtractStructures(memory=self.memory)
        for GotosLabel in self.ast.gotoslabels:
            if FindLabel(GotosLabel, self.ast.Ast) == -1:
                raise Exception("Semantic exceptions, label unknow")

        self.start_pos = FindLabel("start", self.ast.Ast)
        idx = self.start_pos
        if idx == -1:
            raise Exception("Entry point unknow")

        #* En el pdf se dice q todo lo que esta antes de start:
        #* es un header por tanto no debe haber labels antes de start
        #* de todas formas start se busca usualmente
        tmp_loadeds = []
        for i in range(idx):
            
            li = self.ast.Ast[i]
            if (i == 0 and li.subtokens[0].value != "creature"
                    and any(item.subtokens[0].value == "creature" for item in self.ast.Ast[:idx])):
                raise SintaxisException("First non empty line must be creature $NAME")
            
            if li.type & FUNCTION:
                continue
            if len(li.subtokens) != 2:
                raise SintaxisException(f"Invalid header at line [{li.line}]")        
            head = li.subtokens[0].name
            val = li.subtokens[1].value
            if not (head in attrs):
                raise SintaxisException("Invalid header")  
            value = Token(val)
            value.GetType(operators, keywords)     
            if head in ["health","vision","lifespan"]:
                if value.type != NUMBER :
                    raise SintaxisException(f"Invalid value for attribute [{head}] at line [{li.line}]")
                if value.value <= 0:
                    raise SintaxisException(f"Invalid value for attribute [{head}] at line [{li.line}] most be greater than 0")

            if head == "creature":
                self.memory.alloc_const("species", value)
                            
            self.memory.alloc_const(head, value)
            
            tmp_loadeds.append(head)
        #* Checking creatures attributes
        for attr in attrs:
            cnt = tmp_loadeds.count(attr)
            if cnt == 0:
                raise SintaxisException(f"Creature with missing attribute [{attr}] error at file: [{filename}]")

            if cnt > 1:
                raise SintaxisException(f"Creature with duplicated attribute [{attr}] error at file: [{filename}]")

        self.memory.alloc_const("x", Token(0,NUMBER))
        self.memory.alloc_const("y", Token(0,NUMBER))
        self.memory.alloc_const("NONE", Token(-1,NUMBER))
        self.memory.alloc_const("GROUND", Token(0,NUMBER))
        self.memory.alloc_const("OBJECT", Token(1,NUMBER))
        self.memory.alloc_const("ALLY", Token(2,NUMBER))
        self.memory.alloc_const("ENEMY", Token(3,NUMBER))
        self.memory.alloc_const("age", Token(0, NUMBER))
        self.line = idx
        self.parser = Parser(self.memory)


    def query(self, attr):
        return self.memory.query(attr)

    def Step(self):
        try:
            return self._Step()
        except InterpreterException as e:
            instruction = self.ast.Ast[self.line]
            e.AddLine(instruction.line)
            raise e
        
    def _Step(self,Iterations = 0):
        if self.line >= len(self.ast.Ast):
            self.line = self.start_pos
            return self._Step(Iterations + 1)
        
        if Iterations > 100:
            raise LoopExecutionException("Infinite loop detected")
        
        ip = self.ast.Ast[self.line]
        #*Aqui voy a ignorar las label
        if ip.type & LABEL:
            self.line += 1
            return self._Step(Iterations )
            
        code, out = ip.Execute(self.parser)
        

        #* Branch Control
        if code & USES_TURN:
            if code & CONTINUE:
                return True
            self.line += 1    
            return True
            
        if code & FINDING:
            self.line = FindLabel(out,self.ast.Ast)
            if self.line == -1:
                raise SintaxisException(f"Label {out} no encontrado")
            return self._Step(Iterations + 1)     
        
        elif code & CONTINUE:
            return self._Step(Iterations + 1)   
        
        elif (code & USES_TURN) == 0:
            self.line+=1
            return self._Step(Iterations + 1)

        raise Exception("Unknown error in interpreter step")

    
    def ReduceLifespan(self):
        self.memory.alloc_const("lifespan", Token(self.memory.query("lifespan").value - 1, NUMBER))

    def AdvanceTick(self):
        self.IncrementAge()
        health = self.Health().value - 1
        self.memory.alloc_const("health", Token(health, NUMBER))

    def IncrementAge(self):
        a = self.Age()
        a.value += 1
        self.memory.alloc_const("age", a) 

    def X(self):
        return self.memory.query("x")

    def Y(self):
        return self.memory.query("y")

    def Age(self):
        return self.memory.query("age")
      
    def Lifespan(self):
        return self.memory.query("lifespan")
    
    def Vision(self):
        return self.memory.query("vision")
    
    def Faction(self):
        return self.memory.query("faction")
    
    def Health(self):
        return self.memory.query("health")