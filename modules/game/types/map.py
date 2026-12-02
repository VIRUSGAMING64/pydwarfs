
from modules.game.types.initializer import *

class GameBaseMap:
    name = ""
    strings = []

    def Initialize(self, buff:bytes):
        buff = buff.decode().splitlines()
        if len(buff) == 0:
            raise ValueError("map has no lines")
        
        self.name = buff[0]
        self.strings = buff[1:]
        if len(self.strings) == 0:
            raise ValueError("map has no grid")
        
        baselen = len(self.strings[0])
        for line in self.strings:
            if len(line) != baselen:
                raise ValueError("map rows have different lengths")
        return True

    def ToMap(self, obj, terr):
        ops = {}
        for i in terr:
            if ops.get(i.Char) != None:
                continue
            ops[i.Char] = i

        for i in obj:
            if ops.get(i.Char) != None:
                continue
            ops[i.Char] = i

        ma = []
        i = 0
        for line in self.strings:
            j = 0
            mps = []
            for elem in line:
                tp = ops.get(elem)
                if tp == None:
                    raise ValueError(
                        f"invalid map character {elem!r} at line {i + 2}, column {j + 1}"
                    )
                mps.append(tp.copy())
                j += 1
            i += 1
            ma.append(mps)

        return GameMap(self.name, ma)


class GameMap:
    Grid:list = []
    Name = ""
    Height = 0
    Width = 0
    def __init__(self, name, grid):
        self.Grid = grid
        self.Name = name
        self.Height = len(grid)
        self.Width = len(grid[0]) if self.Height > 0 else 0

    def __dict__(self):
        grid = []
        for line in self.Grid:
            tmp = []
            for k in line:
                tmp.append(k.__dict__())
            grid.append(tmp)
        return {
            "Name": self.Name,
            "Grid": grid
        }
