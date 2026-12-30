import { createHash } from "node:crypto";
import { existsSync, lstatSync, readFileSync } from "node:fs";
import { fileURLToPath } from "node:url";

// Only embed the reviewed, attributed community drawing in local builds.
const image = fileURLToPath(new URL("../maps/setpos/mirage-1024.png", import.meta.url));
let radar = "";
if (existsSync(image)) {
  const stat = lstatSync(image);
  if (stat.isFile() && stat.size === 69359) {
    const bytes = readFileSync(image);
    if (createHash("sha256").update(bytes).digest("hex") ===
      "8e35996dcf5aa7b099da0c1f1b2a43729e1afeaa53ff27c7479e2468b95829f3") {
      radar = "data:image/png;base64," + bytes.toString("base64");
    }
  }
}
export default { define: { __MIRAGE_RADAR__: JSON.stringify(radar) } };
