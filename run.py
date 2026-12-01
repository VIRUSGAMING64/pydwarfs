from modules.game import *
from modules.interpreter import *
from gui.server.server import *
from threading import Thread
import json
import asyncio

if __name__ == "__main__":
    path = "./src"
    ser = Server("127.0.0.1", 1200, path)
    routes = Routes(path)
    ser.AddEndpoint("/", routes.hola)
    ser.AddEndpoint("/<path>", routes.getfile)
    ser.AddEndpoint("/game", routes.getgame)
    ser.AddEndpoint("/sprites/<filename>", routes.get_sprite)
    print("starting webpage...")
    Thread(target= ser.Run,daemon=True).start()
    print("starting websocks...")
    g = Game()
    g.LoadObjects()
    g.LoadTerrains()
    g.LoadMaps()
    g.LoadCreatures()
    open("game.json","w").write(json.dumps(g.__dict__(),indent="   "))
    GenericBuiltinFunctions.game = g
    wser = WebSockServer(g)
    print("websockets starteds")
    asyncio.run(wser.RunWebsocks())

