import { readFileSync } from "node:fs";
import { beregnBestilling } from "../server/bestilling.mjs";
import { pakkeVerdiSetning } from "../src/js/config.js";

const fails = [];

function check(name, ok, detail = "") {
  const line = `${ok ? "OK" : "FAIL"} ${name}${detail ? ` — ${detail}` : ""}`;
  console.log(line);
  if (!ok) fails.push(line);
}

function linje(result, id) {
  return (result.linjer || []).find((item) => item.id === id);
}

function belop(result, id) {
  const item = linje(result, id);
  return item && typeof item.belop === "number" ? item.belop : null;
}

const pakke = beregnBestilling({
  kundetype: "privat",
  tjenester: {
    kjemisk_takbehandling: { valgt: true, mengde: 150 },
    impregnering_alene: { valgt: true, mengde: 150 },
  },
});
check(
  "pakke 150+150 gir 28 500 uten rabatt",
  belop(pakke, "takvask_med_impregnering") === 28500 &&
    !linje(pakke, "samkjoring") &&
    !linje(pakke, "kjemisk_takbehandling") &&
    pakke.total === 28500,
  JSON.stringify({ total: pakke.total, linjer: pakke.linjer.map((item) => [item.id, item.belop]) }),
);

const sprosser = beregnBestilling({
  kundetype: "privat",
  tjenester: {
    vinduspuss: { valgt: true, antall: 40, mengde: 40, hoyde: "8-15", sprosser: true },
  },
});
check(
  "40 vindu 8–15 m med sprosser gir 5 400",
  belop(sprosser, "vinduspuss") === 5400 && sprosser.total === 5400,
  JSON.stringify({ belop: belop(sprosser, "vinduspuss"), total: sprosser.total, merknad: linje(sprosser, "vinduspuss")?.merknad }),
);

const sprosserOgTilkomst = beregnBestilling({
  kundetype: "privat",
  tjenester: {
    vinduspuss: { valgt: true, antall: 40, mengde: 40, hoyde: "8-15", sprosser: true, vanskelig: true },
  },
});
check(
  "sprosser stables ikke med vanskelig tilkomst",
  belop(sprosserOgTilkomst, "vinduspuss") === 5400,
  String(belop(sprosserOgTilkomst, "vinduspuss")),
);

const droneEtterRabatt = beregnBestilling({
  kundetype: "privat",
  tjenester: {
    kjemisk_takbehandling: { valgt: true, mengde: 121 },
    takrennerens: { valgt: true, mengde: 50 },
    tilstandskontroll_tak: { valgt: true, variant: "standard" },
  },
});
const takEtterRabatt = 15125 + (belop(droneEtterRabatt, "samkjoring") || 0) * (15125 / (15125 + 2500));
check(
  "dronefråtrekk uteblir når takjobb etter 5 % er under 15 000",
  belop(droneEtterRabatt, "kjemisk_takbehandling") === 15125 &&
    Boolean(linje(droneEtterRabatt, "samkjoring")) &&
    !linje(droneEtterRabatt, "tilstandskontroll_fratrekk") &&
    takEtterRabatt < 15000,
  JSON.stringify({
    takEtterRabatt,
    rabatt: belop(droneEtterRabatt, "samkjoring"),
    fratrekk: belop(droneEtterRabatt, "tilstandskontroll_fratrekk"),
    total: droneEtterRabatt.total,
  }),
);

const droneOver = beregnBestilling({
  kundetype: "privat",
  tjenester: {
    kjemisk_takbehandling: { valgt: true, mengde: 121 },
    tilstandskontroll_tak: { valgt: true, variant: "standard" },
  },
});
check(
  "dronefråtrekk ved takjobb 15 125 uten rabatt, med teksten innen 60 dager",
  belop(droneOver, "tilstandskontroll_fratrekk") === -1490 &&
    String(linje(droneOver, "tilstandskontroll_fratrekk")?.merknad || "").includes("innen 60 dager") &&
    String(linje(droneOver, "tilstandskontroll_tak")?.merknad || "").includes("etter rabatt") &&
    String(linje(droneOver, "tilstandskontroll_tak")?.merknad || "").includes("innen 60 dager"),
  JSON.stringify({
    fratrekk: linje(droneOver, "tilstandskontroll_fratrekk"),
    kontroll: linje(droneOver, "tilstandskontroll_tak")?.merknad,
  }),
);

const rapportTak = beregnBestilling({
  kundetype: "privat",
  tjenester: {
    kjemisk_takbehandling: { valgt: true, mengde: 200 },
    tilstandsrapport: { valgt: true },
  },
});
check(
  "tilstandsrapport trekkes fra ved takjobb over 15 000, innen 60 dager",
  belop(rapportTak, "tilstandsrapport") === 2500 &&
    belop(rapportTak, "tilstandsrapport_fratrekk") === -2500 &&
    String(linje(rapportTak, "tilstandsrapport_fratrekk")?.merknad || "").includes("innen 60 dager") &&
    rapportTak.total === 25000,
  JSON.stringify({ total: rapportTak.total, fratrekk: linje(rapportTak, "tilstandsrapport_fratrekk") }),
);

const rapportRenner = beregnBestilling({
  kundetype: "privat",
  tjenester: {
    takrennerens: { valgt: true, mengde: 50 },
    tilstandsrapport: { valgt: true },
  },
});
check(
  "tilstandsrapport trekkes ikke fra ved takrennerens alene",
  !linje(rapportRenner, "tilstandsrapport_fratrekk") && rapportRenner.total === 5000,
  JSON.stringify({ total: rapportRenner.total, linjer: rapportRenner.linjer.map((item) => [item.id, item.belop]) }),
);

const rapportEtterRabatt = beregnBestilling({
  kundetype: "privat",
  tjenester: {
    kjemisk_takbehandling: { valgt: true, mengde: 121 },
    takrennerens: { valgt: true, mengde: 50 },
    tilstandsrapport: { valgt: true },
  },
});
check(
  "tilstandsrapportfråtrekk uteblir når takjobb etter rabatt er under 15 000",
  Boolean(linje(rapportEtterRabatt, "samkjoring")) && !linje(rapportEtterRabatt, "tilstandsrapport_fratrekk"),
  JSON.stringify({
    rabatt: belop(rapportEtterRabatt, "samkjoring"),
    fratrekk: belop(rapportEtterRabatt, "tilstandsrapport_fratrekk"),
    total: rapportEtterRabatt.total,
  }),
);

const rapportSameie = beregnBestilling({
  kundetype: "sameie",
  tjenester: {
    kjemisk_takbehandling: { valgt: true, mengde: 200 },
    tilstandsrapport: { valgt: true },
  },
});
check(
  "sameie får 4 900 kr rapport og fråtrekk over grensa",
  belop(rapportSameie, "tilstandsrapport") === 4900 && belop(rapportSameie, "tilstandsrapport_fratrekk") === -4900,
  JSON.stringify({ rapport: belop(rapportSameie, "tilstandsrapport"), fratrekk: belop(rapportSameie, "tilstandsrapport_fratrekk") }),
);

const vinduOgRunde2 = beregnBestilling({
  kundetype: "privat",
  tillegg: { lift: true, lift_dogn: 1 },
  tjenester: {
    vinduspuss: { valgt: true, antall: 40, mengde: 40, hoyde: "0-8" },
    punktbehandling_runde2: { valgt: true, mengde: 60 },
  },
});
check(
  "vinduspuss + runde 2 gir lift 3 000",
  belop(vinduOgRunde2, "lift") === 3000,
  String(belop(vinduOgRunde2, "lift")),
);

for (const dogn of [1, 2, 3]) {
  const alenePrivat = beregnBestilling({
    kundetype: "privat",
    tillegg: { lift: true, lift_dogn: dogn },
    tjenester: { vinduspuss: { valgt: true, antall: 40, mengde: 40, hoyde: "0-8" } },
  });
  check(
    `vinduspuss alene, privat, lift ${dogn} døgn`,
    belop(alenePrivat, "lift") === 2000 * dogn && !linje(alenePrivat, "samkjoring"),
    JSON.stringify({ lift: belop(alenePrivat, "lift"), rabatt: belop(alenePrivat, "samkjoring") }),
  );

  const aleneNaering = beregnBestilling({
    kundetype: "naering",
    tillegg: { lift: true, lift_dogn: dogn },
    tjenester: { vinduspuss: { valgt: true, antall: 40, mengde: 40, hoyde: "0-8" } },
  });
  check(
    `vinduspuss alene, næring, lift ${dogn} døgn`,
    belop(aleneNaering, "lift") === 1600 * dogn,
    JSON.stringify({ lift: belop(aleneNaering, "lift") }),
  );

  const kombiPrivat = beregnBestilling({
    kundetype: "privat",
    tillegg: { lift: true, lift_dogn: dogn },
    tjenester: {
      vinduspuss: { valgt: true, antall: 40, mengde: 40, hoyde: "0-8" },
      takrennerens: { valgt: true, mengde: 50 },
    },
  });
  check(
    `vinduspuss kombinert, privat, lift ${dogn} døgn uten rabatt på lift`,
    belop(kombiPrivat, "lift") === 3000 * dogn,
    JSON.stringify({ lift: belop(kombiPrivat, "lift"), rabatt: belop(kombiPrivat, "samkjoring") }),
  );

  const kombiNaering = beregnBestilling({
    kundetype: "naering",
    tillegg: { lift: true, lift_dogn: dogn },
    tjenester: {
      vinduspuss: { valgt: true, antall: 40, mengde: 40, hoyde: "0-8" },
      takrennerens: { valgt: true, mengde: 50 },
    },
  });
  check(
    `vinduspuss kombinert, næring, lift ${dogn} døgn`,
    belop(kombiNaering, "lift") === 2400 * dogn,
    JSON.stringify({ lift: belop(kombiNaering, "lift") }),
  );
}

const runde2 = beregnBestilling({
  kundetype: "privat",
  tjenester: {
    punktbehandling_runde2: { valgt: true, mengde: 121 },
  },
});
check(
  "runde 2 på 121 m² gir 7 563",
  belop(runde2, "punktbehandling_runde2") === 7563 && runde2.total === 7563,
  JSON.stringify({ belop: belop(runde2, "punktbehandling_runde2"), total: runde2.total }),
);
const runde2Navn = String(linje(runde2, "punktbehandling_runde2")?.navn || "");
const runde2Merknad = String(linje(runde2, "punktbehandling_runde2")?.merknad || "");
check(
  "runde 2 bruker ny tittel og pris bare på prislinjen",
  runde2Navn === "Runde 2 som punktbehandling (ved kraftig begroing), 121 m²" &&
    !runde2Navn.includes("62,50") &&
    !runde2Navn.includes("50 kr/m²") &&
    !runde2Merknad.includes("62,50") &&
    belop(runde2, "punktbehandling_runde2") === 7563,
  JSON.stringify({ navn: runde2Navn, merknad: runde2Merknad, belop: belop(runde2, "punktbehandling_runde2") }),
);
const runde2Naering = beregnBestilling({
  kundetype: "naering",
  tjenester: {
    punktbehandling_runde2: { valgt: true, mengde: 121 },
  },
});
const runde2NaeringNavn = String(linje(runde2Naering, "punktbehandling_runde2")?.navn || "");
check(
  "runde 2 næring gjentar ikke satsen i navnet",
  runde2NaeringNavn === "Runde 2 som punktbehandling (ved kraftig begroing), 121 m²" &&
    !runde2NaeringNavn.includes("62,50") &&
    !runde2NaeringNavn.includes("50 kr/m²") &&
    belop(runde2Naering, "punktbehandling_runde2") === 6050.4,
  JSON.stringify({ navn: runde2NaeringNavn, belop: belop(runde2Naering, "punktbehandling_runde2") }),
);

const naeringFasade = beregnBestilling({
  kundetype: "naering",
  tjenester: {
    fasadevask: { valgt: true, mengde: 300 },
  },
});
check(
  "næring fasadevask 300 m² vises som 40 kr/m² eks. mva",
  String(linje(naeringFasade, "fasadevask")?.navn || "").includes("40 kr/m²") &&
    naeringFasade.total === 12000,
  JSON.stringify({ navn: linje(naeringFasade, "fasadevask")?.navn, total: naeringFasade.total }),
);

const klient = readFileSync(new URL("../src/js/bestill.js", import.meta.url), "utf8");
const konfig = readFileSync(new URL("../src/js/config.js", import.meta.url), "utf8");
check("klienten sender sprosser", klient.includes("item.sprosser"));
check("klienten sender høyde", klient.includes("item.hoyde"));
check("klienten sender antall som mengde", klient.includes("item.mengde = item.antall"));
check("klienten henter pris fra serveren", klient.includes("/api/bestilling/beregn"));
check("klienten har ingen egen vinduspris", !klient.includes("70 kr") && !/\* 1\.5/.test(klient));
check("næring fasadevask bruker 40 kr eks. mva", konfig.includes("sats: 40") && konfig.includes("inkl === 49"));
check(
  "pakkesetning privat bruker 125 + 35 + 60 = 220",
  pakkeVerdiSetning(false) === "125 + 35 + 60 = 220 kr/m² verdi før pakkepris.",
  pakkeVerdiSetning(false),
);
check(
  "pakkesetning næring bruker 100 + 28 + 48 = 176 eks. mva",
  pakkeVerdiSetning(true) === "100 + 28 + 48 = 176 kr/m² verdi før pakkepris eks. mva.",
  pakkeVerdiSetning(true),
);
check("bookingetikett for borettslag er sameie", konfig.includes('borettslag: "Borettslag og sameie"'));
check(
  "klienten velger drone og Takvakt fra ?tjeneste=",
  klient.includes('params.get("tjeneste")') &&
    klient.includes('taksjekk: "tilstandskontroll_tak"') &&
    klient.includes('takvakt: "arlig_takvakt"') &&
    klient.includes("applyQueryService()"),
);

if (fails.length) {
  console.error(`\n${fails.length} kalkulatortestar feila`);
  process.exit(1);
}
console.log("\nAlle kalkulatortestar OK");
