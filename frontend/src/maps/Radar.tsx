import type { Profile } from "./geometry";

declare const __MIRAGE_RADAR__: string;
export const radar = __MIRAGE_RADAR__;

export function radarBox(g: Profile) {
  return { x: -3230 - g.xmin, y: g.ymax - 1713, width: 5120, height: 5120 };
}

export function Radar({ grid }: { grid: Profile }) {
  return <image className="radar" href={radar} {...radarBox(grid)} opacity={0.87} />;
}

export function Credit() {
  return (
    <small className="radar-credit">
      Minimaps by{" "}
      <a href="https://setpos.gg" target="_blank" rel="noreferrer">
        setpos.gg
      </a>
    </small>
  );
}
