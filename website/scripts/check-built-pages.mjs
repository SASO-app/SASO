import { readFileSync } from "node:fs";
import { join } from "node:path";

const root = new URL("..", import.meta.url).pathname;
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

const areas = ["Bergen", "Askøy", "Sotra", "Øygarden", "Bjørnafjorden", "Alver"];
const forbidden = [
  "skånsom, trygg og effektiv",
  "skånsom",
  "skånsomt",
  "gratis og uforpliktende befaring",
  "konkurransedyktige priser",
  "alle typer overflater",
  "biologisk nedbrytbar",
  "sertifisert",
  "Arbeidstilsynet",
  "Miljøfyrtårn",
  "StartBANK",
  "ISO 9001",
  "ISO 14001",
  "årsgaranti",
  "[KUNDE]",
  "[INTERN]",
  "C01",
  "C02",
  "C04",
  "C06",
  "C07",
  "C10",
  "65 kr/m² ved samtidig takvask",
  "65 kr/m²",
  "8 750",
  "7 600",
  "4 950",
  "5 710",
  "900 kr/stein",
  "45 kr/lm",
  "+35 kr/m²",
  "1 750 kr/lm",
  "29 kr/m²",
  "Self-Clean",
  "NowoDry",
  "Wakaflex",
  "12 900",
  "Bergen Blikk",
];

function visibleText(html) {
  return html
    .replace(/<script[\s\S]*?<\/script>/gi, " ")
    .replace(/<style[\s\S]*?<\/style>/gi, " ")
    .replace(/<[^>]+>/g, " ")
    .replace(/&nbsp;/g, " ")
    .replace(/\s+/g, " ")
    .trim();
}

function metaDescription(html) {
  const match = html.match(/<meta name="description" content="([^"]*)"/);
  return match ? match[1] : "";
}

const hits = [];

for (const page of pages) {
  const html = readFileSync(join(root, "dist", page), "utf8");
  const visible = visibleText(html);
  const description = metaDescription(html);

  if (!html.includes("Ofte stilte spørsmål")) {
    hits.push(`${page}: mangler FAQ`);
  }
  if ((html.match(/<details /g) || []).length < 3) {
    hits.push(`${page}: for få FAQ-punkter`);
  }
  if (!/"@type": "FAQPage"/.test(html) && !/"@type":"FAQPage"/.test(html)) {
    hits.push(`${page}: mangler FAQPage i JSON-LD`);
  }

  for (const area of areas) {
    if (!visible.includes(area)) hits.push(`${page}: mangler ${area} i synlig tekst`);
    if (!description.includes(area)) hits.push(`${page}: mangler ${area} i meta description`);
    if (!html.includes(`"${area}"`) && !html.includes(area)) {
      hits.push(`${page}: mangler ${area} i JSON-LD`);
    }
  }

  for (const needle of forbidden) {
    const haystack = needle.startsWith("[") || /^C0\d$/.test(needle) ? html : visible;
    const checked = haystack;
    if (checked.toLowerCase().includes(needle.toLowerCase())) {
      hits.push(`${page}: forbudt streng «${needle}»`);
    }
  }

  const utenAnmeldelser = html.replace(/<blockquote[\s\S]*?<\/blockquote>/gi, " ");
  if (visibleText(utenAnmeldelser).includes("!")) {
    hits.push(`${page}: utropstegn i synlig tekst`);
  }
  if (visible.includes("..")) {
    hits.push(`${page}: dobbelt punktum i synlig tekst`);
  }
  if (visible.toLowerCase().includes("skånsom")) {
    hits.push(`${page}: skånsom i synlig tekst`);
  }
  if (html.includes("ikke en bygningsteknisk takst")) {
    hits.push(`${page}: ikke en bygningsteknisk takst`);
  }
  if (html.includes('"@type":"Review"') || html.includes('"@type": "Review"')) {
    hits.push(`${page}: Review i JSON-LD`);
  }

  if (html.includes("01_rodt-betongtak") && html.includes("03_stort-nyvasket-rodt-tak")) {
    hits.push(`${page}: 01 og 03 brukt som før/etter-par`);
  }
}

const takfornying = visibleText(readFileSync(join(root, "dist", "takfornying.html"), "utf8"));
if (!takfornying.includes("ikke omtekking")) {
  hits.push("takfornying.html: mangler avklaring om at takfornying ikke er omtekking");
}

for (const page of ["index.html", "borettslag-og-sameie.html"]) {
  const html = readFileSync(join(root, "dist", page), "utf8");
  const visible = visibleText(html);
  for (const needle of ["21 m", "Vern av omgivelsene", "10 mill. kr", "Før / etter", "karbonstenger", "org.nr. 936 139 264 MVA"]) {
    if (!visible.includes(needle)) hits.push(`${page}: bento mangler «${needle}»`);
  }
}

const servicePages = pages.filter((page) => page !== "index.html" && page !== "personvern.html" && page !== "om-oss.html" && page !== "kjemi-og-teknologi.html" && page !== "bestill.html");
for (const page of servicePages) {
  const html = readFileSync(join(root, "dist", page), "utf8");
  const visible = visibleText(html);
  const required = ["Spesifikasjon", "Metode", "Tilpasset underlag", "Værkrav / forutsetning", "Beskyttelse av omgivelser"];
  if (page === "naeringsbygg.html") required.push("Veiledende pris eks. mva");
  else required.push("Veiledende pris inkl. mva");
  if (page === "taksjekk.html") required.push("Bestill Tilstandskontroll Tak");
  else required.push("Be om kostnadsfri vurdering");
  for (const needle of required) {
    if (!visible.includes(needle)) hits.push(`${page}: spesifikasjon mangler «${needle}»`);
  }
}

const taksjekkHtml = readFileSync(join(root, "dist", "taksjekk.html"), "utf8");
const taksjekk = visibleText(taksjekkHtml);
const taksjekkRinse = "Behandlingen blir liggende på taksteinen for å virke mot alger, lav og mose, og skylles ikke av.";
if (!taksjekk.includes(taksjekkRinse)) {
  hits.push("taksjekk.html: mangler at behandlingen blir liggende og skylles ikke av");
}
const taksjekkLd = taksjekkHtml.match(/<script type="application\/ld\+json">([\s\S]*?)<\/script>/);
if (!taksjekkLd || !taksjekkLd[1].includes(taksjekkRinse)) {
  hits.push("taksjekk.html: JSON-LD mangler at behandlingen blir liggende og skylles ikke av");
}
if (taksjekkHtml.includes("skylles ikke av taksteinen")) {
  hits.push("taksjekk.html: gjentar taksteinen i «skylles ikke av taksteinen»");
}
if (!taksjekk.toLowerCase().includes("takvask") || !taksjekk.toLowerCase().includes("mosefjerning")) {
  hits.push("taksjekk.html: mangler takvask eller mosefjerning");
}

if (hits.length) {
  console.error("Tekstsjekk feilet:");
  for (const hit of hits) console.error(" -", hit);
  process.exit(1);
}

console.log("Tekstsjekk OK: 17 sider, FAQ, seks områder, ingen forbudsord, ingen utropstegn i synlig tekst.");
