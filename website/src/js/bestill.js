import { eksSatsFraInkl, pakkeVerdiSetning } from "./config.js";
import {
  coverageMessage,
  estimateFootprint,
  searchAddresses,
} from "./kartverket.js";

function kr(value) {
  if (value == null || Number.isNaN(Number(value))) return "Etter vurdering";
  return `${Number(value).toLocaleString("nb-NO", { maximumFractionDigits: 2 })} kr`;
}

function krAar(value) {
  if (value == null || Number.isNaN(Number(value))) return "Etter vurdering";
  return `${Number(value).toLocaleString("nb-NO", { maximumFractionDigits: 2 })} kr/år`;
}

function mvaOrd(data) {
  return data?.mva_modus === "eks" ? "eks. mva" : "inkl. mva";
}

function erB2b(kundetype) {
  return kundetype === "borettslag" || kundetype === "sameie" || kundetype === "naering";
}

function parseKrTall(raw) {
  return Number(String(raw).replace(/\s/g, "").replace(",", "."));
}

function visEksTall(inkl) {
  const eks = eksSatsFraInkl(inkl);
  const vist = Number.isInteger(eks) ? String(eks) : String(eks).replace(".", ",");
  return vist.replace(/\B(?=(\d{3})+(?!\d))/g, " ");
}

function tilNaeringstekst(text) {
  return String(text || "")
    .replace(/(\d[\d\s]*(?:,\d+)?)(?:\s*[–-]\s*(\d[\d\s]*(?:,\d+)?))?\s*kr/g, (match, first, second) => {
      const a = parseKrTall(first);
      if (!Number.isFinite(a)) return match;
      if (second) {
        const b = parseKrTall(second);
        if (!Number.isFinite(b)) return match;
        return `${visEksTall(a)}–${visEksTall(b)} kr`;
      }
      return `${visEksTall(a)} kr`;
    })
    .replaceAll("inkl. mva", "eks. mva");
}

const mvaOriginalText = new WeakMap();

function syncMvaLabels(root) {
  const naering = (root.querySelector("[name=kundetype]:checked")?.value || "privat") === "naering";
  const walker = document.createTreeWalker(root, NodeFilter.SHOW_TEXT);
  while (walker.nextNode()) {
    const node = walker.currentNode;
    if (node.parentElement?.closest("label")?.querySelector("[name=kundetype]")) continue;
    if (node.parentElement?.closest("[data-mva-skip]")) continue;
    if (!mvaOriginalText.has(node)) mvaOriginalText.set(node, node.nodeValue);
    const original = mvaOriginalText.get(node) || "";
    node.nodeValue = naering ? tilNaeringstekst(original) : original;
  }
  root.querySelectorAll("[data-pakke-verdi]").forEach((el) => {
    el.textContent = pakkeVerdiSetning(naering);
  });
}

function initSteg(root) {
  const host = root.matches("[data-bestill]") ? root : root.querySelector("[data-bestill]") || root;
  host.dataset.aktivSteg = "1";
  const nav = document.createElement("div");
  nav.className = "flex gap-3";
  nav.innerHTML = '<button type="button" data-steg-tilbake class="rounded-xl border border-forest/20 px-4 py-3 font-semibold text-forest">Tilbake</button><button type="button" data-steg-neste class="btn-ocher rounded-xl px-4 py-3 font-semibold">Neste</button>';
  host.querySelector("[data-bestill-form]")?.appendChild(nav);
  const vis = () => {
    const steg = Number(host.dataset.aktivSteg || 1);
    nav.querySelector("[data-steg-tilbake]").hidden = steg === 1;
    nav.querySelector("[data-steg-neste]").hidden = steg === 3;
  };
  nav.querySelector("[data-steg-neste]").addEventListener("click", () => {
    host.dataset.aktivSteg = String(Math.min(3, Number(host.dataset.aktivSteg || 1) + 1));
    vis();
  });
  nav.querySelector("[data-steg-tilbake]").addEventListener("click", () => {
    host.dataset.aktivSteg = String(Math.max(1, Number(host.dataset.aktivSteg || 1) - 1));
    vis();
  });
  host.querySelector("[data-egne-mal]")?.addEventListener("toggle", (event) => {
    host.classList.toggle("maal-apen", event.currentTarget.open);
  });
  host.visSteg = vis;
  vis();
}

function formRoot() {
  return document.querySelector("[data-bestill]");
}

function collect(root) {
  const kundetype = root.querySelector("[name=kundetype]:checked")?.value || "privat";
  const tjenester = {};
  root.querySelectorAll("[data-tjeneste]").forEach((card) => {
    const id = card.getAttribute("data-tjeneste");
    const check = card.querySelector("[data-velg]");
    if (!check?.checked) return;
    const mengde = card.querySelector("[data-mengde]") || root.querySelector(`[data-maal-for="${id}"] [data-mengde]`);
    const item = { valgt: true };
    if (mengde) item.mengde = Number(mengde.value || 0);
    if (id === "vinduspuss") {
      item.antall = Number((card.querySelector("[data-antall]") || root.querySelector('[data-maal-for="vinduspuss"] [data-antall]'))?.value || 0);
      item.mengde = item.antall;
      item.hoyde = card.querySelector("[data-hoyde]")?.value || "0-8";
      item.sprosser = Boolean(card.querySelector("[data-sprosser]")?.checked);
      item.vanskelig = Boolean(card.querySelector("[data-vanskelig]")?.checked);
    }
    if (id === "tilstandskontroll_tak") {
      item.variant = card.querySelector("[data-variant]")?.value || "standard";
    }
    if (id === "arlig_takvakt") {
      item.takvaktType = card.querySelector("[data-takvakt-type]")?.value || "sameie";
    }
    tjenester[id] = item;
  });
  return {
    kundetype,
    tjenester,
    tillegg: {
      lift: Boolean(root.querySelector("[data-lift]")?.checked),
      lift_dogn: Number(root.querySelector("[data-lift-dogn]")?.value || 1),
    },
    lat: root.querySelector("[name=lat]")?.value || "",
    lon: root.querySelector("[name=lon]")?.value || "",
    reisesone: root.querySelector("[name=reisesone]")?.value || "",
    reise_km: root.querySelector("[name=reise_km]")?.value || "",
    adresse: root.querySelector("[name=adresse]")?.value || "",
    postnummer: root.querySelector("[name=postnummer]")?.value || "",
    poststed: root.querySelector("[name=poststed]")?.value || "",
    kommune: root.querySelector("[name=kommune]")?.value || "",
    grunnflate_estimat: root.querySelector("[name=grunnflate_estimat]")?.value || "",
    kommunenummer: root.querySelector("[name=kommunenummer]")?.value || "",
    gnr: root.querySelector("[name=gnr]")?.value || "",
    bnr: root.querySelector("[name=bnr]")?.value || "",
    navn: root.querySelector("[name=navn]")?.value || "",
    telefon: root.querySelector("[name=telefon]")?.value || "",
    epost: root.querySelector("[name=epost]")?.value || "",
    tidspunkt: root.querySelector("[name=tidspunkt]")?.value || "",
    kommentar: root.querySelector("[name=kommentar]")?.value || "",
    rolle: root.querySelector("[name=rolle]")?.value || "",
    organisasjon: root.querySelector("[name=organisasjon]")?.value || "",
    byggnavn: root.querySelector("[name=byggnavn]")?.value || "",
    vilkar: Boolean(root.querySelector("[name=vilkar]")?.checked),
    samtykke_markedsforing: Boolean(root.querySelector("[name=samtykke_markedsforing]")?.checked),
    nettsted: root.querySelector("[name=nettsted]")?.value || "",
    firmanettside: root.querySelector("[name=firmanettside]")?.value || "",
    formLoadedAt: Number(root.querySelector("[name=formLoadedAt]")?.value || 0),
    adresseBekreftet: root.dataset.adresseBekreftet === "true",
  };
}

function sessionId() {
  const key = "fasaderen_okt";
  let value = sessionStorage.getItem(key);
  if (!value) {
    value = `${Date.now()}-${Math.random().toString(16).slice(2)}`;
    sessionStorage.setItem(key, value);
  }
  return value;
}

function apiHeaders() {
  return {
    "Content-Type": "application/json",
    "X-Fasaderen-Okt": sessionId(),
  };
}

function showFlereBygg(root) {
  root.querySelector("[data-flere-bygg]")?.classList.remove("hidden");
}

function clearQuote(root, message) {
  renderLines(root, { linjer: [], total: null, arsavtale_sum: null, mva_andel: null, direktepris: true, merknader: [message] });
  const total = root.querySelector("[data-total]");
  if (total) total.textContent = "Ikke gjeldende";
}

function renderLines(root, data) {
  const list = root.querySelector("[data-linjer]");
  const total = root.querySelector("[data-total]");
  const arsavtale = root.querySelector("[data-arsavtale]");
  const mva = root.querySelector("[data-mva]");
  const note = root.querySelector("[data-prisnote]");
  if (!list) return;
  list.innerHTML = "";
  (data.linjer || []).forEach((item) => {
    const li = document.createElement("li");
    li.className = "flex flex-col gap-1 border-b border-forest/10 py-3 sm:flex-row sm:items-start sm:justify-between";
    const left = document.createElement("div");
    const title = document.createElement("p");
    title.className = "font-semibold text-forest";
    title.textContent = item.navn;
    left.appendChild(title);
    if (item.merknad) {
      const merknad = document.createElement("p");
      merknad.className = "text-sm leading-6 text-muted";
      merknad.textContent = item.merknad;
      left.appendChild(merknad);
    }
    const price = document.createElement("p");
    price.className = "whitespace-nowrap font-semibold text-forest";
    price.textContent =
      item.vurdering || item.belop == null
        ? "Etter vurdering"
        : item.arsavtale
          ? `${krAar(item.belop)} ${mvaOrd(data)}`
          : `${kr(item.belop)} ${mvaOrd(data)}`;
    li.append(left, price);
    list.appendChild(li);
  });
  if (total) {
    total.textContent = data.total != null ? kr(data.total) : "Fra-pris etter vurdering";
  }
  if (arsavtale) {
    if (data.arsavtale_sum) {
      arsavtale.textContent = `Årlig Takvakt: ${krAar(data.arsavtale_sum)} ${mvaOrd(data)}`;
      arsavtale.classList.remove("hidden");
    } else {
      arsavtale.textContent = "";
      arsavtale.classList.add("hidden");
    }
  }
  if (mva) {
    mva.textContent = "Privat, borettslag og sameie: inkl. mva. Næring: eks. mva.";
  }
  if (note) {
    note.textContent = (data.merknader || []).join(" ");
  }
}

function setField(root, name, value) {
  const field = root.querySelector(`[name="${name}"]`);
  if (field) field.value = value ?? "";
  if (name === "adresse") {
    const vist = root.querySelector("[data-steg2-adresse]");
    if (vist) vist.textContent = value ? `Adresse: ${value}` : "Adresse velges i steg 1.";
  }
}

function setHidden(root, address, footprint) {
  setField(root, "adresse", address.label || address.adressetekst);
  setField(root, "postnummer", address.postnummer);
  setField(root, "poststed", address.poststed);
  setField(root, "kommune", address.kommunenavn);
  setField(root, "kommunenummer", address.kommunenummer);
  setField(root, "gnr", address.gardsnummer);
  setField(root, "bnr", address.bruksnummer);
  setField(root, "lat", address.lat);
  setField(root, "lon", address.lon);
  setField(root, "grunnflate_estimat", footprint);
}

function clearStoredAddress(root) {
  setField(root, "postnummer", "");
  setField(root, "poststed", "");
  setField(root, "kommune", "");
  setField(root, "kommunenummer", "");
  setField(root, "gnr", "");
  setField(root, "bnr", "");
  setField(root, "lat", "");
  setField(root, "lon", "");
  setField(root, "grunnflate_estimat", "");
}

export function initBestill() {
  const root = formRoot();
  if (!root) return;

  const search = root.querySelector("[data-bestill-sok]");
  const list = root.querySelector("[data-bestill-suggest]");
  const status = root.querySelector("[data-bestill-status]");
  const areal = root.querySelector("[data-bestill-areal]");
  const soneWrap = root.querySelector("[data-sone-wrap]");
  let debounce = 0;
  let calcTimer = 0;
  let searchSeq = 0;
  let chooseSeq = 0;
  let calcSeq = 0;
  let calcAbort = null;
  let selectedLabel = "";

  function hideFlereBygg() {
    root.querySelector("[data-flere-bygg]")?.classList.add("hidden");
  }

  function invalidateCalc() {
    calcSeq += 1;
    calcAbort?.abort();
    calcAbort = null;
    window.clearTimeout(calcTimer);
  }

  async function beregn() {
    // Prisen regnes på serveren. Klienten sender valgte tjenester, mål, høyde, sprosser og vanskelig tilkomst, og viser linjene fra /api/bestilling/beregn.
    const seq = ++calcSeq;
    const addressSeq = chooseSeq;
    calcAbort?.abort();
    calcAbort = new AbortController();
    const payload = collect(root);
    const response = await fetch("/api/bestilling/beregn", {
      method: "POST",
      headers: apiHeaders(),
      body: JSON.stringify(payload),
      signal: calcAbort.signal,
    });
    const data = await response.json();
    if (seq !== calcSeq || addressSeq !== chooseSeq) return data;
    if (data.flereBygg) {
      clearQuote(root, "Sjekker du flere bygg eller et boligselskap? Legg igjen navn, mobil og adressene, så lager vi et samlet tilbud til deg.");
      showFlereBygg(root);
      return data;
    }
    if (response.status === 429) {
      clearQuote(root, "Prisberegningen er begrenset til 15 ganger per time. Den forrige summen er ikke lenger gjeldende. Vent litt og prøv igjen.");
      return data;
    }
    if (!response.ok) {
      clearQuote(root, "Prisen kunne ikke beregnes akkurat nå. Den forrige summen er ikke lenger gjeldende. Prøv igjen.");
      throw new Error("beregn");
    }
    hideFlereBygg();
    renderLines(root, data);
    return data;
  }

  function scheduleCalc() {
    window.clearTimeout(calcTimer);
    calcTimer = window.setTimeout(() => {
      beregn().catch((error) => {
        if (error?.name === "AbortError") return;
        clearQuote(root, "Prisen kunne ikke beregnes akkurat nå. Den forrige summen er ikke lenger gjeldende. Prøv igjen.");
      });
    }, 900);
  }

  function forgetChosenAddress() {
    selectedLabel = "";
    root.dataset.adresseBekreftet = "false";
    chooseSeq += 1;
    invalidateCalc();
    clearStoredAddress(root);
    clearQuote(root, "Adressen er endret. Den forrige summen er ikke lenger gjeldende.");
    if (soneWrap) soneWrap.classList.remove("hidden");
    if (areal) areal.textContent = "Adressen er endret. Velg treff på nytt, eller bruk innskrevet adresse og reisesone. Tidligere koordinater er fjernet.";
    if (status) status.textContent = "";
  }

  function syncB2bFields() {
    const kundetype = root.querySelector("[name=kundetype]:checked")?.value || "privat";
    const wrap = root.querySelector("[data-b2b-bestill]");
    if (wrap) wrap.classList.toggle("hidden", !erB2b(kundetype));
    root.querySelectorAll("[data-naering-fasade]").forEach((note) => {
      note.classList.toggle("hidden", kundetype !== "naering");
    });
    syncMvaLabels(root);
  }

  function setKundetype(value) {
    const allowed = new Set(["privat", "borettslag", "sameie", "naering"]);
    if (!allowed.has(value)) return;
    const radio = root.querySelector(`[name=kundetype][value="${value}"]`);
    if (radio) radio.checked = true;
  }

  function applyQueryService() {
    const params = new URLSearchParams(window.location.search);
    const tjeneste = params.get("tjeneste");
    const map = { taksjekk: "tilstandskontroll_tak", takvakt: "arlig_takvakt" };
    const id = map[tjeneste || ""];
    if (id) {
      const card = root.querySelector(`[data-tjeneste="${id}"]`);
      const check = card?.querySelector("[data-velg]");
      if (check) check.checked = true;
      card?.scrollIntoView({ behavior: "smooth", block: "center" });
    }
    const kundetype = params.get("kundetype");
    if (kundetype) setKundetype(kundetype);
  }

  function applyHandoff() {
    const params = new URLSearchParams(window.location.search);
    let stored = null;
    try {
      stored = JSON.parse(sessionStorage.getItem("fasaderen_bestill_handoff") || "null");
    } catch {
      stored = null;
    }
    sessionStorage.removeItem("fasaderen_bestill_handoff");
    const kundetype = params.get("kundetype") || stored?.kundetype || "";
    if (kundetype) setKundetype(kundetype);
    const urlAdresse = params.get("adresse") || "";
    const lagretAdresse = stored?.address?.label || stored?.adresse || "";
    const adresse = urlAdresse || lagretAdresse;
    if (stored?.navn && root.querySelector("[name=navn]") && !root.querySelector("[name=navn]").value) {
      root.querySelector("[name=navn]").value = stored.navn;
    }
    if (stored?.byggnavn) {
      const byggnavnFelt = root.querySelector("[name=byggnavn]");
      if (byggnavnFelt && !byggnavnFelt.value) byggnavnFelt.value = stored.byggnavn;
    }
    if (!adresse) return;
    if (search) search.value = adresse;
    setField(root, "adresse", adresse);
    const sammeSomLagret = !urlAdresse || urlAdresse === lagretAdresse;
    if (sammeSomLagret && stored?.address?.lat != null && stored?.address?.lon != null) {
      choose(stored.address);
      return;
    }
    root.dataset.adresseBekreftet = "true";
    if (soneWrap) soneWrap.classList.remove("hidden");
    scheduleCalc();
  }

  async function choose(address) {
    const seq = ++chooseSeq;
    invalidateCalc();
    selectedLabel = address.label || "";
    root.dataset.adresseBekreftet = "true";
    if (search) search.value = address.label;
    if (list) {
      list.innerHTML = "";
      list.classList.add("hidden");
    }
    const coverage = coverageMessage(address);
    if (status) status.textContent = coverage.text;
    setHidden(root, address, "");
    if (soneWrap) soneWrap.classList.add("hidden");
    if (areal) areal.textContent = "Henter veiledende grunnflate fra kartdata.";
    clearQuote(root, "Adresseoppslaget pågår. Den forrige summen er ikke lenger gjeldende.");
    const lookupFailed = () => {
      if (seq !== chooseSeq) return;
      if (areal) areal.textContent = "Grunnflaten kunne ikke hentes. Oppgi areal selv. Kartet viser grunnflate. Skråtak er typisk 15–25 % større. Fasade er brutto veggareal uten vindusfratrekk. Garasje og uthus inngår ikke automatisk.";
      clearQuote(root, "Adresseoppslaget feilet. Det forrige tilbudet er ikke lenger gjeldende. Prøv igjen.");
    };
    try {
      const lookup = await fetch("/api/bestilling/oppslag", {
        method: "POST",
        headers: apiHeaders(),
        body: JSON.stringify({
          adresse: address.label || address.adressetekst,
          lat: address.lat,
          lon: address.lon,
          adresseBekreftet: true,
        }),
      });
      const lookupData = await lookup.json();
      if (seq !== chooseSeq) return;
      hideFlereBygg();
      if (!lookup.ok && !lookupData.flereBygg) {
        lookupFailed();
        return;
      }
      if (lookupData.flereBygg) {
        clearQuote(root, "Sjekker du flere bygg eller et boligselskap? Legg igjen navn, mobil og adressene, så lager vi et samlet tilbud til deg.");
        showFlereBygg(root);
        if (areal) areal.textContent = "Sjekker du flere bygg eller et boligselskap? Legg igjen navn, mobil og adressene, så lager vi et samlet tilbud til deg.";
        return;
      }
      const footprint = await estimateFootprint(address.lat, address.lon);
      if (seq !== chooseSeq) return;
      setHidden(root, address, footprint);
      if (areal) {
        areal.textContent = footprint
          ? `${footprint}. Kartet viser grunnflate. Skråtak er typisk 15–25 % større. Fasade er brutto veggareal uten vindusfratrekk. Garasje og uthus inngår ikke automatisk.`
          : "Fant ikke grunnflate i kartdata. Oppgi areal selv. Kartet viser grunnflate. Skråtak er typisk 15–25 % større. Fasade er brutto veggareal uten vindusfratrekk. Garasje og uthus inngår ikke automatisk.";
      }
      scheduleCalc();
    } catch {
      if (seq !== chooseSeq) return;
      lookupFailed();
    }
  }

  search?.addEventListener("input", () => {
    if (selectedLabel && search.value.trim() !== selectedLabel) {
      forgetChosenAddress();
      setField(root, "adresse", search.value.trim());
      scheduleCalc();
    }
    window.clearTimeout(debounce);
    debounce = window.setTimeout(async () => {
      const query = search.value.trim();
      const seq = ++searchSeq;
      if (query.length < 3) {
        list?.classList.add("hidden");
        return;
      }
      try {
        const items = await searchAddresses(query);
        if (seq !== searchSeq || !list) return;
        list.innerHTML = "";
        items.forEach((item) => {
          const button = document.createElement("button");
          button.type = "button";
          button.className = "block w-full px-3 py-2 text-left text-sm hover:bg-mint";
          button.textContent = item.label;
          button.addEventListener("click", () => choose(item));
          list.appendChild(button);
        });
        list.classList.toggle("hidden", items.length === 0);
      } catch {
        if (seq !== searchSeq) return;
        if (status) status.textContent = "Adressesøket svarte ikke. Skriv adressen og velg reisesone.";
        soneWrap?.classList.remove("hidden");
      }
    }, 220);
  });

  search?.addEventListener("change", () => {
    if (!selectedLabel || search.value.trim() !== selectedLabel) {
      forgetChosenAddress();
      setField(root, "adresse", search.value.trim());
    }
    scheduleCalc();
  });

  root.querySelector("[data-bruk-adresse]")?.addEventListener("mousedown", (event) => {
    event.preventDefault();
  });
  root.querySelector("[data-bruk-adresse]")?.addEventListener("click", () => {
    const typed = search?.value.trim() || "";
    if (selectedLabel && typed === selectedLabel) {
      root.dataset.adresseBekreftet = "true";
      setField(root, "adresse", typed);
      scheduleCalc();
      return;
    }
    forgetChosenAddress();
    if (typed) root.dataset.adresseBekreftet = "true";
    setField(root, "adresse", typed);
    if (typed) {
      const seq = chooseSeq;
      fetch("/api/bestilling/oppslag", {
        method: "POST",
        headers: apiHeaders(),
        body: JSON.stringify({ adresse: typed, adresseBekreftet: true }),
      })
        .then((response) => response.json())
        .then((data) => {
          if (seq !== chooseSeq) return;
          if (data.flereBygg) {
            clearQuote(root, "Sjekker du flere bygg eller et boligselskap? Legg igjen navn, mobil og adressene, så lager vi et samlet tilbud til deg.");
            showFlereBygg(root);
          }
        })
        .catch(() => {
          if (seq !== chooseSeq) return;
          clearQuote(root, "Adresseoppslaget feilet. Det forrige tilbudet er ikke lenger gjeldende. Prøv igjen.");
        });
    }
    scheduleCalc();
  });

  root.querySelectorAll("[name=kundetype]").forEach((input) => {
    input.addEventListener("change", syncB2bFields);
  });
  applyQueryService();
  applyHandoff();
  syncB2bFields();
  initSteg(root);

  root.addEventListener("change", scheduleCalc);
  root.addEventListener("input", (event) => {
    if (event.target.matches("input, select, textarea") && event.target !== search) scheduleCalc();
  });

  root.querySelector("[data-bestill-form]")?.addEventListener("submit", async (event) => {
    event.preventDefault();
    const error = root.querySelector("[data-bestill-feil]");
    const confirm = document.querySelector("[data-bestill-bekreftelse]");
    if (error) {
      error.classList.add("hidden");
      error.textContent = "";
    }
    const payload = collect(root);
    if (!payload.adresse && search?.value) payload.adresse = search.value.trim();
    if (root.dataset.aktivSteg !== "3") {
      root.dataset.aktivSteg = "3";
      root.visSteg?.();
    }
    if (!payload.vilkar) {
      if (error) {
        error.textContent = "Kryss av for at du har lest forbehold og personvern.";
        error.classList.remove("hidden");
      }
      return;
    }
    const submit = root.querySelector("[data-bestill-form] button[type=submit]");
    if (submit?.disabled) return;
    if (submit) submit.disabled = true;
    try {
      const response = await fetch("/api/bestilling", {
        method: "POST",
        headers: apiHeaders(),
        body: JSON.stringify(payload),
      });
      const data = await response.json();
      if (!response.ok || !data.ok) {
        const map = {
          kontakt: "Oppgi navn, telefon og e-post.",
          adresse: "Oppgi adressen for oppdraget.",
          vilkar: "Kryss av for at du har lest forbehold og personvern.",
          reise: "Velg adresse eller reisesone slik at reise kan beregnes.",
          tjeneste: "Velg minst én tjeneste.",
          mengde: "Oppgi gyldig mengde for alle avkryssede tjenester.",
          beregning: "Bestillingen kan ikke sendes før valgte tjenester er gyldige.",
          rate: "For mange forsøk. Vent litt og prøv igjen.",
        };
        root.dataset.aktivSteg = "3";
        root.visSteg?.();
        const detail = Array.isArray(data.merknader) ? data.merknader.filter(Boolean).join(" ") : "";
        throw new Error(detail || map[data.error] || "Bestillingen kunne ikke sendes.");
      }
      if (confirm) {
        confirm.classList.remove("hidden");
        const ref = confirm.querySelector("[data-referanse]");
        if (ref) ref.textContent = data.referanse;
        renderLines(confirm, data.oppsummering || {});
        confirm.scrollIntoView({ behavior: "smooth", block: "start" });
      }
      root.classList.add("hidden");
    } catch (err) {
      if (error) {
        error.textContent = err.message;
        error.classList.remove("hidden");
      }
      if (submit) submit.disabled = false;
    }
  });

  const loaded = root.querySelector("[name=formLoadedAt]");
  if (loaded) loaded.value = String(Date.now());

  root.querySelector("[data-flere-bygg-form]")?.addEventListener("submit", async (event) => {
    event.preventDefault();
    const form = event.currentTarget;
    const error = root.querySelector("[data-flere-bygg-feil]");
    const ok = root.querySelector("[data-flere-bygg-ok]");
    if (error) {
      error.classList.add("hidden");
      error.textContent = "";
    }
    const navn = form.querySelector("[name=navn]")?.value || "";
    const mobil = form.querySelector("[name=mobil]")?.value || "";
    const epost = form.querySelector("[name=epost]")?.value || "";
    const adresser = form.querySelector("[name=adresser]")?.value || "";
    try {
      const response = await fetch("/api/foresporsel", {
        method: "POST",
        headers: apiHeaders(),
        body: JSON.stringify({
          navn,
          mobil,
          epost,
          adresse: adresser,
          kundetype: "naering",
          tjeneste: "samlet tilbud",
          kommentar: adresser.slice(0, 4000),
        }),
      });
      const data = await response.json();
      if (!response.ok || !data.ok) throw new Error("Forespørselen kunne ikke sendes. Oppgi navn, mobil og adressene.");
      form.classList.add("hidden");
      ok?.classList.remove("hidden");
    } catch (err) {
      if (error) {
        error.textContent = err.message;
        error.classList.remove("hidden");
      }
    }
  });

  scheduleCalc();
}
