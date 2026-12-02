from modules.interpreter.statics import *
from modules.interpreter.tokens.gtoken import Token
import uuid
from modules.interpreter.exceptions import *
from modules.interpreter.utils import OnlyBitmask

builtins = [
    "move",
    "say",
    "wait",
    "name",
    "reproduce",
    "roar",
    "kill",
    "see",
    "attack",
    "consume"
]

class Builtins:
    WaitTempData:dict = None
    game = None
    def __init__(self, game = None):
        self.WaitTempData={}
        self.builtinfuncs = {
            "move": self.move,
            "say": self.say,
            "name": self.name,
            "wait": self.wait,
            "kill": self.kill,
            "reproduce": self.reproduce,
            "consume": self.consume,
            "see": self.see,
            "attack": self.attack,
            "roar": self.roar
        }

        self.argslens = {
            "move": 3,
            "say": 1,
            "wait": 1,
            "reproduce": 3,
            "kill": 0,
            "consume": 4,
            "see": 2,
            "attack": 3,
            "roar": 1,
            "name": 2
        }
        self.game = game

    def name(self, memory, args):
        try:
            x = int(args[0].value)
            y = int(args[1].value)
        except AttributeError:
            raise FuncCallException("Name arguments must be numbers")

        current_x = memory.query("x").value
        current_y = memory.query("y").value
        vision = memory.query("vision").value
        if (max(abs(x - current_x), abs(y - current_y)) > vision or
                not self.game.IsInsideMap(x, y)):
            name = ""
        else:
            name = self.game.GetName(x, y)
        return NORMAL|USES_TURN, Token(name, STRING)

        
    def consume(self, memory, args):
        dx = args[0].value
        dy = args[1].value
        attack = args[2].value
        heal = args[3].value
        for argument in args:
            if not (argument.type & NUMBER):
                raise FuncCallException("consume arguments must be numbers")
            
        if attack <= 0 or heal <= 0:
            raise FuncCallException("Attack and health most be greater than 0")
        if (dx not in (-1, 0, 1) or dy not in (-1, 0, 1) or attack <= 0):
            raise FuncCallException("attack direction must be between -1 and 1")
        
        for op in args:
            if not OnlyBitmask(op.type , [NUMBER,VARIABLE] ):
                raise FuncCallException("attack arguments must be numbers")

        self.attack(memory, args[:3])
        h = memory.query("health")
        h.value += heal
        memory.alloc_const("health", h)
        return NORMAL|USES_TURN, None

    def attack(self, memory, args):
        dx = args[0].value
        dy = args[1].value
        attack = args[2].value
        for argument in args:
            if not (argument.type & NUMBER):
                raise FuncCallException("consume arguments must be numbers")
               
        if attack <= 0:
            raise FuncCallException("Attack argument most be greater than 0")

        if (dx not in (-1, 0, 1) or dy not in (-1, 0, 1) or attack <= 0):
            raise FuncCallException("attack direction must be between -1 and 1")
        for op in args:
            if not OnlyBitmask(op.type , [NUMBER,VARIABLE] ):
                raise FuncCallException("attack argument must be numbers")

        xpos = memory.query("x")
        ypos = memory.query("y")
        target_x = xpos.value + dx
        target_y = ypos.value + dy
        entity = None if (dx == 0 and dy == 0) else self.game.GetEntityAt(target_x, target_y)
        if entity is not None:
            health = entity.memory.query("health")
            health.value -= attack
            entity.memory.alloc_const("health", health)
        else:
            obj = self.game.GetObjectAt(target_x, target_y)
            if obj is not None:
                obj.Count -= attack
                if obj.Count <= 0:
                    selected_map = (
                        self.game.GetSelectedMap()
                        if hasattr(self.game, "GetSelectedMap")
                        else self.game.Maps[0]
                    )
                    selected_map.Grid[target_y][target_x] = self.game.GetTerrainAt(target_x, target_y)
            else:
                terrain = self.game.GetTerrainAt(target_x, target_y)
                if terrain is not None:
                    terrain.Count = max(0, terrain.Count - attack)

        return NORMAL|USES_TURN, None
        

    def kill(self, memory, args):
        v=memory.query("health").copy()
        v.value = 0
        memory.alloc_const("health", v)
        return NORMAL|USES_TURN, None

    def move(self,memory, args):
        dx = args[0].value
        dy = args[1].value
        speed = args[2].value
        for argument in args:
            if not (argument.type & NUMBER):
                raise FuncCallException("consume arguments must be numbers")
                
        if speed <= 0:
            raise FuncCallException("Attack argument most be greater than 0")

        if (dx not in (-1, 0, 1) or dy not in (-1, 0, 1) or speed <= 0):
            raise FuncCallException("move direction must be between -1 and 1")
        
        for op in args:
            if not OnlyBitmask(op.type , [NUMBER,VARIABLE] ):
                raise FuncCallException("move arguments must be numbers")

        for _ in range(speed):
            xpos = memory.query("x") 
            ypos = memory.query("y") 
            ypos.value += dy
            xpos.value += dx
            if not self.game.IsInsideMap(xpos.value, ypos.value):
                break
            
            obj = self.game.GetObjectAt(xpos.value, ypos.value)
            ent = self.game.GetEntityAt(xpos.value, ypos.value)
            if (obj == None) and (ent == None):
                memory.alloc_const("x", xpos)
                memory.alloc_const("y", ypos)
            else: 
                break
        
        return NORMAL|USES_TURN, None


    def roar(self, memory, args):
        x = memory.query("x")
        y = memory.query("y")
        tmp_roar = Token(str(args[0].value), STRING)

        self.game.PostRoar([tmp_roar, x, y])
        ok = False
        for c in self.game.RunningCreatures:
            if c.memory.id == memory.id:
                ok = True
                self.game.AddLog(c,tmp_roar.value, True)
        if ok == False:
            raise Exception("Deuda tecnica: UNA CRIATURA NONE HACE ROAR")
        return NORMAL|USES_TURN, None

    def say(self,memory, args):
        cosa = args[0]
        ok = False
        for c in self.game.RunningCreatures:
            if c.memory.id == memory.id:
                ok = True
                self.game.AddLog(c,str(cosa.value), False)
        
        if ok == False:
            raise Exception("Deuda tecnica: UNA CRIATURA NONE HACE Say")
                
        return NORMAL, None

    def see(self, memory, args):

        for num in args:
            if not OnlyBitmask(num.type , [NUMBER,VARIABLE] ):
                raise FuncCallException("see arguments must be numbers")

        target_x, target_y = (arg.value for arg in args)
        current_x = memory.query("x").value
        current_y = memory.query("y").value
        vision = memory.query("vision").value

        if vision <= 0:
            raise FuncCallException("vision argument most be greater than 0")

        distance = max(abs(target_x - current_x), abs(target_y - current_y))
        if distance > vision:
            return NORMAL|USES_TURN, memory.query("NONE").value

        if self.game is None or not self.game.IsInsideMap(target_x, target_y):
            return NORMAL|USES_TURN, memory.query("OBJECT").value

        entity = self.game.GetEntityAt(target_x, target_y)
        if entity is not None:
            if entity.memory.id == memory.id or (
                entity.Faction().value == memory.query("faction").value
            ):
                return NORMAL|USES_TURN, memory.query("ALLY").value
            return NORMAL|USES_TURN, memory.query("ENEMY").value

        if self.game.GetObjectAt(target_x, target_y) is not None:
            return NORMAL|USES_TURN, memory.query("OBJECT").value

        return NORMAL|USES_TURN, memory.query("GROUND").value

    def wait(self,memory ,args):
        num = args[0]
        for argument in args:
            if not (argument.type & NUMBER):
                raise FuncCallException("consume arguments must be numbers")
        
        if not OnlyBitmask(num.type , [NUMBER,VARIABLE] ):
            raise FuncCallException("Wait arguments must be numbers")

        remaining = self.WaitTempData.get(memory.id, max(1, num.value))
        if remaining <= 1:
            self.WaitTempData.pop(memory.id, None)
            return NORMAL|USES_TURN, None
        self.WaitTempData[memory.id] = remaining - 1
        return CONTINUE|USES_TURN, None

    def reproduce(self,memory, args):
        #! Aqui hay un bug y es que las cosas no pueden estar en el setattr
        for argument in args:
            if not (argument.type & NUMBER):
                raise FuncCallException("consume arguments must be numbers")
        
        for num in args:
            if not OnlyBitmask(num.type , [NUMBER,VARIABLE] ):
                raise FuncCallException("reproduce arguments must be numbers")

        dx, dy, health = [arg.value for arg in args]
        if health <= 0:
            raise FuncCallException("num argument most be greater than 0")
                
        if (dx not in (-1, 0, 1) or dy not in (-1, 0, 1) or
            (dx == 0 and dy == 0) or health <= 0):
            raise FuncCallException("reproduce direction must be between -1 and 1")

        parent = None
        for creature in self.game.RunningCreatures:
            if creature.memory.id == memory.id:
                parent = creature
                break

        if parent == None:
            return NORMAL|USES_TURN, None

        if parent.Health().value <= health:
            return NORMAL|USES_TURN, None

        child_x = memory.query("x").value + dx
        child_y = memory.query("y").value + dy
        if not self.game.IsInsideMap(child_x,child_y):
            return NORMAL|USES_TURN, None

        if (self.game.GetTerrainAt(child_x, child_y) is None or
                self.game.GetObjectAt(child_x, child_y) is not None or
                self.game.GetEntityAt(child_x, child_y) is not None):
            return NORMAL|USES_TURN, None

        child = parent.copy()
        child.line = next(
            index for index, instruction in enumerate(child.ast.Ast)
            if instruction.type & LABEL and instruction.name == "start"
        )
        preserved = {
            "creature", "species", "faction", "health", "vision", "lifespan",
            "x", "y", "NONE", "GROUND", "OBJECT", "ALLY", "ENEMY", "age",
        }
        for name, value in list(child.memory.addrs.items()):
            if name not in preserved and not (value.type & FUNCTION):
                del child.memory.addrs[name]
                child.memory.consts.pop(name, None)

        child.memory.alloc_const("health", Token(health, NUMBER))
        child.memory.alloc_const("age", Token(0, NUMBER))
        child.memory.alloc_const("x", Token(child_x, NUMBER))
        child.memory.alloc_const("y", Token(child_y, NUMBER))
        child.memory.id =  uuid.uuid4()
        parent.memory.alloc_const(
            "health", Token(parent.Health().value - health, NUMBER)
        )
        self.game.RunningCreatures.append(child)
        return NORMAL|USES_TURN, None



GenericBuiltinFunctions = Builtins()