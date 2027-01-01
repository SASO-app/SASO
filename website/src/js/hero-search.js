import { coverageMessage, fillHiddenAddressFields, reverseGeocode, searchAddresses } from "./kartverket.js";
import { openBookingModal } from "./booking-modal.js";

function setStatus(el, text, ok) {
  if (!el) return;
  el.textContent = text;
  el.classList.toggle("hidden", !text);
  el.classList.toggle("text-teal-dark", Boolean(ok));
  el.classList.toggle("text-amber-800", ok === false);
  el.classList.toggle("text-ink", ok == null);
}

export function initHeroSearch() {
  const root = document.querySelector("[data-hero-search]");
  if (!root) return;

  const tabs = root.querySelectorAll("[data-hero-tab]");
  const panels = root.querySelectorAll("[data-hero-panel]");
  const input = root.querySelector("[data-address-input]");
  const list = root.querySelector("[data-address-suggest]");
  const status = root.querySelector("[data-address-status]");
  const gpsBtn = root.querySelector("[data-use-position]");
  const privateCta = root.querySelector("[data-private-cta]");

  let selected = null;
  let debounce = 0;

  function activeB2bRoot() {
    return root.querySelector("[data-hero-panel]:not(.hidden)") || root;
  }

  function syncHeroVisual(id) {
    const fade = document.querySelector("[data-hero-fade]");
    if (!fade) return;
    fade.querySelectorAll("[data-hero-layer]").forEach((layer) => {
      const active = layer.getAttribute("data-hero-layer") === id;
      layer.classList.toggle("is-active", active);
      const img = layer.querySelector("img");
      if (img && active) img.alt = layer.getAttribute("data-hero-alt") || img.alt;
    });
    const caption = fade.querySelector("[data-hero-caption-text]");
    const activeLayer = fade.querySelector(`[data-hero-layer="${id}"]`);
    if (caption && activeLayer) {
      caption.textContent = activeLayer.getAttribute("data-hero-caption") || caption.textContent;
    }
  }

  tabs.forEach((tab) => {
    tab.addEventListener("click", () => {
      const id = tab.getAttribute("data-hero-tab");
      tabs.forEach((item) => {
        const active = item === tab;
        item.setAttribute("aria-selected", active ? "true" : "false");
        item.classList.toggle("bg-forest", active);
        item.classList.toggle("text-white", active);
        item.classList.toggle("bg-white", !active);
        item.classList.toggle("text-forest", !active);
      });
      panels.forEach((panel) => {
        panel.classList.toggle("hidden", panel.getAttribute("data-hero-panel") !== id);
      });
      syncHeroVisual(id);
      document.dispatchEvent(new CustomEvent("fasaderen:audience", { detail: id }));
    });
  });

  function choose(address) {
    selected = address;
    if (input) input.value = address.label;
    if (list) {
      list.innerHTML = "";
      list.classList.add("hidden");
    }
    const coverage = coverageMessage(address);
    setStatus(status, coverage.text, coverage.ok);
    const visible = document.getElementById("booking-form");
    fillHiddenAddressFields(visible, address);
  }

  function renderSuggestions(items) {
    if (!list) return;
    list.innerHTML = "";
    if (!items.length) {
      list.classList.add("hidden");
      return;
    }
    items.forEach((item) => {
      const button = document.createElement("button");
      button.type = "button";
      button.className =
        "block w-full px-4 py-3 text-left text-sm text-ink hover:bg-mint focus:bg-mint";
      button.textContent = item.label;
      button.addEventListener("click", () => choose(item));
      list.appendChild(button);
    });
    list.classList.remove("hidden");
  }

  input?.addEventListener("input", () => {
    selected = null;
    setStatus(status, "", null);
    window.clearTimeout(debounce);
    debounce = window.setTimeout(async () => {
      try {
        const items = await searchAddresses(input.value);
        renderSuggestions(items);
        if (!items.length && input.value.trim().length >= 3) {
          setStatus(status, "Ingen treff. Prøv gate og husnummer, eller gå videre med adressen du skrev.", false);
        }
      } catch {
        setStatus(status, "Adressesøket er midlertidig utilgjengelig. Skriv adressen og gå videre.", false);
      }
    }, 220);
  });

  input?.addEventListener("keydown", (event) => {
    if (event.key === "Escape" && list) list.classList.add("hidden");
  });

  document.addEventListener("click", (event) => {
    if (!root.contains(event.target) && list) list.classList.add("hidden");
  });

  gpsBtn?.addEventListener("click", () => {
    if (!navigator.geolocation) {
      setStatus(status, "Nettleseren støtter ikke posisjon. Søk opp adressen i stedet.", false);
      return;
    }
    setStatus(status, "Henter posisjon etter ditt samtykke …", null);
    navigator.geolocation.getCurrentPosition(
      async (position) => {
        try {
          const address = await reverseGeocode(position.coords.latitude, position.coords.longitude);
          if (!address) {
            setStatus(status, "Fant ingen adresse innen 100 meter. Søk opp adressen manuelt.", false);
            return;
          }
          choose(address);
        } catch {
          setStatus(status, "Klarte ikke å slå opp adressen. Prøv søkefeltet.", false);
        }
      },
      () => {
        setStatus(status, "Posisjon ble ikke delt. Du kan søke opp adressen i stedet.", false);
      },
      { enableHighAccuracy: true, timeout: 10000, maximumAge: 0 },
    );
  });

  privateCta?.addEventListener("click", async () => {
    if (!selected && input?.value.trim().length >= 3) {
      try {
        const items = await searchAddresses(input.value);
        if (items[0]) choose(items[0]);
      } catch {
        // Modal can still open with typed address.
      }
    }
    openBookingModal({
      kundetype: "privat",
      address: selected,
      typedAddress: input?.value.trim() || "",
      service: root.getAttribute("data-default-service") || "generell",
    });
  });

  root.querySelectorAll("[data-b2b-cta]").forEach((button) => {
    button.addEventListener("click", () => {
      const panel = activeB2bRoot();
      const b2bAddress = panel.querySelector("[data-b2b-address]");
      const name = panel.querySelector("[data-b2b-name]");
      const contact = panel.querySelector("[data-b2b-contact]");
      openBookingModal({
        kundetype: "naering",
        byggnavn: name?.value.trim() || "",
        typedAddress: b2bAddress?.value.trim() || "",
        kontakt: contact?.value.trim() || "",
        service: "borettslag",
      });
    });
  });

  function aktivKundetype() {
    const aktiv = root.querySelector("[data-hero-tab][aria-selected='true']")?.getAttribute("data-hero-tab");
    if (aktiv === "naering") return "naering";
    if (aktiv === "sameie") return "borettslag";
    return "privat";
  }

  function lagreHandoff(persist) {
    const kundetype = aktivKundetype();
    const panel = activeB2bRoot();
    const b2bAddress = panel.querySelector("[data-b2b-address]")?.value.trim() || "";
    const byggnavn = panel.querySelector("[data-b2b-name]")?.value.trim() || "";
    const kontakt = panel.querySelector("[data-b2b-contact]")?.value.trim() || "";
    const privat = kundetype === "privat";
    const adresse = privat ? selected?.label || input?.value.trim() || "" : b2bAddress;
    const payload = {
      kundetype,
      adresse,
      address: privat ? selected : null,
      byggnavn: privat ? "" : byggnavn,
      navn: privat ? "" : kontakt,
    };
    if (persist) sessionStorage.setItem("fasaderen_bestill_handoff", JSON.stringify(payload));
    const params = new URLSearchParams();
    if (kundetype !== "privat") params.set("kundetype", kundetype);
    if (adresse) params.set("adresse", adresse);
    return params.toString() ? `/bestill?${params.toString()}` : "/bestill";
  }

  document.querySelectorAll('a[href="/bestill"], a[data-bestill-handoff]').forEach((link) => {
    link.addEventListener("click", (event) => {
      const modified = event.metaKey || event.ctrlKey || event.shiftKey || event.altKey || event.button !== 0;
      const href = lagreHandoff(!modified);
      link.setAttribute("href", href);
      if (modified) return;
      if (href !== "/bestill") {
        event.preventDefault();
        window.location.href = href;
      }
    });
  });
}
