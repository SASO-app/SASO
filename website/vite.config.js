import { defineConfig } from "vite";
import tailwindcss from "@tailwindcss/vite";
import { resolve, dirname } from "node:path";
import { fileURLToPath } from "node:url";

const __dirname = dirname(fileURLToPath(import.meta.url));

const pages = [
  "index",
  "taksjekk",
  "takrennerens",
  "fasadevask",
  "takfornying",
  "pipe-og-taksikring",
  "borettslag-og-sameie",
  "naeringsbygg",
  "vinduspuss",
  "impregnering",
  "vedlikeholdsavtaler",
  "gardsplass-mur-og-stein",
  "fasademaling",
  "om-oss",
  "kjemi-og-teknologi",
  "personvern",
  "bestill",
];

const pretty = {
  "/taksjekk": "/taksjekk.html",
  "/takrennerens": "/takrennerens.html",
  "/fasadevask": "/fasadevask.html",
  "/takfornying": "/takfornying.html",
  "/pipe-og-taksikring": "/pipe-og-taksikring.html",
  "/borettslag-og-sameie": "/borettslag-og-sameie.html",
  "/naeringsbygg": "/naeringsbygg.html",
  "/vinduspuss": "/vinduspuss.html",
  "/impregnering": "/impregnering.html",
  "/vedlikeholdsavtaler": "/vedlikeholdsavtaler.html",
  "/gardsplass-mur-og-stein": "/gardsplass-mur-og-stein.html",
  "/fasademaling": "/fasademaling.html",
  "/om-oss": "/om-oss.html",
  "/kjemi-og-teknologi": "/kjemi-og-teknologi.html",
  "/takvask": "/taksjekk.html",
  "/kjemisk-takbehandling": "/taksjekk.html",
  "/personvern": "/personvern.html",
  "/bestill": "/bestill.html",
};

function prettyUrls() {
  const rewrite = (req, _res, next) => {
    const url = req.url || "";
    const path = url.split("?")[0];
    const trimmed = path.length > 1 ? path.replace(/\/+$/, "") : path;
    if (trimmed === "/borettslag-og-naering") {
      const query = url.includes("?") ? url.slice(url.indexOf("?")) : "";
      _res.writeHead(301, { Location: `/borettslag-og-sameie${query}` });
      _res.end();
      return;
    }
    if (pretty[trimmed]) {
      req.url = pretty[trimmed] + (url.includes("?") ? url.slice(url.indexOf("?")) : "");
    }
    next();
  };
  return {
    name: "pretty-urls",
    configureServer(server) {
      server.middlewares.use(rewrite);
    },
    configurePreviewServer(server) {
      server.middlewares.use(rewrite);
    },
  };
}

export default defineConfig({
  plugins: [tailwindcss(), prettyUrls()],
  build: {
    rollupOptions: {
      input: Object.fromEntries(
        pages.map((page) => [
          page,
          resolve(__dirname, page === "index" ? "index.html" : `${page}.html`),
        ]),
      ),
    },
  },
  server: {
    host: "0.0.0.0",
    port: 4173,
  },
  preview: {
    host: "0.0.0.0",
    port: 4173,
  },
});
