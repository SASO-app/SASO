export const CONFIG = {
  PHONE_DISPLAY: "55 59 05 55",
  PHONE_TEL: "+4755590555",
  EMAIL: "post@fasaderen.no",
  SITE: "https://www.fasaderen.no",
  GOOGLE_PROFILE:
    "https://www.google.com/maps/search/?api=1&query=Fasaderen%20AS%20Valavegen%2050%205355%20Knarrevik",
};

export const CORE_AREAS = {
  "4601": "Bergen",
  "4627": "Askøy",
  "4626": "Øygarden",
  "4624": "Bjørnafjorden",
  "4631": "Alver",
};

export const NAERING_FASADE = {
  sats: 40,
  minstepris: 4000,
  tekst: "Fasadevask næring: fra 40 kr/m² eks. mva, minstepris 4 000 kr eks. mva.",
};

export function eksSatsFraInkl(inkl) {
  if (inkl === 49) return NAERING_FASADE.sats;
  if (inkl === 5000) return NAERING_FASADE.minstepris;
  return Math.round((inkl / 1.25) * 100) / 100;
}

export const PAKKE_M2_INKL = {
  takbehandling: 125,
  avspyling: 35,
  impregnering: 60,
};

export function pakkeVerdiSetning(naering = false) {
  const inkl = [PAKKE_M2_INKL.takbehandling, PAKKE_M2_INKL.avspyling, PAKKE_M2_INKL.impregnering];
  const tall = naering ? inkl.map((sats) => eksSatsFraInkl(sats)) : inkl;
  const sum = tall.reduce((total, sats) => total + sats, 0);
  const mva = naering ? " eks. mva" : "";
  return `${tall.join(" + ")} = ${sum} kr/m² verdi før pakkepris${mva}.`;
}

export const SERVICES = {
  takbehandling: "Kjemisk takbehandling",
  taksjekk: "Takbehandling",
  takrennerens: "Takrennerens",
  fasadevask: "Fasadevask",
  takfornying: "Takfornying",
  pipe: "Pipe og taksikring",
  borettslag: "Borettslag og sameie",
  vinduspuss: "Vinduspuss",
  impregnering: "Impregnering",
  vedlikeholdsavtaler: "Vedlikeholdsavtaler",
  gardsplass: "Gårdsplass, mur og stein",
  fasademaling: "Fasademaling",
  generell: "Utvendig vedlikehold",
};
