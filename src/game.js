export default class Game {
    selected = -1;
    paused = false;
    grid = null;
    spriteCache = new Map();
    constructor(grid) {
        this.grid = grid;
    }
    GetSprite(name) {
        const key = name.toLowerCase();
        if (this.spriteCache.has(key)) {
            return this.spriteCache.get(key) ?? null;
        }
        const sprite = new Image();
        this.spriteCache.set(key, sprite);
        sprite.onerror = () => this.spriteCache.set(key, null);
        sprite.src = `/sprites/${encodeURIComponent(key)}.png`;
        return sprite;
    }
    DrawGame(mapa, creatures) {
        if (this.grid == null || mapa == null) {
            return;
        }
        for (var i = 0; i < mapa.length; i++) {
            for (var j = 0; j < mapa[0].length; j++) {
                this.grid.Fill(j, i, "green");
                const sprite = this.GetSprite(mapa[i][j].Name);
                if (sprite?.complete && sprite.naturalWidth > 0) {
                    this.grid.DrawSprite(j, i, sprite);
                }
                else {
                    this.grid.Fill(j, i, "white");
                }
            }
        }
        for (let i = 0; i < creatures.length; i++) {
            if (creatures[i] == null) {
                continue;
            }
            const cr = creatures[i];
            let x = cr.memory.x.value;
            let y = cr.memory.y.value;
            const sprite = this.GetSprite(cr.memory.creature.name);
            if (sprite?.complete && sprite.naturalWidth > 0) {
                this.grid.DrawSprite(x, y, sprite);
            }
            else {
                this.grid.Fill(x, y, "black");
            }
        }
    }
    AddEntity(com, name) {
        const canvas = document.querySelector("canvas");
        if (canvas == null) {
            return;
        }
        canvas.addEventListener("click", (event) => {
            const sz = this.grid?.pix;
            if (sz == undefined) {
                return;
            }
            const posx = Math.floor((event.offsetX) / sz);
            const posy = Math.floor((event.offsetY) / sz);
            com.AddEntity(name, posx, posy);
            console.log("aqui: ", posx, posy);
        }, { once: true });
    }
    Pause() {
        this.paused = true;
    }
    Continue() {
        this.paused = false;
    }
    Step(com) {
        com.Step();
    }
    GetLogs(com) {
        com.GetLogs();
    }
    Place(x, y, obj) {
        if (this.grid == null) {
            return;
        }
        this.grid.Fill(x, y);
    }
}
