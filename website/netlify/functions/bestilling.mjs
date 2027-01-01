const CRM_URL =
  "https://script.google.com/macros/s/AKfycbzRKZc8b2A_aMYwIO0xKRkkHODm4ZNXG-9D6-0nvUYPn_CtC1gzkhJ8gFA_azfHhrKi/exec";

function kundetypeLabel(kt) {
  if (!kt || kt === "privat") return "Privat";
  return "Bedrift / borettslag / sameie";
}

export const handler = async (event) => {
  if (event.httpMethod !== "POST") {
    return { statusCode: 405, body: JSON.stringify({ ok: false, error: "method" }) };
  }

  let data;
  try {
    data = JSON.parse(event.body || "{}");
  } catch {
    return { statusCode: 400, body: JSON.stringify({ ok: false, error: "json" }) };
  }

  if (data.nettsted) {
    return { statusCode: 400, body: JSON.stringify({ ok: false, error: "avvist" }) };
  }

  const adresseDeler = [data.adresse, data.postnummer, data.poststed].filter(Boolean);
  const adresse = adresseDeler.join(", ") || data.byggnavn || "";

  const tjenester = Array.isArray(data.tjenester)
    ? data.tjenester
    : data.tjeneste
    ? [data.tjeneste]
    : [];

  const meldingLinjer = [
    data.byggnavn ? `Byggnavn: ${data.byggnavn}` : "",
    data.kommune ? `Kommune: ${data.kommune}` : "",
    data.grunnflate_estimat ? `Estimert grunnflate: ${data.grunnflate_estimat} m²` : "",
    data.tidspunkt ? `Ønsket tidspunkt: ${data.tidspunkt}` : "",
    data.tilvalg && Array.isArray(data.tilvalg) && data.tilvalg.length
      ? `Tilvalg: ${data.tilvalg.join(", ")}`
      : "",
    data.kommentar || "",
  ].filter(Boolean);

  const payload = {
    skjema: "befaring",
    navn: data.navn || "",
    telefon: data.mobil || "",
    epost: data.epost || "",
    adresse,
    tjeneste: tjenester,
    kundetype: kundetypeLabel(data.kundetype),
    melding: meldingLinjer.join("\n"),
    side: data.side || "",
    nettside: "",
  };

  try {
    const r = await fetch(CRM_URL, {
      method: "POST",
      headers: { "Content-Type": "text/plain;charset=utf-8" },
      body: JSON.stringify(payload),
    });
    const result = await r.json();
    if (result.ok) {
      const referanse = `F${Date.now().toString(36).toUpperCase().slice(-5)}`;
      return {
        statusCode: 200,
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ ok: true, referanse }),
      };
    }
    return {
      statusCode: 400,
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ ok: false, error: result.feil || "lagring" }),
    };
  } catch {
    return {
      statusCode: 500,
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ ok: false, error: "lagring" }),
    };
  }
};
