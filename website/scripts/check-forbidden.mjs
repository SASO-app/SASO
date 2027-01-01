import { existsSync, readdirSync, readFileSync, statSync } from "node:fs";
import { join, relative } from "node:path";

const root = new URL("..", import.meta.url).pathname;
const skipDirs = new Set(["node_modules", ".git", ".pglite", "docs", "dist", "reserve"]);
const skipFiles = new Set(["check-forbidden.mjs", "check-built-pages.mjs"]);
const binary = /\.(png|jpg|jpeg|webp|gif|ico|woff2?|mp4|webm|svg)$/i;

const forbidden = [
  "416 11 876",
  "41611876",
  "rutefordel",
  "gratis kjøring",
  "gratis kjoring",
  "DURI",
  "skånsom",
  "skånsomt",
  "ikke en bygningsteknisk takst",
  "bygningsteknisk takst",
  "ikke en takst",
  "gullende",
  "skinnende",
  "Netlify",
  "Arbeidstilsynet",
  "sertifisert blikkenslager",
  "sertifisert",
  "biologisk nedbrytbar",
  "TEK17 / NS-EN 12951",
  "fonts.googleapis.com",
  "fonts.gstatic.com",
  "35–42 kr/m²",
  "35-42 kr/m²",
  "gratis og uforpliktende befaring",
  "for full trygghet",
  "høy kvalitet til gode",
  "konkurransedyktige priser",
  "moderne utstyr og kjente metoder",
  "ingen jobb er for liten",
  "alle typer overflater",
  "Miljøfyrtårn",
  "StartBANK",
  "ISO 9001",
  "ISO 14001",
  "årsgaranti på begroing",
  "Self-Clean",
  "NowoDry",
  "Wakaflex",
  "12 900",
  "12900",
  "Bergen Blikk",
  "pH 5–9",
  "pH 5-9",
  "pH 5 til 9",
  "konkurrentflagget",
  "39,20",
  "39,2",
  "65 kr/m² ved samtidig takvask",
  "65 kr/m²",
  "8 750",
  "7 600",
  "4 950",
  "5 710",
  "luftlinje",
  "spyles deretter rene",
  "betalt befaring",
  "sikrer full utbetaling",
  "hindrer avkortning",
  "godkjent av forsikringsselskapene",
];

function normalize(text) {
  return text
    .replace(/[\u2010-\u2015\u2212\uFE58\uFE63\uFF0D]/g, "-")
    .replace(/\u00a0/g, " ")
    .toLowerCase();
}

function walk(dir, files = []) {
  for (const name of readdirSync(dir)) {
    if (skipDirs.has(name) || skipFiles.has(name)) continue;
    const path = join(dir, name);
    const stat = statSync(path);
    if (stat.isDirectory()) walk(path, files);
    else files.push(path);
  }
  return files;
}

function scanFile(file, hits) {
  if (binary.test(file)) return;
  let text;
  try {
    text = readFileSync(file, "utf8");
  } catch {
    return;
  }
  const haystack = normalize(text);
  for (const needle of forbidden) {
    if (haystack.includes(normalize(needle))) {
      hits.push(`${relative(root, file)}: ${needle}`);
    }
  }
  const phNumbers = haystack.match(/(^|[^a-z0-9])ph\s*\d+(?:[.,]\d+)?(?:\s*-\s*\d+(?:[.,]\d+)?)?/g);
  if (phNumbers) {
    for (const match of phNumbers) hits.push(`${relative(root, file)}: ${match.trim()}`);
  }
}

const hits = [];
for (const file of walk(root)) scanFile(file, hits);

const dist = join(root, "dist");
if (!existsSync(dist)) {
  hits.push("dist/: mangler bygd HTML. Kjør npm run build før check:forbidden.");
} else {
  for (const file of walk(dist)) scanFile(file, hits);
  for (const file of walk(dist)) {
    if (!file.endsWith(".html")) continue;
    const text = readFileSync(file, "utf8");
    if (text.includes('"@type":"Review"') || text.includes('"@type": "Review"')) {
      hits.push(`${relative(root, file)}: "@type":"Review"`);
    }
  }
  for (const name of readdirSync(dist)) {
    if (!/\.(html|js)$/i.test(name)) continue;
    scanFile(join(dist, name), hits);
  }
  const assets = join(dist, "assets");
  if (existsSync(assets)) {
    for (const name of readdirSync(assets)) {
      if (!/\.js$/i.test(name)) continue;
      scanFile(join(assets, name), hits);
    }
  }
}

if (hits.length) {
  console.error("Forbudte strenger funnet:");
  for (const hit of hits) console.error(" -", hit);
  process.exit(1);
}

console.log("Tekstsjekk OK: ingen forbudte strenger i kilder eller bygd output.");
