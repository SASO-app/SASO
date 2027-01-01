import { existsSync, readdirSync, readFileSync } from "node:fs";
import { join } from "node:path";

const root = new URL("..", import.meta.url).pathname;
const dist = join(root, "dist");

const pages = [
  "index.html",
  "taksjekk.html",
  "takrennerens.html",
  "fasadevask.html",
  "takfornying.html",
  "pipe-og-taksikring.html",
  "borettslag-og-sameie.html",
  "naeringsbygg.html",
  "vinduspuss.html",
  "impregnering.html",
  "vedlikeholdsavtaler.html",
  "gardsplass-mur-og-stein.html",
  "fasademaling.html",
  "om-oss.html",
  "kjemi-og-teknologi.html",
  "personvern.html",
  "bestill.html",
];

const exemptNames = new Set([
  "og.jpg",
  "hero-poster.jpg",
  "favicon.svg",
  "fasaderen-hake.svg",
  "fasaderen-ikon.svg",
  "fasaderen-ikon-lys.svg",
  "fasaderen-logo-footer.png",
  "fasaderen-logo-header.png",
  "fasaderen-logo-v2-krem.png",
  "fasaderen-logo-v2.png",
  "fasaderen-merke.png",
  "hero-plassholder.svg",
]);

function normalizePhoto(raw) {
  const clean = raw.split("?")[0].split("#")[0];
  const file = clean.split("/").pop() || clean;
  return file
    .replace(/-[a-f0-9]{8,}(?=\.[a-z0-9]+$)/i, "")
    .replace(/-\d{2,4}w(?=\.[a-z0-9]+$)/i, "")
    .replace(/-\d{2,4}x\d{2,4}(?=\.[a-z0-9]+$)/i, "");
}

function isExempt(src, name) {
  if (exemptNames.has(name)) return true;
  if (src.includes("/images/logos/")) return true;
  if (src.endsWith(".svg")) return true;
  if (src.includes("/images/") && /\.(png|svg|webp)$/i.test(src)) return true;
  return false;
}

if (!existsSync(dist)) {
  console.error("dist/ mangler. Kjør npm run build før fotosjekk.");
  process.exit(1);
}

const usage = new Map();

for (const page of pages) {
  const html = readFileSync(join(dist, page), "utf8");
  const refs = [
    ...html.matchAll(/\b(?:src|poster)=["']([^"']+\.(?:jpe?g|png|webp|gif))["']/gi),
  ];
  for (const match of refs) {
    const src = match[1];
    const name = normalizePhoto(src);
    if (isExempt(src, name)) continue;
    if (!/\.(jpe?g|png|webp|gif)$/i.test(name)) continue;
    const list = usage.get(name) || [];
    list.push(`${page}: ${src}`);
    usage.set(name, list);
  }
}

const hits = [];
for (const [name, list] of [...usage.entries()].sort()) {
  if (list.length > 1) {
    hits.push(`${name} brukt ${list.length} ganger:\n    ${list.join("\n    ")}`);
  }
}

if (hits.length) {
  console.error("Samme fotofil er brukt mer enn én gang:");
  for (const hit of hits) console.error(" -", hit);
  process.exit(1);
}

console.log(`Fotosjekk OK: ${usage.size} fotofiler, hver brukt én gang.`);
