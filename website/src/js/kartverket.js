import { CORE_AREAS } from "./config.js";

const SEARCH_URL = "https://ws.geonorge.no/adresser/v1/sok";
const POINT_URL = "https://ws.geonorge.no/adresser/v1/punktsok";
const OVERPASS_URLS = [
  "https://overpass.openstreetmap.fr/api/interpreter",
  "https://overpass-api.de/api/interpreter",
  "https://overpass.kumi.systems/api/interpreter",
];

export function titleCasePlace(value) {
  if (!value) return "";
  return String(value)
    .toLowerCase()
    .replace(/(^|[\s-])\S/g, (char) => char.toUpperCase());
}

export function normalizeAddress(raw) {
  if (!raw) return null;
  const point = raw.representasjonspunkt || {};
  return {
    adressenavn: raw.adressenavn || "",
    adressetekst: raw.adressetekst || "",
    postnummer: raw.postnummer || "",
    poststed: titleCasePlace(raw.poststed || ""),
    kommunenavn: titleCasePlace(raw.kommunenavn || ""),
    kommunenummer: String(raw.kommunenummer || ""),
    gardsnummer: raw.gardsnummer ?? "",
    bruksnummer: raw.bruksnummer ?? "",
    lat: point.lat ?? null,
    lon: point.lon ?? null,
    label: [
      raw.adressetekst,
      [raw.postnummer, titleCasePlace(raw.poststed || "")].filter(Boolean).join(" "),
    ]
      .filter(Boolean)
      .join(", "),
  };
}

export function isCoreArea(kommunenummer) {
  return Boolean(CORE_AREAS[String(kommunenummer || "")]);
}

export function coverageMessage(address) {
  const place = address.poststed || address.kommunenavn || "området";
  if (isCoreArea(address.kommunenummer)) {
    return {
      ok: true,
      text: `Vi dekker ${place}. Du får svar fra oss innen 1 virkedag, med neste steg: pris, spørsmål om underlag eller forslag til tidspunkt.`,
    };
  }
  return {
    ok: false,
    text: `Adressen ligger utenfor kjerneområdet vårt. Vi vurderer oppdrag etter avtale – send gjerne en forespørsel.`,
  };
}

function normalizeQuery(query) {
  return query.replace(/,/g, " ").replace(/\s+/g, " ").trim();
}

async function fetchSearch(query, fuzzy) {
  const url =
    `${SEARCH_URL}?sok=${encodeURIComponent(query)}` +
    `&fuzzy=${fuzzy ? "true" : "false"}&treffPerSide=12`;
  const response = await fetch(url);
  if (!response.ok) throw new Error("Adressesøket svarte ikke.");
  const data = await response.json();
  return (data.adresser || []).map(normalizeAddress).filter(Boolean);
}

export async function searchAddresses(query) {
  const q = normalizeQuery(query);
  if (q.length < 3) return [];

  // Exact search first. Fuzzy search across several municipalities can hide
  // the real street, for example "Valavegen 50" becoming "Nordre Vallavegen 50".
  const exact = await fetchSearch(q, false);
  const merged = [...exact];
  if (merged.length < 6) {
    const fuzzy = await fetchSearch(q, true);
    const seen = new Set(merged.map((item) => item.label));
    for (const item of fuzzy) {
      if (!seen.has(item.label)) {
        merged.push(item);
        seen.add(item.label);
      }
    }
  }
  return rankAddresses(merged, q).slice(0, 6);
}

function rankAddresses(addresses, query) {
  const needle = query.trim().toLowerCase();
  return [...addresses].sort((a, b) => scoreAddress(a, needle) - scoreAddress(b, needle));
}

function scoreAddress(address, needle) {
  const street = (address.adressetekst || "").toLowerCase();
  const name = (address.adressenavn || "").toLowerCase();
  const place = `${address.poststed || ""} ${address.kommunenavn || ""} ${address.postnummer || ""}`.toLowerCase();
  const tokens = needle.split(/\s+/).filter(Boolean);
  let score = 20;
  if (street === needle || needle.startsWith(`${street} `)) score -= 10;
  if (street.startsWith(needle)) score -= 4;
  if (tokens.length && tokens.every((token) => street.includes(token) || place.includes(token))) score -= 4;
  if (place.split(/\s+/).some((part) => part.length > 2 && needle.includes(part))) score -= 3;
  if (name && needle.startsWith(name)) score -= 2;
  if (isCoreArea(address.kommunenummer)) score -= 1;
  return score;
}

export async function reverseGeocode(lat, lon) {
  const url = `${POINT_URL}?lat=${encodeURIComponent(lat)}&lon=${encodeURIComponent(lon)}&radius=100`;
  const response = await fetch(url);
  if (!response.ok) throw new Error("Fant ingen adresse nær posisjonen.");
  const data = await response.json();
  const first = (data.adresser || [])[0];
  return first ? normalizeAddress(first) : null;
}

function ringAreaM2(geometry) {
  if (!geometry || geometry.length < 3) return 0;
  const lat0 = (geometry[0].lat * Math.PI) / 180;
  const radius = 6378137;
  const points = geometry.map((node) => {
    const x = ((node.lon * Math.PI) / 180) * Math.cos(lat0) * radius;
    const y = ((node.lat * Math.PI) / 180) * radius;
    return [x, y];
  });
  let sum = 0;
  for (let i = 0; i < points.length - 1; i += 1) {
    sum += points[i][0] * points[i + 1][1] - points[i + 1][0] * points[i][1];
  }
  return Math.abs(sum / 2);
}

function centroid(geometry) {
  const lat = geometry.reduce((sum, node) => sum + node.lat, 0) / geometry.length;
  const lon = geometry.reduce((sum, node) => sum + node.lon, 0) / geometry.length;
  return { lat, lon };
}

function distanceM(a, b) {
  const lat0 = (a.lat * Math.PI) / 180;
  const radius = 6378137;
  const x = (((b.lon - a.lon) * Math.PI) / 180) * Math.cos(lat0) * radius;
  const y = (((b.lat - a.lat) * Math.PI) / 180) * radius;
  return Math.hypot(x, y);
}

async function fetchOverpass(lat, lon) {
  const query = `[out:json][timeout:8];way(around:25,${lat},${lon})[building];out geom;`;
  for (const endpoint of OVERPASS_URLS) {
    try {
      const response = await fetch(endpoint, {
        method: "POST",
        headers: { "Content-Type": "application/x-www-form-urlencoded;charset=UTF-8" },
        body: `data=${encodeURIComponent(query)}`,
      });
      if (!response.ok) continue;
      return await response.json();
    } catch {
      // Try the next public Overpass mirror.
    }
  }
  return null;
}

export async function estimateFootprint(lat, lon) {
  if (lat == null || lon == null) return "";
  const data = await fetchOverpass(lat, lon);
  const ways = (data?.elements || []).filter((el) => el.type === "way" && el.geometry?.length);
  if (!ways.length) return "";
  const origin = { lat: Number(lat), lon: Number(lon) };
  ways.sort((a, b) => distanceM(origin, centroid(a.geometry)) - distanceM(origin, centroid(b.geometry)));
  const area = Math.round(ringAreaM2(ways[0].geometry));
  if (!area) return "";
  return `${area} m² (ESTIMAT grunnflate fra kartdata – ikke fakturagrunnlag)`;
}

export function fillHiddenAddressFields(form, address, footprint = "") {
  if (!form || !address) return;
  const set = (name, value) => {
    const field = form.elements.namedItem(name);
    if (field) field.value = value ?? "";
  };
  set("adresse", address.label || address.adressetekst);
  set("postnummer", address.postnummer);
  set("poststed", address.poststed);
  set("kommune", address.kommunenavn);
  set("kommunenummer", address.kommunenummer);
  set("gnr", address.gardsnummer);
  set("bnr", address.bruksnummer);
  set("lat", address.lat);
  set("lon", address.lon);
  set("grunnflate_estimat", footprint);
}
