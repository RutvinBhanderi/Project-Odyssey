import { CanvasTexture, SRGBColorSpace } from "three";
import { isPlaceholder, type Job } from "@/data/content";

const W = 1024;
const H = 512;

/** The display in a bay: the job's own title, company and dates. */
export function jobScreen(job: Job | undefined) {
  const canvas = document.createElement("canvas");
  canvas.width = W;
  canvas.height = H;
  const c = canvas.getContext("2d")!;
  const family = getComputedStyle(document.body).getPropertyValue("--font-grotesk") || "sans-serif";

  const back = c.createLinearGradient(0, 0, W, H);
  back.addColorStop(0, "#1d1a1a");
  back.addColorStop(1, "#0c0f15");
  c.fillStyle = back;
  c.fillRect(0, 0, W, H);

  if (job) {
    const write = (text: string, y: number, size: number, color: string) => {
      c.fillStyle = isPlaceholder(text) ? "#ff9b55" : color;
      // Long names shrink to fit the screen.
      do c.font = `500 ${size}px ${family}`;
      while (c.measureText(text).width > W - 140 && (size -= 2) > 20);
      c.fillText(text, 70, y);
    };
    write(job.dates, 120, 38, "#ffc79d");
    write(job.company, 250, 82, "#f4ede6");
    write(job.title, 325, 46, "#cfc8c1");
    c.fillStyle = "#ff9b55";
    c.fillRect(70, 410, W - 140, 3);
    c.beginPath();
    c.arc(80, 411, 11, 0, Math.PI * 2);
    c.fill();
  }

  const texture = new CanvasTexture(canvas);
  texture.colorSpace = SRGBColorSpace;
  texture.flipY = false;
  texture.anisotropy = 8;
  return texture;
}
