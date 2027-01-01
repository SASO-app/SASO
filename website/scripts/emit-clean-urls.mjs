import { copyFile, mkdir } from "node:fs/promises";
import { join } from "node:path";

const dist = new URL("../dist", import.meta.url).pathname;
const pages = [
  "taksjekk",
  "takrennerens",
  "fasadevask",
  "takfornying",
  "pipe-og-taksikring",
  "borettslag-og-sameie",
  "naeringsbygg",
  "vinduspuss",
  "impregnering",
  "vedlikeholdsavtaler",
  "gardsplass-mur-og-stein",
  "fasademaling",
  "om-oss",
  "kjemi-og-teknologi",
  "personvern",
  "bestill",
];

for (const page of pages) {
  const dir = join(dist, page);
  await mkdir(dir, { recursive: true });
  await copyFile(join(dist, `${page}.html`), join(dir, "index.html"));
}

console.log(`Clean URL-mapper: ${pages.length} sider`);
