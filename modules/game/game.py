from modules.game.types.terrains import *
from modules.game.types.objects import *
from modules.game.types.map import *
from modules.interpreter import *
from modules.game.types.map import GameMap
from modules.game.utils import *
from modules.game.maths import *
import os
import random

DEFAULT_O_PATH = "objects"
DEFAULT_T_PATH = "terrains"
DEFAULT_M_PATH = "maps"
DEFAULT_C_PATH = "creatures"
GREATER = 2**64 - 1

class Roar:
    def __init__(self):
        self.Roars = []
    
    def PostRoar(self,list_roar):
        self.Roars.append(list_roar)

class Game(Roar):
    m_path = DEFAULT_M_PATH
    t_path = DEFAULT_T_PATH
    o_path = DEFAULT_O_PATH
    Terrains:list[GameTerrain] = None
    Objects:list[GameObject] = None
    Maps:list[GameMap] = None
    Creatures :list[Interpreter] = None
    RunningCreatures: list[Interpreter] = None
    Logs:list=None
    def __init__(self, m_path = DEFAULT_M_PATH, t_path = DEFAULT_T_PATH, o_path = DEFAULT_O_PATH, c_path = DEFAULT_C_PATH, seed=None):
        super().__init__()
        os.makedirs(m_path, exist_ok=True)
        os.makedirs(t_path, exist_ok=True)
        os.makedirs(o_path, exist_ok=True)
        os.makedirs(c_path, exist_ok=True)
        self.o_path = o_path
        self.t_path = t_path
        self.m_path = m_path
        self.c_path = c_path
        self.seed = seed
        self.Random = random.Random(seed)
        self.Objects = []
        self.Terrains = []
        self.Maps = []
        self.RunningCreatures = []
        self.Creatures = []
        self.Logs = []
        self.Width = 0
        self.Height = 0
        self.SelectedMap = -1
        self.Tick = 0

    def LoadLogs(self):
        if self.Logs == None:
            self.Logs = []
        return self.Logs

    def AddLog(self, creature: Interpreter, log: str, isroar: bool):
        self.Logs.append([creature, log, isroar])

    def AddSystemLog(self, log: str):
        self.Logs.append([None, log, False])

    def ClearCnt(self,cnt:int):
        self.Logs = self.Logs[:cnt]

    def kill(self):
        self.RunningCreatures.clear()


    def SelectMap(self, mapa):
        try:
            self.SelectedMap = self.Maps.index(mapa)
        except ValueError:
            raise ValueError("el mapa no esta cargado")

    def GetSelectedMap(self):
        if not self.Maps:
            return None
        if self.SelectedMap < 0:
            return self.Maps[0]
        return self.Maps[self.SelectedMap]

    def LoadTerrains(self):
        try:
            data = sorted(os.listdir(self.t_path))
        except Exception as e:
            self.AddSystemLog(f"Unable to load terrains from {self.t_path}: {e}")
            return
        for pth in data:
            if not pth.endswith(".te"):
                continue
            pth = os.path.join(self.t_path, pth)
            lines = [] 
            with open(pth, "rb") as file:
                buff = file.read()
                base = GameTerrainBuilder()  
                try:
                    if base.Initialize(buff):
                        self.Terrains.append(base.ToTerrain())
                    else:
                        self.AddSystemLog(f"Invalid terrain file: {pth}")
                except Exception as e:
                    self.AddSystemLog(f"Unable to load terrain {pth}: {e}")

    def LoadObjects(self):
        try:
            data = sorted(os.listdir(self.o_path))
        except Exception as e:
            self.AddSystemLog(f"Unable to load objects from {self.o_path}: {e}")
            return
        for pth in data:
            if not pth.endswith(".ob"):
                continue
            pth = os.path.join(self.o_path, pth)
            with open(pth, "rb") as file:
                buff = file.read()
                base = GameObjectBuilder()
                try:
                    if base.Initialize(buff):
                        self.Objects.append(base.ToObject())
                    else:
                        self.AddSystemLog(f"Invalid object file: {pth}")
                except Exception as e:
                    self.AddSystemLog(f"Unable to load object {pth}: {e}")
                
    def LoadMaps(self):
        try:
            data = sorted(os.listdir(self.m_path))
        except Exception as e:
            self.AddSystemLog(f"Unable to load maps from {self.m_path}: {e}")
            return
        for pth in data:
            if not pth.endswith(".map"):
                continue
            pth = os.path.join(self.m_path, pth)
            with open(pth, "rb") as file:
                buff = file.read()
                try:
                    base = GameBaseMap()
                    if base.Initialize(buff):
                        self.Maps.append(base.ToMap(self.Objects, self.Terrains))
                except Exception as e:
                    self.AddSystemLog(f"Unable to load map {pth}: {e}")

    def LoadCreatures(self):
        try:
            data = sorted(os.listdir(self.c_path))
        except Exception as e:
            self.AddSystemLog(f"Unable to load creatures from {self.c_path}: {e}")
            return
        for pth in data:
            if not pth.endswith(".ins"):
                continue
            pth = os.path.join(self.c_path, pth)
            with open(pth, "rb") as file:
                buff = file.read()
                try:
                    base = Interpreter(buff.decode())
                    base.memory.rng = self.Random
                    self.Creatures.append(base)
                except Exception as e:
                    self.AddSystemLog(f"Error loading creature {pth}: {e}")
                    

    def GetPerseption(self, c: Interpreter, roars=None):
        minAdis = GREATER #* no creo q vayan hacer un mapa tan grande
        allx = 0
        ally = 0

        minEdis = GREATER #* no creo q vayan hacer un mapa tan grande
        Ex = 0 #* Este es los dx del enemy
        Ey = 0       

        minOdis = GREATER
        Ox = 0
        Oy = 0

        currx = c.query("x").value
        curry = c.query("y").value
        mapa = self.GetSelectedMap()
        width = len(mapa.Grid[0]) if mapa is not None and mapa.Grid else 0
        height = len(mapa.Grid) if mapa is not None else 0
        terrain_here = self.GetTerrainAt(currx, curry)
        terrain_name = terrain_here.Name if terrain_here is not None else ""
        reserve_here = terrain_here.Count if terrain_here is not None else 0
        allys = 0
        enemis = 0
        total_A = 0
        total_E  = 0
        total_creatures = 0
        objects_near = 0

        for cre in self.RunningCreatures:
            if cre.Health().value <= 0 or cre.Age().value >= cre.Lifespan().value:
                continue
            total_creatures += 1
            if c.memory.id == cre.memory.id:
                continue
            x=cre.query("x").value
            y=cre.query("y").value
           
            dis = p2dist(x,y,currx, curry)
            if cre.Faction().value == c.Faction().value:
                total_A += 1
            else:
                total_E += 1

            if dis > c.Vision().value:
                continue

            if cre.Faction().value == c.Faction().value:
                allys += 1
                if dis == 0:
                    continue
                if dis < minAdis:
                    minAdis = dis
                    allx = parsedirection(currx, x)
                    ally = parsedirection(curry, y)
            else:
                enemis += 1 

                if dis < minEdis:
                    minEdis = dis
                    Ex = parsedirection(currx, x)
                    Ey = parsedirection(curry, y)

        if mapa is not None:
            vision = c.Vision().value
            for yy in range(max(0, curry - vision), min(height, curry + vision + 1)):
                for xx in range(max(0, currx - vision), min(width, currx + vision + 1)):
                    if not isinstance(mapa.Grid[yy][xx], GameObject):
                        continue
                    objects_near += 1
                    dis = p2dist(xx, yy, currx, curry)
                    if dis < minOdis:
                        minOdis = dis
                        Ox = parsedirection(currx, xx)
                        Oy = parsedirection(curry, yy)

        if minAdis == GREATER:
            minAdis = -1
        if minEdis == GREATER:
            minEdis = -1
        if minOdis == GREATER:
            minOdis = -1

        roars_near = 0
        last_roar = ""
        if roars is None:
            roars = self.Roars
        for ro,rx,ry in roars:
            vx = rx.value
            vy = ry.value
            ris = p2dist(vx,vy, currx,curry)
            if ris <= c.Vision().value:
                roars_near += 1
                last_roar = ro.copy().value
 
        c.memory.alloc_const("terrain_here", Token(terrain_name, STRING))
        c.memory.alloc_const("reserve_here", Token(reserve_here, NUMBER))
        c.memory.alloc_const("width", Token(width, NUMBER))
        c.memory.alloc_const("height", Token(height, NUMBER))
        c.memory.alloc_const("tick", Token(self.Tick, NUMBER))
        c.memory.alloc_const("total_creatures", Token(total_creatures, NUMBER))
        c.memory.alloc_const("last_roar", Token(last_roar, STRING))
        c.memory.alloc_const("roars_near", Token(roars_near, NUMBER))
        c.memory.alloc_const("enemy_dx", Token(Ex, NUMBER))
        c.memory.alloc_const("enemy_dy", Token(Ey, NUMBER))
        c.memory.alloc_const("ally_dx", Token(allx, NUMBER))
        c.memory.alloc_const("ally_dy", Token(ally, NUMBER))
        c.memory.alloc_const("enemy_dist", Token(minEdis, NUMBER))
        c.memory.alloc_const("ally_dist", Token(minAdis, NUMBER))
        c.memory.alloc_const("allies_near", Token(allys, NUMBER))
        c.memory.alloc_const("enemies_near", Token(enemis, NUMBER))
        c.memory.alloc_const("total_allies", Token(total_A, NUMBER))
        c.memory.alloc_const("total_enemies", Token(total_E, NUMBER))
        c.memory.alloc_const("objects_near", Token(objects_near, NUMBER))
        c.memory.alloc_const("object_dist", Token(minOdis, NUMBER))
        c.memory.alloc_const("object_dx", Token(Ox, NUMBER))
        c.memory.alloc_const("object_dy", Token(Oy, NUMBER))
        

    def GetName(self, x, y):
        if not self.IsInsideMap(x, y):
            return ""
        el = self.GetEntityAt(x, y)
        if el is not None:
            return el.query("species").value
        element = self.GetSelectedMap().Grid[y][x]
        if isinstance(element, GameObject):
            return element.Name
        if isinstance(element, GameTerrain):
            return element.Name
        return ""
        
    def GetEntityAt(self,x,y):
        for it in self.RunningCreatures:
            if it.Health().value <= 0 or it.Age().value >= it.Lifespan().value:
                continue
            t_x = it.memory.query("x").value
            t_y = it.memory.query("y").value
            if t_x == x and t_y == y:
                return it
        return None
            
    def GetObjectAt(self, x,y):
        if not self.IsInsideMap(x, y):
            return None
        element = self.GetSelectedMap().Grid[y][x]
        if isinstance(element, GameObject):
            return element
        return None
        
    def IsInsideMap(self, x, y):
        mapa = self.GetSelectedMap()
        if mapa is None:
            return False
        grid = mapa.Grid
        return 0 <= y < len(grid) and 0 <= x < len(grid[y])


    def Clean(self):
        NCreatures = []
        for creature in self.RunningCreatures:
            if creature.Health().value > 0 and creature.Age().value < creature.Lifespan().value:
                NCreatures.append(creature)
            else:
                self.AddLog(creature, "MURIO", False)
        self.RunningCreatures = NCreatures

    def Step(self):
        self.Tick += 1
        p = False
        roars = self.Roars
        self.Roars = []
        for idx in self.Random.sample(range(len(self.RunningCreatures)), len(self.RunningCreatures)):
            creature = self.RunningCreatures[idx]
            if creature.Health().value <= 0 or creature.Age().value >= creature.Lifespan().value:
                continue
            self.GetPerseption(creature, roars)
            try:
                p|=creature.Step()
            except Exception as e:
                self.AddLog(creature, f"ERROR: {e}", False)
                creature.memory.alloc_const("health", Token(0, NUMBER))

            creature.AdvanceTick()
        #*EOFOR

        selmap = self.GetSelectedMap()
        if selmap is not None:
            for x in range(selmap.Width):
                for y in range(selmap.Height):
                    if selmap.Grid[y][x]:
                        selmap.Grid[y][x].Regenerate()
        #*EOFIF
        
        self.Clean()
        
        return p

    def GetTerrainAt(self, x,y):
        if not self.IsInsideMap(x, y):
            return None
        element = self.GetSelectedMap().Grid[y][x]
        if isinstance(element, GameTerrain):
            return element
        return self.Terrains[0].copy()
    
    def __dict__(self):
        return {
            "paths": {
                "objects": self.o_path,
                "terrains": self.t_path,
                "maps": self.m_path
            },
            "objects": [ob.__dict__() for ob in self.Objects],
            "terrains": [te.__dict__() for te in self.Terrains],
            "maps": [ma.__dict__() for ma in self.Maps],
            "selectedMap": self.SelectedMap,
            "creatures": [i.__dict__() for i in self.Creatures],
            "runningCreatures": [i.__dict__() for i in self.RunningCreatures]
        }
