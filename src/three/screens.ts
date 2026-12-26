import { CanvasTexture, SRGBColorSpace } from "three";
import { seeded } from "./random";

const W = 768;
const H = 384;
const CYAN = "#5cc8ff";
const WARM = "#ffa565";

/** Abstract instrument graphics. They carry no readable claims. */
export function screenTexture(kind: number) {
  const random = seeded(kind * 97 + 13);
  const canvas = document.createElement("canvas");
  canvas.width = W;
  canvas.height = H;
  const c = canvas.getContext("2d")!;

  const back = c.createRadialGradient(W * 0.45, H * 0.5, 20, W * 0.5, H * 0.5, W * 0.62);
  back.addColorStop(0, "#0c3a5e");
  back.addColorStop(1, "#04121f");
  c.fillStyle = back;
  c.fillRect(0, 0, W, H);

  const line = (points: [number, number][], color = CYAN, alpha = 1, width = 2) => {
    c.strokeStyle = color;
    c.globalAlpha = alpha;
    c.lineWidth = width;
    c.beginPath();
    points.forEach(([x, y], i) => (i ? c.lineTo(x, y) : c.moveTo(x, y)));
    c.stroke();
  };
  const block = (x: number, y: number, w: number, h: number, color = CYAN, alpha = 1) => {
    c.fillStyle = color;
    c.globalAlpha = alpha;
    c.fillRect(x, y, w, h);
  };
  const frame = (x: number, y: number, w: number, h: number) => {
    block(x, y, w, h, "#0a2b47", 0.55);
    c.strokeStyle = CYAN;
    c.globalAlpha = 0.45;
    c.lineWidth = 1.5;
    c.strokeRect(x, y, w, h);
    block(x, y, 26, 4);
  };
  /** Rows that read as text from a distance, without saying anything. */
  const rows = (x: number, y: number, w: number, count: number, gap = 15) => {
    for (let i = 0; i < count; i++) {
      let at = x;
      const end = x + w * (0.45 + random() * 0.55);
      while (at < end - 6) {
        const length = Math.min(end - at, 6 + random() * 26);
        block(at, y + i * gap, length, 5, random() < 0.06 ? WARM : CYAN, 0.45 + random() * 0.45);
        at += length + 5;
      }
    }
  };
  const chart = (x: number, y: number, w: number, h: number, color = CYAN) => {
    for (let i = 1; i < 5; i++) line([[x, y + (h * i) / 5], [x + w, y + (h * i) / 5]], CYAN, 0.16, 1);
    const points: [number, number][] = [];
    let value = 0.5;
    for (let i = 0; i <= 44; i++) {
      value += (random() - 0.5) * 0.24 + (0.5 - value) * 0.14;
      points.push([x + (w * i) / 44, y + h * (1 - value)]);
    }
    line(points, color, 1, 2.5);
    c.lineTo(x + w, y + h);
    c.lineTo(x, y + h);
    c.fillStyle = color;
    c.globalAlpha = 0.14;
    c.fill();
  };

  if (kind === 1) {
    frame(18, 18, 456, 348);
    c.save();
    c.translate(246, 192);
    c.rotate(-0.28);
    for (let r = 44; r <= 150; r += 26) {
      c.strokeStyle = CYAN;
      c.globalAlpha = 0.9 - r / 220;
      c.lineWidth = r === 96 ? 3 : 1.5;
      c.beginPath();
      c.ellipse(0, 0, r * 1.36, r * 0.82, 0, 0, Math.PI * 2);
      c.stroke();
    }
    c.restore();
    const globe = c.createRadialGradient(258, 180, 4, 246, 192, 40);
    globe.addColorStop(0, "#c9efff");
    globe.addColorStop(1, "#1b75b4");
    c.globalAlpha = 1;
    c.fillStyle = globe;
    c.beginPath();
    c.arc(246, 192, 36, 0, Math.PI * 2);
    c.fill();
    block(352, 128, 12, 12, WARM);
    line([[358, 134], [404, 96], [452, 96]], WARM, 0.9);
    for (let i = 0; i < 40; i++) line([[246 + i * 5 - 100, 344], [246 + i * 5 - 100, i % 5 ? 350 : 338]], CYAN, 0.6, 1.5);
  } else if (kind === 0) {
    frame(18, 18, 456, 164);
    chart(28, 28, 436, 144);
    frame(18, 200, 220, 166);
    chart(28, 210, 200, 146, WARM);
    frame(254, 200, 220, 166);
    for (let i = 0; i < 14; i++) {
      const h = 20 + random() * 110;
      block(268 + i * 14, 354 - h, 8, h, CYAN, 0.55 + random() * 0.4);
    }
  } else if (kind === 2) {
    frame(18, 18, 456, 348);
    const ridge = (base: number, height: number, alpha: number) => {
      c.beginPath();
      c.moveTo(18, 366);
      let y = base;
      for (let x = 18; x <= 474; x += 12) {
        y += (random() - 0.5) * height + (base - y) * 0.16;
        c.lineTo(x, y);
      }
      c.lineTo(474, 366);
      c.fillStyle = CYAN;
      c.globalAlpha = alpha;
      c.fill();
    };
    ridge(170, 52, 0.16);
    ridge(236, 44, 0.24);
    ridge(300, 34, 0.34);
    line([[246, 110], [246, 270]], WARM, 0.9);
    line([[166, 190], [326, 190]], WARM, 0.9);
    c.strokeStyle = WARM;
    c.strokeRect(206, 150, 80, 80);
  } else {
    for (let i = 0; i < 4; i++) {
      frame(18 + i * 116, 18, 104, 164);
      const h = 30 + random() * 105;
      block(34 + i * 116, 170 - h, 72, h, i === 2 ? WARM : CYAN, 0.6);
    }
    frame(18, 200, 452, 166);
    rows(34, 218, 400, 9, 16);
  }
  frame(490, 18, 260, 210);
  rows(506, 38, 226, 12);
  frame(490, 244, 260, 122);
  chart(500, 254, 240, 102);

  // Fine scan lines
  c.globalAlpha = 0.16;
  c.fillStyle = "#000";
  for (let y = 0; y < H; y += 4) c.fillRect(0, y, W, 1.5);

  const texture = new CanvasTexture(canvas);
  texture.colorSpace = SRGBColorSpace;
  texture.flipY = false;
  texture.anisotropy = 8;
  return texture;
}
