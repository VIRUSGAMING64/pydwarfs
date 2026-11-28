export default class Drawler {
    pix;
    ctx;
    sizex;
    sizey;
    constructor(ctx, pixels, sizex, sizey) {
        this.pix = pixels;
        this.ctx = ctx;
        this.sizex = sizex;
        this.sizey = sizey;
    }
    FillMatrix() {
        let color = "#00ff00";
        for (let i = 0; i < this.sizex; i++) {
            for (let j = 0; j < this.sizey; j++) {
                this.Fill(i, j, color);
            }
        }
    }
    Fill(px, py, color = "black", border = "red") {
        if (this.ctx == null) {
            return;
        }
        px = px * this.pix;
        py = py * this.pix;
        this.ctx.beginPath();
        this.ctx.rect(px, py, this.pix, this.pix);
        this.ctx.strokeStyle = border;
        this.ctx.fillStyle = color;
        this.ctx.fillRect(px, py, this.pix, this.pix);
        this.ctx.strokeRect(px, py, this.pix, this.pix);
    }
    DrawSprite(x, y, sprite) {
        if (this.ctx == null) {
            return;
        }
        const px = x * this.pix;
        const py = y * this.pix;
        this.ctx.drawImage(sprite, px, py, this.pix, this.pix);
        this.ctx.strokeStyle = "red";
        this.ctx.strokeRect(px, py, this.pix, this.pix);
    }
    SetPos(x, y, color = "black", border = "red") {
        let px = Math.floor(x / this.pix);
        let py = Math.floor(y / this.pix);
        this.Fill(px, py, color, border);
    }
}
