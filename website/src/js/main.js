import "../css/main.css";
import { initBookingModal } from "./booking-modal.js";
import { initHeroSearch } from "./hero-search.js";
import { initBeforeAfterSlider } from "./before-after-slider.js";
import { initBestill } from "./bestill.js";

function initNav() {
  const toggle = document.querySelector("[data-nav-toggle]");
  const panel = document.querySelector("[data-nav-panel]");
  if (!toggle || !panel) return;
  const setOpen = (open) => {
    panel.classList.toggle("hidden", !open);
    toggle.setAttribute("aria-expanded", open ? "true" : "false");
  };
  toggle.addEventListener("click", () => {
    setOpen(panel.classList.contains("hidden"));
  });
  panel.querySelectorAll("a").forEach((link) => {
    link.addEventListener("click", () => setOpen(false));
  });
}

function initTjenesterMenu() {
  const menu = document.querySelector("[data-tjenester-menu]");
  if (!menu) return;
  document.addEventListener("click", (event) => {
    if (!menu.contains(event.target)) menu.removeAttribute("open");
  });
  document.addEventListener("keydown", (event) => {
    if (event.key === "Escape") menu.removeAttribute("open");
  });
}

function initYear() {
  document.querySelectorAll("[data-year]").forEach((el) => {
    el.textContent = String(new Date().getFullYear());
  });
}

function setAudience(id, showAll = false) {
  const root = document.querySelector("[data-audience-cards]");
  if (!root) return;
  root.querySelectorAll("[data-audience-tab]").forEach((tab) => {
    const active = tab.getAttribute("data-audience-tab") === id;
    tab.setAttribute("aria-selected", active ? "true" : "false");
    tab.classList.toggle("bg-forest", active);
    tab.classList.toggle("text-white", active);
    tab.classList.toggle("bg-paper", !active);
    tab.classList.toggle("text-forest", !active);
  });
  root.querySelectorAll(".audience-card").forEach((card) => {
    const audiences = (card.getAttribute("data-audiences") || "").split(/\s+/).filter(Boolean);
    const visible = showAll || audiences.includes(id);
    card.classList.toggle("is-hidden", !visible);
  });
  const more = root.querySelector("[data-show-all-services]");
  if (more) more.classList.toggle("hidden", showAll);
  root.dataset.audience = id;
  root.dataset.showAll = showAll ? "true" : "false";
}

function initAudienceCards() {
  const root = document.querySelector("[data-audience-cards]");
  if (!root) return;
  setAudience("privat");
  root.querySelectorAll("[data-audience-tab]").forEach((tab) => {
    tab.addEventListener("click", () => {
      setAudience(tab.getAttribute("data-audience-tab") || "privat");
    });
  });
  root.querySelector("[data-show-all-services]")?.addEventListener("click", () => {
    setAudience(root.dataset.audience || "privat", true);
  });
  document.addEventListener("fasaderen:audience", (event) => {
    setAudience(event.detail || "privat");
  });
}

function initComboHighlight() {
  const wrap = document.querySelector("[data-combo-wrap]");
  if (!wrap) return;
  const service = document.body.dataset.service;
  wrap.classList.toggle("is-featured", service === "fasadevask" || service === "vinduspuss");
}

const HERO_POSTER = "/hero-poster.jpg";
const HERO_VIDEO_MP4 = "/hero-bergen.mp4";
const HERO_VIDEO_MP4_DESKTOP = "/hero-bergen.mp4";

function initHeroVideo() {
  const root = document.querySelector("[data-hero-video]");
  if (!root) return;
  const video = root.querySelector("[data-hero-video-el]");
  if (!video) return;

  video.poster = HERO_POSTER;
  const sources = video.querySelectorAll("source");
  if (sources.length >= 2) {
    sources[0].src = HERO_VIDEO_MP4;
    sources[0].media = "(max-width: 767px)";
    sources[1].src = HERO_VIDEO_MP4_DESKTOP;
  } else if (!sources.length) {
    const mobile = document.createElement("source");
    mobile.src = HERO_VIDEO_MP4;
    mobile.type = "video/mp4";
    mobile.media = "(max-width: 767px)";
    const desktop = document.createElement("source");
    desktop.src = HERO_VIDEO_MP4_DESKTOP;
    desktop.type = "video/mp4";
    video.append(mobile, desktop);
  }

  const reduceMotion = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  if (reduceMotion) {
    video.removeAttribute("autoplay");
    video.pause();
    return;
  }

  video.muted = true;
  video.defaultMuted = true;
  video.autoplay = true;
  video.load();
  const playAttempt = video.play();
  if (playAttempt && typeof playAttempt.catch === "function") {
    playAttempt.catch(() => {});
  }
}

function initHomeMobileBar() {
  if (!document.body.classList.contains("page-home")) return;
  const bar = document.querySelector(".mobile-bar");
  const hero = document.querySelector("[data-hero-video]");
  if (!bar || !hero) return;
  bar.classList.add("mobile-bar-home");
  const sync = (heroVisible) => {
    bar.classList.toggle("is-concealed", heroVisible);
  };
  const observer = new IntersectionObserver(
    ([entry]) => {
      sync(Boolean(entry?.isIntersecting));
    },
    { threshold: 0 },
  );
  observer.observe(hero);
  sync(hero.getBoundingClientRect().bottom > 0 && hero.getBoundingClientRect().top < window.innerHeight);
}

function initMediaVideos() {
  const reduceMotion = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  document.querySelectorAll("[data-video-card]").forEach((card) => {
    const video = card.querySelector("video");
    const toggle = card.querySelector("[data-video-toggle]");
    if (!video || !toggle) return;
    video.removeAttribute("controls");
    video.controls = false;
    if (reduceMotion) {
      video.autoplay = false;
      video.loop = false;
      video.removeAttribute("autoplay");
      video.removeAttribute("loop");
      video.pause();
    }
    const sync = () => {
      const playing = !video.paused;
      toggle.textContent = playing ? "Pause" : "Spill av";
      toggle.setAttribute("aria-pressed", playing ? "true" : "false");
    };
    toggle.addEventListener("click", () => {
      if (video.paused) {
        video.play().catch(() => {});
      } else {
        video.pause();
      }
    });
    video.addEventListener("play", sync);
    video.addEventListener("pause", sync);
    sync();
  });
}

function initSegments() {
  document.querySelectorAll("[data-segment]").forEach((root) => {
    const tabs = root.querySelectorAll("[data-segment-tab]");
    const panels = root.querySelectorAll("[data-segment-panel]");
    tabs.forEach((tab) => {
      tab.addEventListener("click", () => {
        const id = tab.getAttribute("data-segment-tab");
        tabs.forEach((item) => {
          const active = item === tab;
          item.setAttribute("aria-selected", active ? "true" : "false");
          item.classList.toggle("bg-forest", active);
          item.classList.toggle("text-white", active);
          item.classList.toggle("bg-white", !active);
          item.classList.toggle("text-forest", !active);
        });
        panels.forEach((panel) => {
          panel.classList.toggle("hidden", panel.getAttribute("data-segment-panel") !== id);
        });
      });
    });
  });
}

initNav();
initTjenesterMenu();
initYear();
initBookingModal();
initHeroSearch();
initHeroVideo();
initHomeMobileBar();
initBeforeAfterSlider();
initMediaVideos();
initAudienceCards();
initComboHighlight();
initSegments();
initBestill();
