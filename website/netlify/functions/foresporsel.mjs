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

  const meldingDeler = [
    data.byggnavn && data.byggnavn !== adresse ? `Byggnavn: ${data.byggnavn}` : "",
    data.kommentar || "",
  ].filter(Boolean);

  const payload = {
    skjema: "quote",
    navn: data.navn || "",
    telefon: data.mobil || "",
    epost: data.epost || "",
    adresse,
    tjeneste: data.tjeneste ? [data.tjeneste] : [],
    kundetype: kundetypeLabel(data.kundetype),
    melding: meldingDeler.join("\n"),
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
      return {
        statusCode: 200,
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ ok: true, id: "1" }),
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
