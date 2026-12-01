import Communication from "./com.js";
import Drawler from "./grid.js";
import Game from "./game.js";
import { GetCreatures, RawData, GetMaps, GetRunningCreatures, GetLogs } from "./utils.js";
"./utils";
let canvas = document.createElement("canvas");
let elem = document.getElementById("draw");
if (elem != null) {
    elem.appendChild(canvas);
}
canvas.width = Math.max(window.innerWidth, window.innerHeight);
canvas.height = Math.max(window.innerWidth, window.innerHeight);
let ctx = canvas.getContext("2d");
let com = new Communication("ws://127.0.0.1:9090");
let BaseGame = null;
let conf = null;
function RenderizeScreen(forse = false) {
    let creatures, data, mapa;
    data = RawData(com, BaseGame != null && !BaseGame.paused);
    if (data == "") {
        return false;
    }
    let logs = GetLogs(data);
    if (logs != false) {
        elem = document.getElementById("logs");
        for (let u = 0; u < logs.length; u++) {
            let p = document.createElement("p");
            p.innerText = logs[u].data + String(logs[u].x) + " " + String(logs[u].y);
            elem?.appendChild(p);
        }
        while (elem != null && elem.childElementCount > 100) {
            elem.removeChild(elem.firstElementChild);
        }
    }
    if (BaseGame == null || !BaseGame.paused || forse) { //* Aqui se hace fetch desde el server
        const maps = GetMaps(data);
        const selectedMap = JSON.parse(data).selectedMap;
        mapa = (maps[selectedMap >= 0 ? selectedMap : 0] ?? maps[0]).Grid;
        creatures = GetCreatures(data);
        if (BaseGame == null) {
            const menu = document.getElementById("menu");
            for (let i = 0; i < creatures.length; i += 1) {
                let c = creatures[i];
                let button = document.createElement("button");
                const name = c.memory.creature.name;
                button.innerText = name;
                button.className = "w-30 h-8 m-1 gap-1 text-white bg-gray-900";
                button.onclick = () => {
                    //Aqui quiero agregar un coso  
                    const LocalName = name;
                    BaseGame?.AddEntity(com, name);
                    RenderizeScreen(true);
                };
                menu?.appendChild(button);
            }
        }
    }
    if (conf == null) {
        let sizex = mapa[0].length;
        let sizey = mapa.length;
        let len = Math.max(sizex, sizey);
        let pixsz = Math.max(window.innerWidth, window.innerHeight) / len;
        canvas.width = pixsz * sizex;
        canvas.height = pixsz * sizey;
        conf = new Drawler(ctx, pixsz, sizex, sizey);
    }
    if (BaseGame == null) {
        BaseGame = new Game(conf);
    }
    else {
        BaseGame.grid = conf;
    }
    if (BaseGame.paused && !forse) {
        return false;
    }
    creatures = GetRunningCreatures(data);
    BaseGame.DrawGame(mapa, creatures);
    return true;
}
setInterval(() => {
    if (BaseGame == null) {
        RenderizeScreen(true);
    }
    else if (!BaseGame?.paused) {
        RenderizeScreen();
    }
    else {
        RenderizeScreen(true);
    }
}, 500);
function Continue() {
    if (BaseGame == null) {
        return;
    }
    BaseGame.Continue();
}
function Pause() {
    if (BaseGame == null) {
        return;
    }
    BaseGame.Pause();
    com.Frame(false);
}
function Step() {
    if (BaseGame == null) {
        return;
    }
    com.Frame(true);
    RenderizeScreen(true);
}
document.getElementById("btn-continue")?.addEventListener("click", Continue);
document.getElementById("btn-pause")?.addEventListener("click", Pause);
document.getElementById("btn-step")?.addEventListener("click", Step);
const toggleBtn = document.getElementById('toggleBtn');
const sidebar = document.getElementById('sidebar');
const logsSidebar = document.getElementById('slogs');
toggleBtn?.addEventListener('click', () => {
    sidebar?.classList.toggle('collapsed');
    logsSidebar?.classList.toggle('collapsed');
    const isCollapsed = sidebar?.classList.contains('collapsed') ?? false;
    toggleBtn.setAttribute('aria-expanded', String(!isCollapsed));
});
