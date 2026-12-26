import { useMemo } from "react";
import { BufferGeometry, Color, Float32BufferAttribute } from "three";
import { seeded } from "./random";

function starField(count: number, seed: number) {
  const random = seeded(seed);
  const positions: number[] = [];
  const colors: number[] = [];
  const color = new Color();
  for (let i = 0; i < count; i++) {
    const y = random() * 2 - 1;
    const angle = random() * Math.PI * 2;
    const ring = Math.sqrt(1 - y * y);
    positions.push(Math.cos(angle) * ring * 400, y * 400, Math.sin(angle) * ring * 400);
    // Mostly faint, a few bright; slightly warm or cool.
    const brightness = 0.12 + Math.pow(random(), 5) * 0.88;
    color.setHSL(random() > 0.3 ? 0.58 : 0.08, 0.35, 0.82).multiplyScalar(brightness);
    colors.push(color.r, color.g, color.b);
  }
  const geometry = new BufferGeometry();
  geometry.setAttribute("position", new Float32BufferAttribute(positions, 3));
  geometry.setAttribute("color", new Float32BufferAttribute(colors, 3));
  return geometry;
}

export function Stars({ count }: { count: number }) {
  const [small, large] = useMemo(() => [starField(count, 7), starField(Math.round(count / 14), 21)], [count]);
  return (
    <>
      <points geometry={small}>
        <pointsMaterial size={1.5} sizeAttenuation={false} vertexColors depthWrite={false} toneMapped={false} />
      </points>
      <points geometry={large}>
        <pointsMaterial size={2.6} sizeAttenuation={false} vertexColors depthWrite={false} toneMapped={false} />
      </points>
    </>
  );
}
