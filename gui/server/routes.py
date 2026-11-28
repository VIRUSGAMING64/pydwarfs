import flask
import os

def get_mime_type(filename):
    mime_types = {
        '.css': 'text/css',
        '.svg': 'image/svg+xml',
        '.js': 'application/javascript',
        '.ts': 'application/javascript'
    }
    for ext, mime in mime_types.items():
        if filename.endswith(ext):
            return mime
    return None

class Routes:
    def __init__(self, path):
        self.base_path = path
        self.sprites_path = os.path.abspath(os.path.join(path, "..", "sprites"))

    def hola(self):
        return self.getfile("index.html")

    def getgame(self):
        return self.getfile("game/maingame.html")

    def get_sprite(self, filename):
        return flask.send_from_directory(self.sprites_path, filename)

    def getfile(self,path):  
        path = os.path.join(self.base_path, path)    
        try:
            with open(path) as file:
                return flask.Response(file.read(), mimetype=get_mime_type(path))
        except:
            return flask.Response("", status=404)