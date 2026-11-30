from modules.game.typesutil import *
from modules.game.static import *
from modules.game.types.initializer import *


class GameTerrain(GameJson):

    Regen = 0
    def __init__(self, char, name, cnt, reg):
        self.Char = char
        self.Name = name
        self.Count = int(cnt)
        self.Regen = int(reg)
        self.Max = int(cnt)

    def __dict__(self):
        di:dict = super().__dict__()
        di["Regen"] = self.Regen
        return di

    def copy(self):
        return GameTerrain(self.Char, self.Name, self.Count, self.Regen)

    def Regenerate(self):
        if self.Count < self.Max:
            self.Count += self.Regen
        if self.Count > self.Max:
            self.Count = self.Max

class GameTerrainBuilder:
    terrain = None
    char = None
    resource_max = None
    regen = None

    def Initialize(self,data):
        return Initialize(self, data)
    
    def ToTerrain(self) -> GameTerrain:
        return GameTerrain(self.char, self.terrain, self.resource_max, self.regen)
