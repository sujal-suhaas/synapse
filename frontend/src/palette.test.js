import { readFileSync } from "node:fs";
import { describe, expect, it } from "vitest";

const css = readFileSync(new URL("./base.css", import.meta.url), "utf8");
describe("palette", () => {
  const luminance = (name) => {
    const color = css.match(new RegExp(`--${name}:\\s*#([0-9a-f]{6});`, "i"))?.[1];
    if (!color) throw new Error(`Missing color ${name}`);
    const channel = (start) => {
      const s = Number.parseInt(color.slice(start, start + 2), 16) / 255;
      return s <= 0.04045 ? s / 12.92 : ((s + 0.055) / 1.055) ** 2.4;
    };
    return 0.2126 * channel(0) + 0.7152 * channel(2) + 0.0722 * channel(4);
  };
  it("keeps body text above 4.5:1 and meaningful edges above 3:1", () => {
    for (const background of ["canvas", "surface", "rail", "hover"]) {
      for (const name of ["text", "sub", "accent", "warn", "bad", "healthy", "purple", "edge"]) {
        const contrast = (luminance(name) + 0.05) / (luminance(background) + 0.05);
        expect(contrast, `${name} over ${background}`).toBeGreaterThanOrEqual(
          name === "edge" ? 3 : 4.5,
        );
      }
    }
  });
});
