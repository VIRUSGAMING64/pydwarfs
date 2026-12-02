from modules.game import *
from modules.interpreter import *
from gui.server.server import *
from threading import Thread
import json
import asyncio
import argparse

def load_game(seed=None):
    game = Game(seed=seed)
    game.LoadObjects()
    game.LoadTerrains()
    game.LoadMaps()
    game.LoadCreatures()
    GenericBuiltinFunctions.game = game
    return game


def main():
    parser = argparse.ArgumentParser(description="Run the pydwarfs simulation")
    parser.add_argument("--ticks", type=int, help="advance a fixed number of ticks and print the final state")
    parser.add_argument("--seed", type=int, help="seed used for simulation randomness")
    args = parser.parse_args()
    if args.ticks is not None and args.ticks < 0:
        parser.error("--ticks must be zero or greater")
    game = load_game(args.seed)
    if args.ticks is not None:
        for _ in range(args.ticks):
            game.Step()
        print(json.dumps(game.__dict__(), indent=2))
        return

    path = "./src"
    ser = Server("127.0.0.1", 1200, path)
    routes = Routes(path)
    ser.AddEndpoint("/", routes.hola)
    ser.AddEndpoint("/<path>", routes.getfile)
    ser.AddEndpoint("/game", routes.getgame)
    ser.AddEndpoint("/sprites/<filename>", routes.get_sprite)
    print("starting webpage...")
    Thread(target=ser.Run, daemon=True).start()
    print("starting websocks...")
    open("game.json", "w", encoding="utf-8").write(json.dumps(game.__dict__(), indent=2))
    wser = WebSockServer(game)
    print("websockets started")
    asyncio.run(wser.RunWebsocks())


if __name__ == "__main__":
    main()

