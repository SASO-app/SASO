/**
 * Price estimator for fasaderen.no booking page.
 * Returns "Etter vurdering" for all services — final pricing
 * is given in written offer after site inspection.
 */
export const handler = async (event) => {
  if (event.httpMethod !== "POST") {
    return { statusCode: 405, body: JSON.stringify({ ok: false }) };
  }

  return {
    statusCode: 200,
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      linjer: [],
      total: null,
      merknader: [
        "Endelig fastpris gis i skriftlig tilbud etter oppmåling og vurdering av tilkomst, høyde og underlag.",
      ],
      direktepris: false,
      prisversjon: "netlify-v1",
    }),
  };
};
