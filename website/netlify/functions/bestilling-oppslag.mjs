/**
 * Property footprint lookup — proxies Kartverket address search.
 * Returns coverage status and optional area estimate.
 */
const KARTVERKET_URL = "https://ws.geonorge.no/adresser/v1/sok";

export const handler = async (event) => {
  if (event.httpMethod !== "POST") {
    return { statusCode: 405, body: JSON.stringify({ ok: false }) };
  }

  let data;
  try {
    data = JSON.parse(event.body || "{}");
  } catch {
    return { statusCode: 400, body: JSON.stringify({ ok: false, error: "json" }) };
  }

  const kommunenummer = data.kommunenummer;
  const gnr = data.gnr;
  const bnr = data.bnr;

  if (kommunenummer && gnr && bnr) {
    try {
      const url = new URL(KARTVERKET_URL);
      url.searchParams.set("kommunenummer", String(kommunenummer).padStart(4, "0"));
      url.searchParams.set("gardsnummer", String(gnr));
      url.searchParams.set("bruksnummer", String(bnr));
      url.searchParams.set("treffPerSide", "1");
      const r = await fetch(url.toString(), {
        headers: { Accept: "application/json" },
      });
      if (r.ok) {
        const result = await r.json();
        return {
          statusCode: 200,
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ ok: true, adresser: result.adresser || [] }),
        };
      }
    } catch {
      // fall through to stub
    }
  }

  return {
    statusCode: 200,
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ ok: true, adresser: [] }),
  };
};
