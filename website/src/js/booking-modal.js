import { NAERING_FASADE, SERVICES } from "./config.js";
import {
  coverageMessage,
  estimateFootprint,
  fillHiddenAddressFields,
  searchAddresses,
} from "./kartverket.js";

let state = createState();

function createState() {
  return {
    step: 1,
    kundetype: "privat",
    address: null,
    typedAddress: "",
    byggnavn: "",
    kontakt: "",
    service: "generell",
    footprint: "",
    comboVindu: false,
  };
}

function dialog() {
  return document.getElementById("booking-dialog");
}

function formEl() {
  return document.getElementById("booking-form");
}

function serviceLabel(key) {
  return SERVICES[key] || SERVICES.generell;
}

function currentAddressLabel() {
  if (state.address?.label) return state.address.label;
  if (state.typedAddress) return state.typedAddress;
  if (state.byggnavn) return state.byggnavn;
  return "";
}

function setStep(step) {
  state.step = step;
  const root = dialog();
  if (!root) return;
  root.querySelectorAll("[data-step]").forEach((panel) => {
    panel.classList.toggle("hidden", Number(panel.getAttribute("data-step")) !== step);
  });
  root.querySelectorAll("[data-step-dot]").forEach((dot) => {
    const n = Number(dot.getAttribute("data-step-dot"));
    if (n === step) dot.setAttribute("aria-current", "step");
    else dot.removeAttribute("aria-current");
  });
  root.querySelector("[data-confirm]")?.classList.add("hidden");
  root.querySelector("[data-flow]")?.classList.remove("hidden");
  const next = root.querySelector("[data-next]");
  const back = root.querySelector("[data-back]");
  if (next) next.classList.toggle("hidden", step === 2);
  if (back) back.classList.toggle("invisible", step === 1);
}

function renderStep1() {
  const root = dialog();
  const label = root.querySelector("[data-confirmed-address]");
  const coverage = root.querySelector("[data-modal-coverage]");
  const search = root.querySelector("[data-modal-address-search]");
  const service = root.querySelector("[data-service-select]");
  if (label) label.textContent = currentAddressLabel() || "Adresse ikke valgt ennå";
  if (search && !search.value && currentAddressLabel()) search.value = currentAddressLabel();
  if (service) service.value = SERVICES[state.service] ? state.service : "generell";
  if (coverage) {
    if (state.address) {
      const msg = coverageMessage(state.address);
      coverage.textContent = msg.text;
      coverage.classList.remove("hidden");
    } else {
      coverage.classList.add("hidden");
    }
  }
  root.querySelectorAll("[data-kundetype]").forEach((btn) => {
    const active = btn.getAttribute("data-kundetype") === state.kundetype;
    btn.setAttribute("aria-pressed", active ? "true" : "false");
    btn.classList.toggle("border-ocher", active);
    btn.classList.toggle("bg-mint", active);
  });
  const b2bFields = root.querySelector("[data-b2b-fields]");
  b2bFields?.classList.toggle("hidden", state.kundetype !== "naering");
  const naeringPris = root.querySelector("[data-modal-naering-pris]");
  if (naeringPris) {
    naeringPris.textContent = NAERING_FASADE.tekst;
    naeringPris.classList.toggle("hidden", state.kundetype !== "naering");
  }
}

async function lookupFootprint() {
  if (!state.address?.lat || !state.address?.lon) return;
  try {
    state.footprint = await estimateFootprint(state.address.lat, state.address.lon);
  } catch {
    state.footprint = "";
  }
}

function syncForms() {
  const visible = formEl();
  if (!visible) return;
  const values = {
    kundetype: state.kundetype === "naering" ? "Borettslag, sameie og næring" : "Privatbolig",
    byggnavn: state.byggnavn,
    tjeneste: serviceLabel(state.service),
    tilvalg: state.comboVindu ? "Utvendig vinduspuss (10 % rabatt ved samtidig fasadevask)" : "",
    tidspunkt: "",
    adresse: currentAddressLabel(),
  };
  Object.entries(values).forEach(([name, value]) => {
    const field = visible.elements.namedItem(name);
    if (field && "value" in field) field.value = value;
  });
  if (state.address) fillHiddenAddressFields(visible, state.address, state.footprint);
  else {
    const adresse = visible.elements.namedItem("adresse");
    if (adresse) adresse.value = currentAddressLabel();
  }
}

function norwegianMobile(value) {
  const digits = value.replace(/\D/g, "").replace(/^47/, "");
  return digits.length === 8;
}

function validEmail(value) {
  return /^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(value);
}

async function submitRequest(event) {
  event.preventDefault();
  const visible = formEl();
  const error = dialog().querySelector("[data-form-error]");
  const navn = visible.elements.namedItem("navn").value.trim();
  const mobil = visible.elements.namedItem("mobil").value.trim();
  const epost = visible.elements.namedItem("epost").value.trim();
  if (!navn) {
    error.textContent = "Fyll inn navn.";
    error.classList.remove("hidden");
    return;
  }
  if (!mobil && !epost) {
    error.textContent = "Oppgi telefon eller e-post.";
    error.classList.remove("hidden");
    return;
  }
  if (mobil && !norwegianMobile(mobil)) {
    error.textContent = "Telefonnummeret må ha 8 siffer.";
    error.classList.remove("hidden");
    return;
  }
  if (epost && !validEmail(epost)) {
    error.textContent = "Skriv en gyldig e-postadresse.";
    error.classList.remove("hidden");
    return;
  }
  error.classList.add("hidden");
  const submit = visible.querySelector('button[type="submit"]');
  if (submit) submit.disabled = true;
  await lookupFootprint();
  syncForms();

  const field = (name) => visible.elements.namedItem(name)?.value || "";
  const payload = {
    kundetype: state.kundetype,
    adresse: currentAddressLabel(),
    byggnavn: state.byggnavn,
    tjeneste: serviceLabel(state.service),
    tilvalg: state.comboVindu ? ["Utvendig vinduspuss (10 % rabatt ved samtidig fasadevask)"] : [],
    tidspunkt: "",
    navn,
    mobil,
    epost,
    kommentar: visible.elements.namedItem("kommentar").value.trim(),
    postnummer: field("postnummer"),
    poststed: field("poststed"),
    kommune: field("kommune"),
    kommunenummer: field("kommunenummer"),
    gnr: field("gnr"),
    bnr: field("bnr"),
    lat: field("lat"),
    lon: field("lon"),
    grunnflate_estimat: field("grunnflate_estimat"),
    nettsted: visible.elements.namedItem("nettsted")?.value || "",
  };

  try {
    const response = await fetch("/api/foresporsel", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload),
    });
    if (!response.ok) throw new Error("ikke lagret");
    const result = await response.json();
    if (!result?.ok) throw new Error("ikke lagret");
    showConfirmation(payload);
  } catch {
    error.textContent =
      "Forespørselen ble ikke lagret. Ring 55 59 05 55 eller skriv til post@fasaderen.no.";
    error.classList.remove("hidden");
  } finally {
    if (submit) submit.disabled = false;
  }
}

function showConfirmation(payload) {
  const root = dialog();
  root.querySelector("[data-flow]")?.classList.add("hidden");
  const box = root.querySelector("[data-confirm]");
  box?.classList.remove("hidden");
  const summary = root.querySelector("[data-confirm-summary]");
  if (summary) {
    const contact = [payload.mobil, payload.epost].filter(Boolean).join(" · ");
    summary.innerHTML = `
      <p><strong>Adresse:</strong> ${escapeHtml(payload.adresse)}</p>
      <p><strong>Tjeneste:</strong> ${escapeHtml(payload.tjeneste)}</p>
      ${payload.tilvalg?.length ? `<p><strong>Tilvalg:</strong> ${escapeHtml(payload.tilvalg.join(", "))}</p>` : ""}
      <p><strong>Kontakt:</strong> ${escapeHtml(contact)}</p>
      <p class="mt-3">Du får svar fra oss innen 1 virkedag, med neste steg: pris, spørsmål om underlag eller forslag til tidspunkt.</p>
    `;
  }
}

function escapeHtml(value) {
  return String(value)
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;")
    .replaceAll('"', "&quot;");
}

export function openBookingModal(options = {}) {
  state = {
    ...createState(),
    kundetype: options.kundetype || "privat",
    address: options.address || null,
    typedAddress: options.typedAddress || "",
    byggnavn: options.byggnavn || "",
    kontakt: options.kontakt || "",
    service: options.service || document.body.dataset.service || "generell",
  };
  const root = dialog();
  if (!root) return;
  const b2bName = root.querySelector("[data-modal-byggnavn]");
  const search = root.querySelector("[data-modal-address-search]");
  const contact = formEl()?.elements.namedItem("navn");
  const combo = root.querySelector("[data-combo-vindu]");
  if (b2bName) b2bName.value = state.byggnavn;
  if (search) search.value = state.typedAddress || state.address?.label || "";
  if (contact && state.kontakt && !contact.value) contact.value = state.kontakt;
  if (combo) combo.checked = false;
  state.comboVindu = false;
  setStep(1);
  renderStep1();
  if (state.address) syncForms();
  lookupFootprint().then(() => {
    if (state.address) syncForms();
  });
  root.showModal();
}

export function initBookingModal() {
  const root = dialog();
  if (!root) return;

  document.querySelectorAll("[data-open-booking]").forEach((btn) => {
    btn.addEventListener("click", () => {
      openBookingModal({
        service: btn.getAttribute("data-service") || document.body.dataset.service || "generell",
        kundetype:
          btn.getAttribute("data-kundetype") ||
          ((btn.getAttribute("data-service") || document.body.dataset.service) === "naeringsbygg" ? "naering" : "privat"),
      });
    });
  });

  root.querySelectorAll("[data-close-modal]").forEach((button) => {
    button.addEventListener("click", () => root.close());
  });
  root.querySelector("[data-change-address]")?.addEventListener("click", () => {
    root.close();
    document.querySelector("[data-address-input]")?.focus();
  });

  root.querySelectorAll("[data-kundetype]").forEach((btn) => {
    btn.addEventListener("click", () => {
      state.kundetype = btn.getAttribute("data-kundetype");
      renderStep1();
    });
  });

  root.querySelector("[data-service-select]")?.addEventListener("change", (event) => {
    state.service = event.target.value;
  });

  root.querySelector("[data-combo-vindu]")?.addEventListener("change", (event) => {
    state.comboVindu = event.target.checked;
  });

  root.querySelector("[data-modal-address-search]")?.addEventListener("change", async (event) => {
    const query = event.target.value.trim();
    state.typedAddress = query;
    if (query.length < 3) return;
    try {
      const items = await searchAddresses(query);
      if (items[0]) {
        state.address = items[0];
        state.typedAddress = items[0].label;
        renderStep1();
        syncForms();
        lookupFootprint().then(() => syncForms());
      }
    } catch {
      state.address = null;
      state.typedAddress = query;
    }
  });

  root.querySelector("[data-next]")?.addEventListener("click", () => {
    if (state.step !== 1) return;
    const typed = root.querySelector("[data-modal-address-search]")?.value.trim();
    if (typed) state.typedAddress = typed;
    const b2bName = root.querySelector("[data-modal-byggnavn]")?.value.trim();
    if (b2bName) state.byggnavn = b2bName;
    const service = root.querySelector("[data-service-select]")?.value;
    if (service) state.service = service;
    if (!state.address && !state.typedAddress && !state.byggnavn) {
      const error = root.querySelector("[data-step1-error]");
      error.textContent = "Velg eller skriv inn adresse eller byggnavn før du går videre.";
      error.classList.remove("hidden");
      return;
    }
    root.querySelector("[data-step1-error]")?.classList.add("hidden");
    setStep(2);
    syncForms();
  });

  root.querySelector("[data-back]")?.addEventListener("click", () => {
    if (state.step > 1) setStep(state.step - 1);
  });

  formEl()?.addEventListener("submit", submitRequest);
}
