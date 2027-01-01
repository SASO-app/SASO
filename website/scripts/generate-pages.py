#!/usr/bin/env python3
"""Generate the Fasaderen pages with shared chrome, forms and schema."""

from __future__ import annotations

import json
import re
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SITE = "https://www.fasaderen.no"
GOOGLE = (
    "https://www.google.com/maps/search/?api=1&query="
    "Fasaderen%20AS%20Valavegen%2050%205355%20Knarrevik"
)
GOOGLE_REVIEWS_URL = "https://www.google.com/search?q=Fasaderen+AS&hl=no"
TEAM_IMAGE_DIR = ROOT / "public" / "images" / "team"
PRICE_NOTE = (
    "Endelig fastpris gis i skriftlig tilbud etter oppmåling og vurdering av "
    "tilkomst, høyde og underlag. Lift, stillas, reise og kommunale løyver "
    "prises alltid som egne, synlige linjer."
)
DURATION_NOTE = "Ny vekst kommer etter hvert. Vi kan ikke love hvor lenge resultatet varer."
OMGIVELSER_VERN = (
    "Takrenner, nedløp, beslag, glass, fasade og vegetasjon fuktes, beskyttes ved behov "
    "og skylles, og avrenningen behandles med nøytraliserende middel."
)
PAKKE_METODE = (
    "Takflatene behandles med kjemisk takbehandling mot alger, lav og mose, og midlet blir liggende og virke på taket. "
    "Når mosen er borte, kommer vi tilbake, spyler taket lett og påfører fargeløs, vannavvisende impregnering når steinen er helt tørr. "
    "Ved mye mose kan det trengs en ekstra punktbehandling før taket kan impregneres."
)
PAKKE_VARIGHET = ' <a class="underline" href="/kjemi-og-teknologi#varighet">Les mer om varighet.</a>'
PAKKE_FAKTURA = "Pakken faktureres i to deler: kjemisk takbehandling etter besøk 1 og impregnering etter besøk 2. En eventuell punktbehandling faktureres når den er utført."
PAKKE_TAK_KR = 125
PAKKE_AVSPYLING_KR = 35
PAKKE_IMPREGNERING_KR = 60
PAKKE_VERDI_KR = PAKKE_TAK_KR + PAKKE_AVSPYLING_KR + PAKKE_IMPREGNERING_KR
PAKKE_VERDI_SETNING = (
    f"{PAKKE_TAK_KR} + {PAKKE_AVSPYLING_KR} + {PAKKE_IMPREGNERING_KR} = {PAKKE_VERDI_KR} kr/m² verdi før pakkepris."
)
HOYTRYKK_TAK_TEKST = (
    "Høytrykksvask av tak uten å påføre etterbehandling er skadelig og uansvarlig. "
    "Ber du om høytrykksvask, vurderer vi først takets tilstand nøye før vi begynner. "
    "Noen tak er rett og slett for porøse og slitte til å tåle det."
)
# Beholdt for senere innsetting når foto finnes:
# <section class="bg-white py-16">
#   <div class="mx-auto max-w-3xl px-4">
#     <h2 class="font-display text-3xl text-forest">Før og etter takfornying</h2>
#     <div class="mt-8">
#       {photo_need(frame="media-landscape")}
#     </div>
#   </div>
# </section>
PUNKT_LINJE = "Ved kraftig begroing: runde 2 som punktbehandling til halv pris av første kjemiske behandling – 62,50 kr/m² inkl. mva, minimum 7 500 kr inkl. mva."
ASSESS_NOTE = (
    "Vurderingen er en visuell vurdering av overflate, begroing og metodevalg. "
    "Trenger du en teknisk takst av konstruksjonen, anbefaler vi en uavhengig takstmann."
)
SVAR_TEKST = "Du får svar fra oss innen 1 virkedag, med neste steg: pris, spørsmål om underlag eller forslag til tidspunkt."
TRYGGHET_TEKST = "Vi tar hensyn til huset, hagen og naboene. Vi forvanner bedene. Vi dekker til, skyller grundig og nøytraliserer avrenningen for å skåne planter, renner og glass. Arbeidet dokumenteres med foto før og etter, og er vi usikre på underlaget, legger vi et prøvefelt før vi starter."
KOSTNADSFRI_TEKST = "Dronekontroll og Årlig Takvakt er egne, betalte tjenester."
HERO_POSTER = "/hero-poster.jpg"
HERO_VIDEO_MP4 = "/hero-bergen.mp4"
HERO_VIDEO_MP4_DESKTOP = "/hero-bergen.mp4"
AERLIG_SVAR = "Usikker på hva taket eller fasaden tåler? Ring oss på 55 59 05 55 for et ærlig svar – helt uten salgspress."
TILSTAND_FELLES = "4 900 kr inkl. mva (3 920 kr eks. mva for næring)"
TILSTAND_NAERING = "3 920 kr eks. mva (4 900 kr inkl. mva)"
NAERING_FASADE_TEKST = "For næring under ca. 300 m² fasadevask beregnes ikke automatisk pris her – vi gjør en digital vurdering og sender deg fastpris."
PRICE_LINE = (
    "Prises etter digital vurdering eller befaring. Alle priser til privat og "
    "borettslag oppgis inkl. mva i vurderingen."
)
LIFT_FASADE = "Lift: 3 000 kr/døgn inkl. mva. Lift rabatteres ikke."
LIFT_VINDU = "Lift: 2 000 kr/døgn inkl. mva når vinduspuss er eneste tjeneste, ellers 3 000 kr/døgn inkl. mva. Lift rabatteres ikke."
LOCAL_AREA = "Bergen, Askøy, Sotra, Øygarden, Bjørnafjorden og Alver"
AREAS = ["Bergen", "Askøy", "Sotra", "Øygarden", "Bjørnafjorden", "Alver"]
PRIVACY_FAQS = [
    (
        "Hvilke opplysninger bruker dere når jeg sender en forespørsel eller bestilling?",
        "Vi behandler navn, telefonnummer og e-post, adresse, kundetype, valgte tjenester og eventuell kommentar. Ved bestilling lagrer vi også spesifiserte prislinjer, estimert totalsum inkl. mva, eventuell årsavtalesum og prisversjon. Hvis du har søkt opp en adresse, kan vi også lagre postnummer, poststed, kommune, gårds- og bruksnummer og koordinater.",
    ),
    (
        "Når hentes posisjonen min?",
        "Posisjon hentes bare hvis du trykker «Bruk min posisjon» og godtar nettleserens eget spørsmål. Adressesøk sendes til Kartverkets åpne tjeneste. OpenStreetMap og Overpass mottar koordinater ved frivillig grunnflateestimat.",
    ),
    (
        "Hvor lenge lagres henvendelsen?",
        "Henvendelser som ikke blir til avtale, slettes senest 24 måneder etter at de ble mottatt. Blir henvendelsen til avtale, lagres nødvendige opplysninger i 5 år etter utløpet av regnskapsåret.",
    ),
    (
        "Hvordan ber jeg om innsyn eller sletting?",
        "Kontakt Fasaderen AS på post@fasaderen.no. Du kan be om innsyn, retting, sletting, begrensning og dataportabilitet, og du kan klage til Datatilsynet.",
    ),
]
INDEX_FAQS = [
    (
        "Hvilke områder dekker dere?",
        f"Vi tar oppdrag i {LOCAL_AREA}. Før metodevalg gjør vi en tilstandsvurdering av underlag og begroing.",
    ),
    (
        "Hva koster fasadevask og takvask?",
        "Fasadevask koster fra 49 kr/m² inkl. mva, med minstepris 5 000 kr inkl. mva. Kjemisk takbehandling, som mange søker som takvask eller mosefjerning, koster fra 125 kr/m² inkl. mva.",
    ),
    (
        "Hva er forskjellen på takvask og kjemisk takbehandling?",
        "Kjemisk takbehandling blir liggende på taksteinen for å virke mot alger, lav og mose, og skylles ikke av. Takrenner, nedløp, beslag, glass, fasade og vegetasjon fuktes, skylles og beskyttes med nøytraliserende kjemi under arbeidet.",
    ),
    (
        "Er takfornying det samme som omtekking?",
        "Nei. Hos Fasaderen er takfornying vask og overflatebehandling av eksisterende takstein, ikke omtekking. Når taket er rent og helt tørt, påføres to strøk Gjøco Taksteinolje. Takfornying med Gjøco Taksteinolje er Premium Care. Fra 550 kr/m² inkl. mva.",
    ),
    (
        "Får jeg dokumentasjon etter arbeidet?",
        "Tilstanden dokumenteres med foto før og etter. Omfanget av skriftlig rapport avtales per oppdrag. Vi vurderer overflaten på bygget ditt for å velge riktig metode: underlaget og begroingen. Vurderingen er en visuell vurdering av overflate, begroing og metodevalg. Trenger du en teknisk takst av konstruksjonen, anbefaler vi en uavhengig takstmann.",
    ),
]

ICON_PATH = (
    "M 314.38,341.33 L 314.38,396.62 L 320.88,396.62 L 320.88,350.66 L 333.75,355.64 "
    "L 333.75,396.62 L 340.00,396.62 L 340.00,357.94 L 347.75,360.94 L 347.75,396.59 "
    "L 354.12,396.65 L 354.12,356.43 Z M 221.00,298.13 L 221.00,396.62 L 270.75,396.62 "
    "L 270.75,279.59 L 267.52,276.89 Z M 301.41,214.42 L 221.00,250.17 L 221.00,288.07 "
    "L 266.12,267.02 L 280.00,276.97 L 280.00,396.62 L 305.87,396.62 L 305.10,317.39 "
    "L 364.00,341.36 L 364.00,396.62 L 370.52,396.62 L 370.49,337.00 L 355.12,330.74 "
    "L 355.12,279.85 L 337.00,271.07 L 337.00,236.99 Z M 348.88,284.02 L 348.88,313.63 "
    "L 321.50,299.35 L 321.50,270.74 Z M 304.65,224.07 L 330.54,240.57 L 330.48,267.89 "
    "L 315.00,260.39 L 315.00,304.53 L 348.88,320.10 L 348.88,328.19 L 305.03,310.37 Z "
    "M 297.97,223.03 L 299.33,390.12 L 286.50,390.12 L 286.50,273.65 L 266.82,259.53 "
    "L 227.50,277.88 L 227.50,254.36 Z"
)

SERVICE_GROUPS = [
    (
        "Tak og beslag",
        [
            ("/taksjekk", "Tilstandskontroll Tak og kjemisk takbehandling", "Dronekontroll, trafikklysrapport og behandling mot mose"),
            ("/takfornying", "Takfornying", "Forsegling og fargemettelse av eldre takstein"),
            ("/takrennerens", "Takrennerens og nedløp", "Sikrer fri avrenning og hindrer fuktskader"),
            ("/pipe-og-taksikring", "Pipe og taksikring", "Snøfangere, takstiger og beslagskontroll"),
        ],
    ),
    (
        "Fasade og glass",
        [
            ("/fasadevask", "Fasadevask", "Tilpasset puss, treverk, betong og plater"),
            ("/vinduspuss", "Vinduspuss uten høydebegrensninger", "Rentvann opptil 21 m, lift og tilkomstteknikk"),
            ("/fasademaling", "Fasademaling", "Forarbeid og maling av tre- og murfasader"),
        ],
    ),
    (
        "Stein, mur og beskyttelse",
        [
            ("/impregnering", "Impregnering", "Vannavvisende nanobeskyttelse av mineralske flater"),
            ("/gardsplass-mur-og-stein", "Gårdsplass, mur og belegningsstein", "Fjerning av begroing og stabilisering av uteområder"),
        ],
    ),
]

SERVICE_CARDS = [
    ("/taksjekk", "Kjemisk takbehandling og taksjekk", "Nøytraliserer mose og alger uten mekanisk slitasje. Fra 125 kr/m² inkl. mva.", ("privat", "sameie", "naering")),
    ("/taksjekk", "Tilstandskontroll Tak (Drone)", "Tidsstemplet trafikklysrapport og dronebilder. Fra 990 kr inkl. mva ved samkjøring i bydelen.", ("privat", "sameie", "naering")),
    ("/takfornying", "Takfornying", "Premium Care med Gjøco Taksteinolje. Forsegling og fargemettelse av eldre takstein. Fra 550 kr/m² inkl. mva.", ("privat", "sameie")),
    ("/takrennerens", "Takrennerens og nedløp", "Sikrer fri avrenning og hindrer fuktskader. Fra 50 kr/lm inkl. mva (min. 2 500 kr inkl. mva)", ("privat", "sameie", "naering")),
    ("/pipe-og-taksikring", "Pipe og taksikring", "Snøfangere, takstiger og beslagskontroll.", ("privat", "sameie", "naering")),
    ("/fasadevask", "Fasadevask", "Tilpasset puss, treverk, betong og plater. Fra 49 kr/m² inkl. mva (min. 5 000 kr inkl. mva).", ("privat", "sameie", "naering")),
    ("/vinduspuss", "Vinduspuss uten høydebegrensninger", "Rentvann opptil 21 m, lift og tilkomstteknikk. Fra 70 kr/vindu inkl. mva (min. 1 900 kr inkl. mva)", ("privat", "sameie", "naering")),
    ("/fasademaling", "Fasademaling", "Forarbeid og maling av tre- og murfasader.", ("privat",)),
    ("/impregnering", "Impregnering", "Vannavvisende nanobeskyttelse av mineralske flater.", ("privat", "sameie", "naering")),
    ("/gardsplass-mur-og-stein", "Gårdsplass, mur og belegningsstein", "Fjerning av begroing og stabilisering av uteområder.", ("privat",)),
    ("/borettslag-og-sameie", "Borettslag og sameie", "Styregrunnlag, priser inkl. mva og planlagt takoppfølging.", ("sameie",)),
    ("/naeringsbygg", "Næringsbygg", "Portefølje, drift rundt leietakere og priser eks. mva.", ("naering",)),
    ("/vedlikeholdsavtaler", "Vedlikeholdsavtaler", "Planlagte intervaller og fotodokumentasjon for styre og forvalter.", ("sameie",)),
]

REVIEWS = [
    {
        "name": "Marita Morlandstø",
        "initials": "M",
        "quote": "Fantastisk flinke og hyggelige folk! Rask svar på henvendelse, gjorde jobben prikkfritt, og til god pris. Anbefales på det sterkeste.",
    },
    {
        "name": "Alexander Stadheim",
        "initials": "A",
        "quote": "Kjempebra resultat! De er virkelig på tilbudssiden og leverer en kjempe service. Fikk også tips og råd om hvordan man tar godt vare på taket sitt – veldig lærerik prosess!",
    },
    {
        "name": "Kjell-Frode Sivertsen",
        "initials": "K",
        "quote": "Fantastisk bra! Bestilte mosefjerning på tak, og leveransen ble langt bedre enn forventet. Etter behandling av taket tok de en full fasadevask av huset – alt gjort veldig nøye og profesjonelt.",
    },
    {
        "name": "Nina Elisabeth Skår",
        "initials": "N",
        "quote": "Har fått utført takrens og fasadevask. Kjempefornøyd, og anbefales på det sterkeste – huset mitt ser nymalt ut.",
    },
]

TEAM_GROUPS = [
    ("drift", "Teamet som utfører jobben"),
    ("ledelse", "Bak kulissene"),
]

TEAM_MEMBERS = [
    {
        "id": "benjamin-sellevold",
        "name": "Benjamin Sellevold",
        "role": "Driftssjef",
        "group": "drift",
        "image": "benjamin-sellevold.jpg",
        "image_position": "50% 0%",
        "alt": "Benjamin Sellevold, driftssjef",
        "initials": "BS",
        "width": 1392,
        "height": 1855,
    },
    {
        "id": "therese",
        "name": "Therese",
        "role": "Driftsoperatør",
        "group": "drift",
        "image": "therese.jpg",
        "image_position": "28% 0%",
        "alt": "Therese, driftsoperatør",
        "initials": "T",
        "width": 819,
        "height": 462,
    },
    {
        "id": "pal-kristian",
        "name": "Pål Kristian",
        "role": "Salgsleder",
        "group": "drift",
        "image": "pal-kristian.jpg",
        "image_position": "50% 0%",
        "alt": "Pål Kristian, salgsleder",
        "initials": "PK",
        "width": 744,
        "height": 339,
    },
    {
        "id": "eivind",
        "name": "Eivind",
        "role": "Driftsoperatør",
        "group": "drift",
        "image": "eivind.jpg",
        "image_position": "88% 0%",
        "alt": "Eivind, driftsoperatør",
        "initials": "E",
        "width": 818,
        "height": 462,
    },
    {
        "id": "martin",
        "name": "Martin",
        "role": "Driftsoperatør",
        "group": "drift",
        "image": "martin.jpg",
        "image_position": "88% 70%",
        "alt": "Martin, driftsoperatør",
        "initials": "M",
        "width": 819,
        "height": 445,
    },
    {
        "id": "sander-solberg",
        "name": "Sander Solberg",
        "role": "Daglig leder",
        "group": "ledelse",
        "image": "sander-solberg.jpg",
        "image_position": "50% 0%",
        "alt": "Sander Solberg, daglig leder",
        "initials": "SS",
        "width": 819,
        "height": 441,
    },
    {
        "id": "marita-k-bauge",
        "name": "Marita K. Bauge",
        "role": "Markedssjef",
        "group": "ledelse",
        "image": "marita-k-bauge.jpg",
        "image_position": "50% 0%",
        "alt": "Marita K. Bauge, markedssjef",
        "initials": "MB",
        "width": 819,
        "height": 447,
    },
    {
        "id": "kristina-bauge",
        "name": "Kristina Bauge",
        "role": "Rig-koordinator",
        "group": "ledelse",
        "image": "kristina-bauge.jpg",
        "image_position": "50% 0%",
        "alt": "Kristina Bauge, rig-koordinator",
        "initials": "KB",
        "width": 819,
        "height": 441,
    },
]


def booking_dialog() -> str:
    return f"""
  <dialog id="booking-dialog" class="w-[min(640px,calc(100%-1.5rem))] rounded-2xl p-0 text-ink shadow-2xl">
    <div class="flex items-center justify-between border-b border-slate-200 px-5 py-4">
      <div>
        <p class="text-xs font-semibold uppercase tracking-[0.18em] text-teal-dark">Vurdering av adressen din</p>
        <h2 class="font-display text-2xl text-forest">Kostnadsfri vurdering</h2>
      </div>
      <button type="button" data-close-modal class="rounded-full px-3 py-1 text-2xl leading-none text-forest" aria-label="Lukk">×</button>
    </div>
    <div data-flow class="px-5 py-5">
      <p class="mb-4 text-sm leading-6">Send oss adressen og fortell om det gjelder tak, fasade eller uteområde. Vi velger metode ut fra underlag, fukt og begroing.</p>
      <ol class="mb-5 flex gap-2" aria-label="Steg">
        <li data-step-dot="1" class="step-dot flex h-8 w-8 items-center justify-center rounded-full bg-slate-200 text-sm font-bold">1</li>
        <li data-step-dot="2" class="step-dot flex h-8 w-8 items-center justify-center rounded-full bg-slate-200 text-sm font-bold">2</li>
      </ol>
      <section data-step="1">
        <h3 class="text-lg font-semibold text-forest">Adresse, byggtype og tjeneste</h3>
        <div class="mt-3 rounded-xl bg-mint p-4">
          <p class="flex items-start gap-2 text-sm"><img src="/images/fasaderen-hake.svg" alt="" class="mt-0.5 h-5 w-5" /><span data-confirmed-address>Adresse ikke valgt ennå</span></p>
          <p data-modal-coverage class="mt-2 hidden text-sm text-teal-dark"></p>
          <button type="button" data-change-address class="mt-3 text-sm font-semibold text-teal-dark underline">Endre adresse</button>
        </div>
        <label class="mt-4 block text-sm font-semibold">Søk eller skriv adresse
          <input data-modal-address-search type="text" class="mt-1 w-full rounded-xl border border-slate-300 px-3 py-3" placeholder="F.eks. Valavegen 50, Knarrevik" />
        </label>
        <div class="mt-4 grid grid-cols-2 gap-2">
          <button type="button" data-kundetype="privat" class="rounded-xl border border-slate-200 px-3 py-3 text-sm font-semibold">Privatbolig</button>
          <button type="button" data-kundetype="naering" class="rounded-xl border border-slate-200 px-3 py-3 text-sm font-semibold">Borettslag, sameie & næring</button>
        </div>
        <div data-b2b-fields class="mt-3 hidden">
          <label class="block text-sm font-semibold">Borettslag, sameie eller byggnavn
            <input data-modal-byggnavn type="text" class="mt-1 w-full rounded-xl border border-slate-300 px-3 py-3" />
          </label>
        </div>
        <p data-modal-naering-pris class="mt-3 hidden text-sm leading-6">Fasadevask næring: fra 40 kr/m² eks. mva, minstepris 4 000 kr eks. mva.</p>
        <label class="mt-4 block text-sm font-semibold">Ønsket tjeneste
          <select data-service-select class="mt-1 w-full rounded-xl border border-slate-300 bg-white px-3 py-3">
            <option value="generell">Utvendig vedlikehold</option>
            <option value="fasadevask">Fasadevask</option>
            <option value="taksjekk">Takbehandling</option>
            <option value="takfornying">Takfornying</option>
            <option value="takrennerens">Takrennerens</option>
            <option value="vinduspuss">Vinduspuss</option>
            <option value="impregnering">Impregnering</option>
            <option value="vedlikeholdsavtaler">Vedlikeholdsavtaler</option>
            <option value="gardsplass">Gårdsplass, mur og stein</option>
            <option value="fasademaling">Fasademaling</option>
            <option value="pipe">Pipe og taksikring</option>
            <option value="borettslag">Borettslag og sameie</option>
            <option value="naeringsbygg">Næringsbygg</option>
          </select>
        </label>
        <label data-combo-wrap class="mt-4 flex items-start gap-3 rounded-xl border border-forest/15 bg-white px-3 py-3 text-sm font-semibold">
          <input data-combo-vindu type="checkbox" class="mt-1 h-4 w-4" />
          <span>Legg til utvendig vinduspuss (10 % rabatt ved samtidig fasadevask)</span>
        </label>
        <p data-step1-error class="mt-3 hidden text-sm text-red-700"></p>
      </section>
      <section data-step="2" class="hidden">
        <h3 class="text-lg font-semibold text-forest">Kontakt</h3>
        <form id="booking-form" class="mt-3 grid gap-3" novalidate>
          <input type="hidden" name="kundetype" />
          <input type="hidden" name="byggnavn" />
          <input type="hidden" name="adresse" />
          <input type="hidden" name="postnummer" />
          <input type="hidden" name="poststed" />
          <input type="hidden" name="kommune" />
          <input type="hidden" name="kommunenummer" />
          <input type="hidden" name="gnr" />
          <input type="hidden" name="bnr" />
          <input type="hidden" name="lat" />
          <input type="hidden" name="lon" />
          <input type="hidden" name="grunnflate_estimat" />
          <input type="hidden" name="tjeneste" />
          <input type="hidden" name="tilvalg" />
          <input type="hidden" name="tidspunkt" />
          <label class="sr-only">Nettsted<input name="nettsted" tabindex="-1" autocomplete="off" /></label>
          <label class="text-sm font-semibold">Navn
            <input name="navn" required class="mt-1 w-full rounded-xl border border-slate-300 px-3 py-3" autocomplete="name" />
          </label>
          <label class="text-sm font-semibold">Telefon
            <input name="mobil" class="mt-1 w-full rounded-xl border border-slate-300 px-3 py-3" autocomplete="tel" inputmode="tel" />
          </label>
          <label class="text-sm font-semibold">E-post
            <input name="epost" type="email" class="mt-1 w-full rounded-xl border border-slate-300 px-3 py-3" autocomplete="email" />
          </label>
          <p class="text-xs leading-5 text-slate-600">Oppgi telefon eller e-post, gjerne begge.</p>
          <label class="text-sm font-semibold">Kommentar (valgfritt)
            <textarea name="kommentar" rows="3" class="mt-1 w-full rounded-xl border border-slate-300 px-3 py-3"></textarea>
          </label>
          <p class="text-sm leading-6">{SVAR_TEKST}</p>
          <p data-form-error class="hidden text-sm text-red-700"></p>
          <button type="submit" class="btn-ocher rounded-xl px-4 py-3 font-semibold">Send forespørsel til Fasaderen</button>
          <p class="text-xs leading-5 text-slate-600">Ved å sende skjemaet ber du bare om en vurdering, og du bestemmer selv om du vil gå videre. Vi bruker opplysningene bare til å vurdere henvendelsen. Les <a class="underline" href="/personvern">personvernerklæringen</a>.</p>
        </form>
      </section>
      <div class="mt-5 flex justify-between gap-3">
        <button type="button" data-back class="rounded-xl border border-slate-300 px-4 py-3 text-sm font-semibold">Tilbake</button>
        <button type="button" data-next class="btn-ocher rounded-xl px-4 py-3 text-sm font-semibold">Neste</button>
      </div>
    </div>
    <div data-confirm class="hidden px-5 py-6">
      <div class="rounded-2xl bg-mint p-5">
        <p class="flex items-center gap-2 font-semibold text-forest"><img src="/images/fasaderen-hake.svg" alt="" class="h-6 w-6" /> Forespørselen er mottatt</p>
        <div data-confirm-summary class="mt-3 space-y-1 text-sm"></div>
      </div>
      <button type="button" data-close-modal class="btn-ocher mt-4 w-full rounded-xl px-4 py-3 font-semibold">Lukk</button>
    </div>
  </dialog>"""


def logo_svg(fill: str, css: str = "brand-icon") -> str:
    return (
        f'<svg class="{css}" viewBox="215 210 162 192" aria-hidden="true" focusable="false">'
        f'<path fill="{fill}" d="{ICON_PATH}"/></svg>'
    )


def nav_link(href: str, label: str, active: str) -> str:
    current = ' aria-current="page"' if href == active else ""
    tone = "text-forest" if href == active else "text-forest/75 hover:text-forest"
    return f'<a href="{href}" class="{tone}"{current}>{label}</a>'


def header(active: str) -> str:
    columns = []
    for title, items in SERVICE_GROUPS:
        links = "\n              ".join(
            (
                f'<a href="{href}" class="tjenester-item{" is-active" if href == active else ""}"'
                f'{" aria-current=\"page\"" if href == active else ""}>'
                f"<strong>{label}</strong><span>{blurb}</span></a>"
            )
            for href, label, blurb in items
        )
        columns.append(
            f"""
            <div>
              <p class="tjenester-kicker">{title}</p>
              {links}
            </div>"""
        )
    mobile_groups = []
    for title, items in SERVICE_GROUPS:
        links = "\n            ".join(
            f'<a href="{href}" class="block py-2 text-forest">{label}</a>' for href, label, _blurb in items
        )
        mobile_groups.append(
            f"""
        <details class="mobile-acc">
          <summary>{title}</summary>
          <div class="pb-2 pl-1">
            {links}
          </div>
        </details>"""
        )
    return f"""
  <a href="#innhold" class="sr-only focus:not-sr-only focus:absolute focus:left-4 focus:top-4 focus:z-50 focus:bg-white focus:px-3 focus:py-2">Hopp til innhold</a>
  <header class="site-header sticky top-0 z-40">
    <div class="mx-auto flex max-w-6xl items-center justify-between gap-4 px-4 py-3">
      <a href="/" class="brand-lockup" aria-label="Fasaderen AS forside">
        {logo_svg("#004B50")}
        <span>
          <span class="brand-word">FASADEREN</span>
        </span>
      </a>
      <nav class="hidden items-center gap-4 whitespace-nowrap text-[13px] font-semibold lg:flex" aria-label="Hovedmeny">
        <details class="tjenester-menu" data-tjenester-menu>
          <summary class="text-forest">Tjenester ▾</summary>
          <div class="tjenester-panel">
            <div class="tjenester-grid">
              {"".join(columns)}
            </div>
            <p class="tjenester-foot">For styrer og forvaltere: <a href="/borettslag-og-sameie">Borettslag og sameie →</a> · <a href="/naeringsbygg">Næringsbygg →</a> · <a href="/vedlikeholdsavtaler">Vedlikeholdsavtaler →</a></p>
          </div>
        </details>
        {nav_link("/borettslag-og-sameie", "Borettslag & sameie", active)}
        {nav_link("/naeringsbygg", "Næringsbygg", active)}
        {nav_link("/om-oss", "Om oss", active)}
        {nav_link("/#kontakt", "Kontakt", active)}
      </nav>
      <div class="flex items-center gap-3">
        <a href="tel:+4755590555" class="hidden whitespace-nowrap text-sm font-semibold text-forest sm:inline">55 59 05 55</a>
        <a href="/bestill" class="btn-ocher hidden whitespace-nowrap rounded-full px-4 py-2 text-sm font-semibold sm:inline-flex">Velg tjenester og få prisoverslag</a>
        <button type="button" data-nav-toggle class="rounded-lg border border-forest/15 px-3 py-2 text-forest lg:hidden" aria-expanded="false" aria-controls="mobilmeny">Meny</button>
      </div>
    </div>
    <div id="mobilmeny" data-nav-panel class="hidden border-t border-forest/10 px-4 py-3 lg:hidden">
        {"".join(mobile_groups)}
        <a href="/borettslag-og-sameie" class="mobile-quick mt-3 block rounded-xl px-3 py-3 font-semibold">Borettslag & sameie</a>
        <a href="/naeringsbygg" class="mobile-quick mt-2 block rounded-xl px-3 py-3 font-semibold">Næringsbygg</a>
        <a href="/vedlikeholdsavtaler" class="mobile-quick mt-2 block rounded-xl px-3 py-3 font-semibold">Vedlikeholdsavtaler</a>
        <a href="/om-oss" class="mt-2 block py-2 font-semibold text-forest">Om oss</a>
        <a href="/kjemi-og-teknologi" class="mt-2 block py-2 font-semibold text-forest">Kjemi og teknologi</a>
        <a href="/#kontakt" class="mt-2 block py-2 font-semibold text-forest">Kontakt</a>
        <div class="mobile-menu-bar mt-3 flex gap-2">
          <a href="tel:+4755590555" class="flex-1 rounded-full border border-forest/15 bg-white px-3 py-3 text-center text-sm font-semibold text-forest">55 59 05 55</a>
          <a href="/bestill" class="btn-ocher flex-1 rounded-full px-2 py-3 text-center text-xs font-semibold leading-tight">Velg tjenester og få prisoverslag</a>
        </div>
    </div>
  </header>"""


def footer() -> str:
    return f"""
  <footer id="kontakt" class="bg-forest text-cream">
    <div class="mx-auto grid max-w-6xl gap-8 px-4 py-12 md:grid-cols-3">
      <div>
        <div class="brand-lockup">
          {logo_svg("#F7F7EF")}
          <span>
            <span class="brand-word" style="color:#F7F7EF">FASADEREN</span>
            <span class="brand-sub" style="color:#F7F7EF">PROFESJONELL EIENDOMSBEVARING</span>
          </span>
        </div>
        <p class="mt-4 text-sm text-cream/90">Fasadevask, takbehandling og utvendig vedlikehold for boliger, borettslag, sameier og næringsbygg i Bergen og omegn.</p>
        <ul class="mt-4 space-y-2 text-sm text-cream/90">
          <li>Ansvarsforsikring: 10 mill. kr</li>
          <li>Systematisk fotodokumentasjon før og etter utført arbeid</li>
          <li>Vi fukter, beskytter og skyller omgivelsene og nøytraliserer avrenningen for å skåne planter, renner og glass.</li>
        </ul>
      </div>
      <div class="text-sm leading-7">
        <p class="font-semibold text-white">Fasaderen AS · Org.nr. 936 139 264 MVA · Valavegen 50, 5355 Knarrevik</p>
        <p><a class="underline" href="tel:+4755590555">55 59 05 55</a></p>
        <p><a class="underline" href="mailto:post@fasaderen.no">post@fasaderen.no</a></p>
        <p>Man–Fre: 07:00–17:00 · Helg: etter avtale</p>
      </div>
      <div class="text-sm leading-7">
        <p>{LOCAL_AREA}.</p>
        <p class="mt-3"><a class="underline" href="/om-oss">Om Fasaderen</a></p>
        <p><a class="underline" href="/bestill">Skreddersy og bestill tjenester</a></p>
        <p><a class="underline" href="/borettslag-og-sameie">Borettslag og sameie</a></p>
        <p><a class="underline" href="/naeringsbygg">Næringsbygg</a></p>
        <p><a class="underline" href="/taksjekk">Tilstandskontroll Tak (Drone)</a></p>
        <p><a class="underline" href="/kjemi-og-teknologi">Kjemi og teknologi</a></p>
        <p><a class="underline" href="/personvern">Personvernerklæring</a></p>
        <p><a class="underline" href="https://www.fasaderen.no">www.fasaderen.no</a></p>
      </div>
    </div>
    <div class="border-t border-white/10 px-4 py-4 text-center text-xs text-cream/80">© <span data-year>2026</span> Fasaderen AS. Alle rettigheter forbeholdt.</div>
  </footer>
  <div class="mobile-bar fixed inset-x-0 bottom-0 z-30 flex gap-2 p-3 sm:hidden">
    <a href="tel:+4755590555" class="flex-1 rounded-full border border-forest/15 bg-white px-3 py-3 text-center text-sm font-semibold text-forest">55 59 05 55</a>
    <a href="/bestill" class="btn-ocher flex-1 rounded-full px-2 py-3 text-center text-xs font-semibold leading-tight">START VURDERING</a>
  </div>"""


def local_business() -> dict:
    return {
        "@type": "LocalBusiness",
        "@id": f"{SITE}/#bedrift",
        "name": "Fasaderen AS",
        "url": SITE,
        "telephone": "+4755590555",
        "email": "post@fasaderen.no",
        "image": f"{SITE}/images/fasaderen-ikon.svg",
        "address": {
            "@type": "PostalAddress",
            "streetAddress": "Valavegen 50",
            "postalCode": "5355",
            "addressLocality": "Knarrevik",
            "addressCountry": "NO",
        },
        "areaServed": AREAS,
        "openingHours": "Mo-Fr 07:00-17:00",
        "vatID": "936139264MVA",
        "aggregateRating": {
            "@type": "AggregateRating",
            "ratingValue": "5.0",
            "bestRating": "5",
            "worstRating": "1",
            "reviewCount": "19",
        },
    }


def schema_script(graph: list[dict]) -> str:
    payload = {"@context": "https://schema.org", "@graph": graph}
    return f'<script type="application/ld+json">{json.dumps(payload, ensure_ascii=False)}</script>'


def faq_html(faqs: list[tuple[str, str]]) -> str:
    items = []
    for question, answer in faqs:
        items.append(
            f"""
        <details class="rounded-2xl border border-forest/10 bg-white px-5 py-3">
          <summary class="cursor-pointer font-semibold text-forest">{question}</summary>
          <p class="mt-3 text-sm leading-7 text-ink">{answer}</p>
        </details>"""
        )
    return '<div class="grid gap-3">' + "".join(items) + "</div>"


def faq_schema(faqs: list[tuple[str, str]]) -> dict:
    def plain(text: str) -> str:
        return re.sub(r"<[^>]+>", "", text)

    return {
        "@type": "FAQPage",
        "mainEntity": [
            {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": plain(a)}}
            for q, a in faqs
        ],
    }


def crumbs(items: list[tuple[str, str]]) -> dict:
    return {
        "@type": "BreadcrumbList",
        "itemListElement": [
            {"@type": "ListItem", "position": i + 1, "name": name, "item": url}
            for i, (name, url) in enumerate(items)
        ],
    }


def header_home() -> str:
    columns = []
    for title, items in SERVICE_GROUPS:
        links = "\n              ".join(
            (
                f'<a href="{href}" class="tjenester-item">'
                f"<strong>{label}</strong><span>{blurb}</span></a>"
            )
            for href, label, blurb in items
        )
        columns.append(
            f"""
            <div>
              <p class="tjenester-kicker">{title}</p>
              {links}
            </div>"""
        )
    mobile_groups = []
    for title, items in SERVICE_GROUPS:
        links = "\n            ".join(
            f'<a href="{href}" class="block py-2">{label}</a>' for href, label, _blurb in items
        )
        mobile_groups.append(
            f"""
        <details class="mobile-acc">
          <summary>{title}</summary>
          <div class="pb-2 pl-1">
            {links}
          </div>
        </details>"""
        )
    return f"""
  <a href="#innhold" class="sr-only focus:not-sr-only focus:absolute focus:left-4 focus:top-4 focus:z-50 focus:bg-white focus:px-3 focus:py-2">Hopp til innhold</a>
  <header class="site-header site-header-home sticky top-0 z-40">
    <div class="site-header-home-bar mx-auto flex max-w-6xl items-center justify-between gap-4 px-4">
      <a href="/" class="brand-lockup" aria-label="Fasaderen AS forside">
        {logo_svg("#F7F7EF")}
        <span>
          <span class="brand-word">FASADEREN</span>
        </span>
      </a>
      <nav class="hidden items-center gap-5 whitespace-nowrap text-[13px] font-semibold lg:flex" aria-label="Hovedmeny">
        <details class="tjenester-menu" data-tjenester-menu>
          <summary>Tjenester ▾</summary>
          <div class="tjenester-panel">
            <div class="tjenester-grid">
              {"".join(columns)}
            </div>
            <p class="tjenester-foot">For styrer og forvaltere: <a href="/borettslag-og-sameie">Borettslag og sameie →</a> · <a href="/naeringsbygg">Næringsbygg →</a> · <a href="/vedlikeholdsavtaler">Vedlikeholdsavtaler →</a></p>
          </div>
        </details>
        <a href="/borettslag-og-sameie">Borettslag &amp; Sameie</a>
        <a href="/naeringsbygg">Næringsbygg</a>
        <a href="/kjemi-og-teknologi">Kjemi &amp; Teknologi</a>
        <a href="/om-oss">Om oss</a>
      </nav>
      <div class="flex items-center gap-3">
        <a href="/bestill" data-bestill-handoff class="btn-home-cta hidden whitespace-nowrap rounded-full px-4 py-2 text-sm font-semibold sm:inline-flex">START VURDERING</a>
        <button type="button" data-nav-toggle class="rounded-lg border border-cream/30 px-3 py-2 text-cream lg:hidden" aria-expanded="false" aria-controls="mobilmeny">Meny</button>
      </div>
    </div>
    <div id="mobilmeny" data-nav-panel class="site-header-home-panel hidden px-4 py-3 lg:hidden">
        <p class="pb-1 text-sm font-semibold">Tjenester</p>
        {"".join(mobile_groups)}
        <a href="/borettslag-og-sameie" class="mt-2 block py-2 font-semibold">Borettslag &amp; Sameie</a>
        <a href="/naeringsbygg" class="mt-2 block py-2 font-semibold">Næringsbygg</a>
        <a href="/kjemi-og-teknologi" class="mt-2 block py-2 font-semibold">Kjemi &amp; Teknologi</a>
        <a href="/om-oss" class="mt-2 block py-2 font-semibold">Om oss</a>
        <a href="/bestill" data-bestill-handoff class="btn-home-cta mt-3 block w-full rounded-full px-4 py-3 text-center font-semibold">START VURDERING</a>
    </div>
  </header>"""


def page(*, filename: str, title: str, description: str, canonical: str, active: str, service: str, body: str, schema: list[dict], home: bool = False) -> None:
    theme = "#002B2E"
    body_class = "page-home bg-paper pb-32 text-ink sm:pb-0" if home else "bg-paper pb-32 text-ink sm:pb-0"
    chrome = header_home()
    html = f"""<!DOCTYPE html>
<html lang="nb">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>{title}</title>
  <meta name="description" content="{description}" />
  <link rel="canonical" href="{canonical}" />
  <meta name="theme-color" content="{theme}" />
  <meta property="og:title" content="{title}" />
  <meta property="og:description" content="{description}" />
  <meta property="og:url" content="{canonical}" />
  <meta property="og:image" content="https://www.fasaderen.no/og.jpg" />
  <meta property="og:image:type" content="image/jpeg" />
  <meta property="og:image:width" content="1200" />
  <meta property="og:image:height" content="630" />
  <meta name="twitter:card" content="summary_large_image" />
  <link rel="icon" href="/favicon.svg" type="image/svg+xml" />
  {schema_script(schema)}
  <script type="module" src="/src/js/main.js"></script>
</head>
<body class="{body_class}" data-service="{service}">
{chrome}
  <main id="innhold">
{body}
  </main>
{footer()}
{booking_dialog()}
</body>
</html>
"""
    (ROOT / filename).write_text(html, encoding="utf-8")


def comparison_box(*, premium_takfornying: bool = False, current: str = "") -> str:
    tak_text = (
        "Premium Care med Gjøco Taksteinolje. Fra 550 kr/m² inkl. mva. Vask og to strøk Gjøco Taksteinolje. Dette er Premium Care, ikke fargeløs impregnering."
        if premium_takfornying
        else "Fra 550 kr/m² inkl. mva. Vask og to strøk Gjøco Taksteinolje. Dette er Premium Care, ikke fargeløs impregnering."
    )
    impregnering_link = (
        ""
        if current == "impregnering"
        else '<p class="mt-3 text-sm leading-6"><a class="font-semibold text-forest underline" href="/impregnering">Les mer om impregnering</a></p>'
    )
    takfornying_link = (
        ""
        if current == "takfornying"
        else '<p class="mt-3 text-sm leading-6"><a class="font-semibold text-forest underline" href="/takfornying">Les mer om takfornying</a></p>'
    )
    return f"""
    <section class="py-4 pb-16">
      <div class="mx-auto max-w-6xl px-4">
        <h2 class="font-display text-3xl text-forest">Impregnering eller takfornying</h2>
        <div class="mt-6 grid gap-4 md:grid-cols-2">
          <article class="rounded-2xl border border-forest/10 bg-white p-5">
            <h3 class="font-semibold text-forest">Impregnering</h3>
            <p class="mt-3 text-sm leading-7">Purewash NANO Protect 180 PRO gir usynlig, diffusjonsåpen beskyttelse på tørt mineralsk underlag.</p>
            {impregnering_link}
          </article>
          <article class="rounded-2xl border border-forest/10 bg-white p-5">
            <h3 class="font-semibold text-forest">Takfornying</h3>
            <p class="mt-3 text-sm leading-7">{tak_text}</p>
            {takfornying_link}
          </article>
        </div>
      </div>
    </section>"""


def audience_cards() -> str:
    cards = []
    for href, title, blurb, audiences in SERVICE_CARDS:
        audience_attr = " ".join(audiences)
        cards.append(
            f'<a href="{href}" class="audience-card rounded-2xl border border-forest/10 bg-paper p-5" data-audiences="{audience_attr}">'
            f'<h3 class="font-semibold text-forest">{title}</h3>'
            f'<p class="mt-2 text-sm leading-6">{blurb}</p></a>'
        )
    return f"""
        <div class="mt-8" data-audience-cards>
          <div class="grid grid-cols-3 gap-2 rounded-xl bg-white p-1" role="tablist" aria-label="Målgruppe for tjenester">
            <button type="button" data-audience-tab="privat" role="tab" aria-selected="true" class="rounded-lg bg-forest px-2 py-2 text-xs font-semibold text-white sm:text-sm">Privatbolig</button>
            <button type="button" data-audience-tab="sameie" role="tab" aria-selected="false" class="rounded-lg bg-paper px-2 py-2 text-xs font-semibold text-forest sm:text-sm">Borettslag & Sameie</button>
            <button type="button" data-audience-tab="naering" role="tab" aria-selected="false" class="rounded-lg bg-paper px-2 py-2 text-xs font-semibold text-forest sm:text-sm">Næringsbygg</button>
          </div>
          <div class="mt-6 grid gap-4 md:grid-cols-2 lg:grid-cols-3" data-audience-grid>
            {"".join(cards)}
          </div>
          <p class="mt-5">
            <button type="button" data-show-all-services class="text-sm font-semibold text-teal-dark underline">Se alle 13 fagområder</button>
          </p>
        </div>"""


def trust_strip() -> str:
    items = [
        "Ansvarsforsikring: 10 mill. kr",
        "Systematisk fotodokumentasjon før og etter utført arbeid",
        f'<a class="underline decoration-ocher/70 underline-offset-4" href="{GOOGLE}" rel="noopener noreferrer" target="_blank">5,0 på Google</a>',
        '<a class="underline decoration-ocher/70 underline-offset-4" href="tel:+4755590555">Tlf. 55 59 05 55</a>',
    ]
    cells = "\n".join(
        f'<div class="text-sm font-semibold text-forest">{text}</div>' for text in items
    )
    return f'<section class="trust-bar"><div class="mx-auto grid max-w-6xl gap-3 px-4 py-5 sm:grid-cols-2 lg:grid-cols-4">{cells}</div></section>'


def hero_search(service: str) -> str:
    return f"""
        <div data-hero-search data-default-service="{service}" class="address-card mt-5 rounded-2xl p-4 sm:p-5">
          <div class="grid grid-cols-3 gap-2 rounded-xl bg-paper p-1" role="tablist" aria-label="Kundetype">
            <button type="button" data-hero-tab="privat" role="tab" aria-selected="true" class="rounded-lg bg-forest px-2 py-2 text-xs font-semibold text-white sm:text-sm">Privatbolig</button>
            <button type="button" data-hero-tab="sameie" role="tab" aria-selected="false" class="rounded-lg bg-white px-2 py-2 text-xs font-semibold text-forest sm:text-sm">Borettslag & Sameie</button>
            <button type="button" data-hero-tab="naering" role="tab" aria-selected="false" class="rounded-lg bg-white px-2 py-2 text-xs font-semibold text-forest sm:text-sm">Næringsbygg</button>
          </div>
          <div data-hero-panel="privat" class="mt-4">
            <label class="block text-sm font-semibold text-forest" for="adresse-sok">Adresse</label>
            <div class="hero-cta-row mt-2">
              <div class="relative hero-address-field">
                <input id="adresse-sok" data-address-input type="search" autocomplete="street-address" placeholder="Skriv inn gateadresse..." class="w-full rounded-xl border border-forest/15 bg-white py-3 pl-4 pr-14 text-ink" />
                <button type="button" data-use-position class="gps-button absolute right-1 top-1/2 flex h-11 w-11 -translate-y-1/2 items-center justify-center rounded-lg text-forest" aria-label="Bruk min posisjon">
                  <svg viewBox="0 0 24 24" class="h-5 w-5" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="1.8">
                    <circle cx="12" cy="12" r="3.2" />
                    <path d="M12 3.5v2.2M12 18.3v2.2M3.5 12h2.2M18.3 12h2.2" />
                    <circle cx="12" cy="12" r="7.2" />
                  </svg>
                </button>
                <div data-address-suggest class="suggest-list absolute z-20 mt-1 hidden w-full overflow-hidden rounded-xl bg-white shadow-xl"></div>
              </div>
              <a href="/bestill" data-bestill-handoff class="btn-ocher hero-address-cta rounded-xl px-4 py-3 text-center text-sm font-semibold">START VURDERING →</a>
            </div>
            <p class="hero-call-desktop mt-3 hidden text-sm md:block"><a class="font-semibold text-teal-dark underline" href="tel:+4755590555">Ring 55 59 05 55</a></p>
            <p data-address-status class="mt-3 hidden text-sm text-ink"></p>
            <p class="hero-privacy mt-3 text-xs leading-5 text-ink/80">Adresse og eventuell posisjon brukes bare til å vurdere henvendelsen. Les <a class="underline" href="/personvern">personvernerklæringen</a>.</p>
          </div>
          <div data-hero-panel="sameie" class="mt-4 hidden">
            <p class="text-sm leading-6 text-ink">For styre og forvalter. Vi starter med en visuell overflatevurdering, og kan avtale et avgrenset prøvefelt på større bygg.</p>
            <label class="mt-3 block text-sm font-semibold text-forest">Adresse eller bygg
              <input data-b2b-address type="text" class="mt-1 w-full rounded-xl border border-forest/15 bg-white px-4 py-3 text-ink" placeholder="Adresse eller byggnavn" />
            </label>
            <label class="mt-3 block text-sm font-semibold text-forest">Borettslag, sameie eller byggnavn
              <input data-b2b-name type="text" class="mt-1 w-full rounded-xl border border-forest/15 bg-white px-4 py-3 text-ink" />
            </label>
            <label class="mt-3 block text-sm font-semibold text-forest">Kontaktperson
              <input data-b2b-contact type="text" class="mt-1 w-full rounded-xl border border-forest/15 bg-white px-4 py-3 text-ink" />
            </label>
            <a href="/bestill" data-bestill-handoff class="btn-ocher mt-4 block w-full rounded-xl px-4 py-3 text-center text-sm font-semibold">START VURDERING →</a>
            <a href="/borettslag-og-sameie" class="mt-2 block text-center text-sm font-semibold text-teal-dark underline">Flere bygg / sameie</a>
          </div>
          <div data-hero-panel="naering" class="mt-4 hidden">
            <p class="text-sm leading-6 text-ink">For næringsbygg starter vi med en visuell overflatevurdering, og kan avtale et avgrenset prøvefelt.</p>
            <label class="mt-3 block text-sm font-semibold text-forest">Adresse eller bygg
              <input data-b2b-address type="text" class="mt-1 w-full rounded-xl border border-forest/15 bg-white px-4 py-3 text-ink" placeholder="Adresse eller byggnavn" />
            </label>
            <label class="mt-3 block text-sm font-semibold text-forest">Byggnavn
              <input data-b2b-name type="text" class="mt-1 w-full rounded-xl border border-forest/15 bg-white px-4 py-3 text-ink" />
            </label>
            <label class="mt-3 block text-sm font-semibold text-forest">Kontaktperson
              <input data-b2b-contact type="text" class="mt-1 w-full rounded-xl border border-forest/15 bg-white px-4 py-3 text-ink" />
            </label>
            <a href="/bestill" data-bestill-handoff class="btn-ocher mt-4 block w-full rounded-xl px-4 py-3 text-center text-sm font-semibold">START VURDERING →</a>
            <a href="/naeringsbygg" class="mt-2 block text-center text-sm font-semibold text-teal-dark underline">Flere bygg / næring</a>
          </div>
        </div>"""


def photo(name: str, alt: str, *, lazy: bool = True, frame: str = "media-portrait", pos: str = "pos-mid", width: int = 1200, height: int = 1600) -> str:
    loading = "lazy" if lazy else "eager"
    priority = "" if lazy else ' fetchpriority="high"'
    return (
        f'<div class="media-frame image-zoom-wrap {frame}">'
        f'<img src="/media/{name}" alt="{alt}" width="{width}" height="{height}" '
        f'loading="{loading}" decoding="async"{priority} class="{pos}" />'
        f"</div>"
    )


def photo_block(name: str, alt: str, caption: str, **kwargs) -> str:
    return f"<figure>{photo(name, alt, **kwargs)}<figcaption class=\"mt-3 text-sm font-semibold text-forest\">{caption}</figcaption></figure>"


def photo_need(caption: str = "", *, frame: str = "media-portrait") -> str:
    kept = f" data-caption=\"{caption}\"" if caption else ""
    return (
        f'<!-- trenger nytt foto -->'
        f'<div class="media-frame {frame} media-need-photo" data-need-photo="true" aria-hidden="true"{kept}></div>'
    )


def pair_need_caption(caption: str) -> str:
    return f'<figcaption class="ba-caption" aria-hidden="true" data-caption="{caption}" hidden></figcaption>'


def photo_full(name: str, alt: str, *, lazy: bool = True, width: int = 1583, height: int = 1800) -> str:
    loading = "lazy" if lazy else "eager"
    priority = "" if lazy else ' fetchpriority="high"'
    return (
        f'<div class="media-frame media-full">'
        f'<img src="/media/{name}" alt="{alt}" width="{width}" height="{height}" '
        f'loading="{loading}" decoding="async"{priority} />'
        f"</div>"
    )


def pair_block(
    left: str,
    left_alt: str,
    right: str,
    right_alt: str,
    caption: str,
    *,
    left_label: str = "Før",
    right_label: str = "Etter",
    width: int = 1350,
    height: int = 1800,
    right_width: int | None = None,
    right_height: int | None = None,
    frame: str = "media-portrait",
    pos: str = "pos-mid",
) -> str:
    rw = width if right_width is None else right_width
    rh = height if right_height is None else right_height
    return f"""
        <figure>
          <div class="pair-grid">
            <figure>
              {photo(left, left_alt, lazy=True, frame=frame, pos=pos, width=width, height=height)}
              <figcaption class="mt-2 text-sm font-semibold text-forest">{left_label}</figcaption>
            </figure>
            <figure>
              {photo(right, right_alt, lazy=True, frame=frame, pos=pos, width=rw, height=rh)}
              <figcaption class="mt-2 text-sm font-semibold text-forest">{right_label}</figcaption>
            </figure>
          </div>
          <figcaption class="ba-caption">{caption}</figcaption>
        </figure>"""


def video_portrait(src: str, poster: str, caption: str, label: str, *, width: int = 720, height: int = 1280) -> str:
    return f"""
        <figure class="video-portrait" data-video-card>
          <div class="video-frame">
            <video muted playsinline loop autoplay controls preload="metadata" poster="{poster}" width="{width}" height="{height}" aria-label="{label}">
              <source src="{src}" type="video/mp4" />
            </video>
            <button type="button" class="video-toggle" data-video-toggle aria-pressed="true">Pause</button>
          </div>
          <figcaption class="ba-caption">{caption}</figcaption>
        </figure>"""


def video_landscape(src: str, poster: str, label: str, *, width: int = 1280, height: int = 720) -> str:
    return f"""
        <figure class="video-landscape" data-video-card>
          <div class="video-frame video-frame-wide">
            <video muted playsinline loop autoplay controls preload="metadata" poster="{poster}" width="{width}" height="{height}" aria-label="{label}">
              <source src="{src}" type="video/mp4" />
            </video>
            <button type="button" class="video-toggle" data-video-toggle aria-pressed="true">Pause</button>
          </div>
        </figure>"""


MOSE_VIDEO_CAPTION = (
    "Demonstrasjon av første virkefase: pH-kalibrert overflatekjemi løser opp biologisk vekst på takstein i løpet av den første timen. "
    "Nedbryting og utvasking fra takflaten skjer deretter gradvis med vær og nedbør."
)


def mose_timelapse_block(*, show_duration: bool = True) -> str:
    duration = (
        f'<p class="mt-3 text-sm leading-7">{DURATION_NOTE}</p>' if show_duration else ""
    )
    return f"""
        <div class="kjemi-video-layout">
          <div>
            <h2 class="font-display text-3xl text-forest">Første virkefase på takstein</h2>
            <p class="mt-3 text-sm leading-7">Kjemisk takbehandling blir liggende på taksteinen og skylles ikke av. Den pH-kalibrerte overflatekjemien løser opp biologisk vekst. Deretter brytes restene ned og vaskes ut av takflaten gradvis med vær og nedbør.</p>
            {duration}
          </div>
          {video_portrait("/media/mose-timelapse-1time.mp4", "/media/mose-timelapse-1time-poster.jpg", MOSE_VIDEO_CAPTION, "Timelapse av første virkefase på takstein", width=624, height=1080)}
        </div>"""


def compare_slider(
    before: str,
    after: str,
    before_alt: str,
    after_alt: str,
    label: str,
    caption: str,
    *,
    width: int = 1200,
    height: int = 1600,
    eager: bool = False,
    wide: bool = False,
) -> str:
    loading = "eager" if eager else "lazy"
    priority = ' fetchpriority="high"' if eager else ""
    stage = "ba-stage ba-stage-wide" if wide else "ba-stage"
    return f"""
        <figure class="ba-slider" data-ba-slider>
          <div class="{stage}" data-ba-stage>
            <img src="/media/{before}" alt="{before_alt}" width="{width}" height="{height}" loading="{loading}"{priority} decoding="async" />
            <img class="ba-after" data-ba-after src="/media/{after}" alt="{after_alt}" width="{width}" height="{height}" loading="{loading}" decoding="async" />
            <div class="ba-line" data-ba-line>
              <button type="button" class="ba-handle" data-ba-handle role="slider" tabindex="0" aria-valuemin="0" aria-valuemax="100" aria-valuenow="50" aria-label="{label}">← →</button>
            </div>
            <div class="ba-labels"><span>FØR</span><span>ETTER</span></div>
          </div>
          <figcaption class="ba-caption">{caption}</figcaption>
        </figure>"""


def page_hero(image: str, alt: str, kicker: str, h1: str, lead: str, pos: str = "pos-mid", width: int = 1600, height: int = 1200) -> str:
    return f"""
    <section class="page-hero">
      <img src="/media/{image}" alt="{alt}" width="{width}" height="{height}" class="{pos}" fetchpriority="high" decoding="async" />
      <div class="page-hero-shade"></div>
      <div class="page-hero-copy mx-auto w-full max-w-6xl px-4 py-12">
        <p class="text-sm font-semibold uppercase tracking-[0.18em] text-cream">{kicker}</p>
        <h1 class="font-display mt-3 max-w-3xl text-4xl leading-tight sm:text-5xl">{h1}</h1>
        <p class="mt-4 max-w-2xl text-base leading-7 text-white/90">{lead}</p>
      </div>
    </section>"""


def price_box(items: list[str], service: str, cta: str, *, href: str = "", pris_tittel: str = "Veiledende pris inkl. mva") -> str:
    lis = "".join(f"<li>{item}</li>" for item in items)
    service_attr = f' data-service="{service}"' if href and service == "naeringsbygg" else ""
    cta_html = (
        f'<a href="{href}"{service_attr} class="btn-ocher mt-5 inline-flex w-full items-center justify-center rounded-xl px-4 py-3 font-semibold">{cta}</a>'
        if href
        else f'<button type="button" data-open-booking data-service="{service}" class="btn-ocher mt-5 w-full rounded-xl px-4 py-3 font-semibold">{cta}</button>'
    )
    return f"""
        <aside class="rounded-2xl bg-white p-6 shadow-sm">
          <h2 class="font-display text-2xl text-forest">{pris_tittel}</h2>
          <ul class="mt-4 list-disc space-y-2 pl-5 text-sm leading-6">{lis}</ul>
          <p class="mt-4 text-sm leading-6">{PRICE_NOTE}</p>
          {cta_html}
        </aside>"""


def bento() -> str:
    cards = [
        (
            "21 m",
            "Rekkevidde fra bakken med karbonstenger og avionisert rentvann, supplert med lift og tilkomstteknikk ved større høyder.",
            True,
        ),
        (
            "Vern av omgivelsene",
            "Renner, beslag, glass og planter fuktes, beskyttes ved behov og skylles, og avrenningen nøytraliseres.",
            False,
        ),
        (
            "10 mill. kr",
            "Ansvarsforsikring på all utførelse. Fasaderen AS, org.nr. 936 139 264 MVA.",
            False,
        ),
        (
            "Før / etter",
            "Systematisk fotodokumentasjon av tilstand og utført arbeid.",
            False,
        ),
    ]
    items = []
    for value, text, dark in cards:
        tone = " bento-card-dark" if dark else ""
        items.append(
            f'<article class="bento-card{tone}"><p class="bento-value">{value}</p>'
            f'<p class="mt-3 text-sm leading-6">{text}</p></article>'
        )
    return f"""
    <section class="bento-section py-12" data-bento>
      <div class="mx-auto max-w-6xl px-4">
        <div class="bento-grid">
          {"".join(items)}
        </div>
      </div>
    </section>"""


def spec_box(spec: dict[str, str], service: str, *, pris_label: str = "Veiledende pris inkl. mva") -> str:
    rows = [
        ("Metode", spec["metode"]),
        ("Tilpasset underlag", spec["underlag"]),
        ("Værkrav / forutsetning", spec["vaer"]),
        ("Beskyttelse av omgivelser", spec["beskyttelse"]),
    ]
    if spec.get("effekt"):
        rows.append(("Effekt", spec["effekt"]))
    rows.append((pris_label, spec["pris"]))
    body = "".join(f"<tr><th scope=\"row\">{label}</th><td>{value}</td></tr>" for label, value in rows)
    return f"""
    <section class="pb-4" data-spec>
      <div class="mx-auto max-w-6xl px-4">
        <h2 class="font-display text-3xl text-forest">Spesifikasjon</h2>
        <div class="spec-box mt-6">
          <table class="spec-table">
            <tbody>
              {body}
            </tbody>
          </table>
        </div>
        {"<a href=\"/bestill?tjeneste=taksjekk\" class=\"btn-ocher mt-5 inline-flex rounded-xl px-5 py-3 font-semibold\">Bestill Tilstandskontroll Tak</a>" if service == "taksjekk" else ("<a href=\"/bestill?kundetype=naering\" data-service=\"naeringsbygg\" class=\"btn-ocher mt-5 inline-flex rounded-xl px-5 py-3 font-semibold\">Be om kostnadsfri vurdering</a>" if service == "naeringsbygg" else f'<button type="button" data-open-booking data-service="{service}" class="btn-ocher mt-5 rounded-xl px-5 py-3 font-semibold">Be om kostnadsfri vurdering</button>')}
      </div>
    </section>"""


SPECS = {
    "fasadevask.html": {
        "metode": "pH-kalibrert overflatekjemi og kontrollert lavtrykk. Kjemien påføres nedenfra og opp, og fasaden skylles ovenfra og ned før kjemien tørker inn.",
        "underlag": "Trekledning, pusset fasade, betong, tegl, stålplater og belagt aluminium vurderes hver for seg. Ved usikkert underlag legges et prøvefelt.",
        "vaer": "Kjemisk behandling bare over +5 °C. Unngå direkte sol på våt kjemi og sterk vind ved sprøyting.",
        "beskyttelse": "Planter forvannes. " + OMGIVELSER_VERN,
        "pris": "Fasadevask fra 49 kr/m² inkl. mva, minstepris 5 000 kr inkl. mva.",
    },
    "taksjekk.html": {
        "metode": "Tilstandskontroll Tak (Drone) er visuell utvendig dronekontroll av synlige takflater.",
        "underlag": "Pipe, kilrenner, møne, takrenner og takstein.",
        "vaer": "Taksjekk i tørt vær uten is og snø på taket. Beste sesong er sen høst i oktober og november, og tidlig vår i mars og april.",
        "beskyttelse": "Dronekontrollen er en visuell kontroll av taket utenfra.",
        "pris": "Tilstandskontroll Tak (Drone): fra 990 kr inkl. mva. Se priser og vilkår.",
    },
    "takfornying.html": {
        "metode": "Vask og overflatebehandling av eksisterende takstein, ikke omtekking.",
        "underlag": "Betongtakstein og tegl der stein, møne og beslag er faste nok til behandling. Underlaget vurderes før tilbud.",
        "vaer": "Gjøco Taksteinolje: min. +5 °C i luft og underlag, på tørt underlag, uten regn, rim eller dugg. Støvtørr 8–12 t ved 23 °C og 50 % relativ luftfuktighet.",
        "beskyttelse": "Fasade, vinduer, renner og uteareal dekkes til. Sprøytetåke skal ikke nå vinduer, fasade, biler eller naboer.",
        "pris": "Premium Care, takfornying med Gjøco Taksteinolje, fra 550 kr/m² inkl. mva.",
    },
    "takrennerens.html": {
        "metode": "Renner og nedløp tømmes for løv, mose og slam. Deretter kontrolleres gjennomløpet, og rennene skylles.",
        "underlag": "Takrenner og nedløp i lakkert stål, aluminium, plast og sink. Fall, skjøter, fester og utløp kontrolleres.",
        "vaer": "Rens i mildt, frostfritt vær. Ikke arbeid på isete tak eller stiger.",
        "beskyttelse": "Slam og mose samles opp og spyles ikke ned i nedløp eller overvannssluk. " + OMGIVELSER_VERN,
        "pris": "Takrennerens fra 50 kr/lm inkl. mva, minstepris 2 500 kr inkl. mva.",
    },
    "pipe-og-taksikring.html": {
        "metode": "Innkapsling av pipe, pipebeslag, pipehatt, takstige, feieplattform og snøfangere etter mål og tilstandsvurdering.",
        "underlag": "Taktype, tekking, takvinkel og ferdselssoner under takfoten dokumenteres før tiltak velges.",
        "vaer": "Arbeid i tørt vær uten is og snø på taket.",
        "beskyttelse": "Fallsikring ved arbeid på tak. Inngang, gangvei og parkering under takfoten vurderes før snøfangere eller annet tiltak.",
        "pris": "Prises etter digital vurdering og måltaking.",
    },
    "vinduspuss.html": {
        "metode": "Glassrengjøring med avionisert rentvann. Teleskopstang rekker inntil 21 m fra bakken. Høyere eller vanskelig tilkomst løses med lift eller tilkomstteknikk.",
        "underlag": "Glass, rammer og glassfelt. Klassisk vinduspuss og rentvann velges etter tilkomst, sprosser og smusstype.",
        "vaer": "Arbeidet utføres ikke ved frost på glass eller sterk vind. Direkte sol kan gi rask tørk og striper ved klassisk metode.",
        "beskyttelse": "Sikker tilkomst, fallsikring ved arbeid i høyden og avsperring under arbeidsområdet. Impregnering skal aldri på glass.",
        "pris": "70 / 90 / 105 kr/vindu inkl. mva (0–8 / 8–15 / 15–21 m), minstepris alene 1 900 kr inkl. mva. 10 % rabatt på vinduspuss ved samtidig fasadevask. " + LIFT_VINDU + " Større høyder og næringsbygg prises etter digital vurdering eller befaring.",
    },
    "impregnering.html": {
        "metode": "Silanbasert impregnering med Purewash NANO Protect 180 PRO. Silanet trekker inn i porene og gjør dem vannavvisende, mens vanndamp fortsatt slipper gjennom.",
        "underlag": "Rene og helt tørre mineralske flater av sement, betong og tegl, uten begroing.",
        "vaer": "Purewash NANO Protect 180 PRO kun på tørt mineralsk underlag over +5 °C, aldri på glass. Ikke regn, rim eller dugg under påføring og tørking.",
        "beskyttelse": "Glass, vinduer, solcellepaneler og biler dekkes til eller holdes utenfor sprøytesonen. Impregnering skal aldri på glass.",
        "effekt": "Vannavvisende behandling som reduserer fuktopptak og gir tørrere mineralsk porestruktur",
        "pris": "Impregnering alene: 60 kr/m² inkl. mva. Takvask med impregnering: 190 kr/m² inkl. mva. SurfaPore C (Roofcare) prises etter vurdering.",
    },
    "vedlikeholdsavtaler.html": {
        "metode": "Planlagt program med faste kontroller og behandlinger tilpasset bygget. Tilstanden dokumenteres med foto ved hvert besøk.",
        "underlag": "Tak, renner, nedløp, fasade og glass vurderes hver for seg etter underlag og eksponering.",
        "vaer": "Kjemisk behandling over +5 °C. Impregnering og taksteinolje på tørt underlag uten regn, rim eller dugg. Rens av renner i frostfritt vær.",
        "beskyttelse": "Beboere varsles ved kjemi. Planter forvannes. Glass og metall beskyttes. " + OMGIVELSER_VERN,
        "pris": "Prises etter digital vurdering / befaring.",
    },
    "gardsplass-mur-og-stein.html": {
        "metode": "Kjemien velges etter type smuss. Deretter skylles flaten med kontrollert trykk. Fuger vurderes etter rengjøringen.",
        "underlag": "Belegningsstein, naturstein, skifer, betong og mur. Metode velges etter steintype.",
        "vaer": "Kjemi bare over +5 °C. Unngå direkte sol på våt kjemi. Impregnering av mur og betong bare på tørt underlag uten regn, rim eller dugg.",
        "beskyttelse": "Avrenning kartlegges og skjermes ved behov. Planter langs kanten forvannes. Kjemi skal ikke renne til bekk eller åpent vann.",
        "pris": "Prises etter digital vurdering / befaring.",
    },
    "fasademaling.html": {
        "metode": "Forvask av begroing, smuss, kritting og løs maling, deretter tørk, forarbeid og maling.",
        "underlag": "Malt trekledning og malt puss. Underlaget må være rent, tørt og fast før maling.",
        "vaer": "Forvask bare over +5 °C, uten direkte sol på våt kjemi. Fasaden må være tørr før maling. Tørketid følger malingsprodusentens anvisning.",
        "beskyttelse": "Planter forvannes. Glass og metall beskyttes. Løs maling og slam samles opp. Avrenningen kontrolleres.",
        "pris": "Prises etter digital vurdering.",
    },
    "borettslag-og-sameie.html": {
        "metode": "Kontroll, rapport og planlagt tiltak for styreleder og forvalter. Hver flate får metode tilpasset overflate og underlag.",
        "underlag": "Tak, fasade, renner, glass og fellesarealer vurderes hver for seg.",
        "vaer": "Kjemisk behandling over +5 °C. Impregnering og taksteinolje på tørt underlag uten regn, rim eller dugg.",
        "beskyttelse": "Beboere varsles gjennom styret. Vinduer og ventiler holdes lukket under kjemisk behandling. " + OMGIVELSER_VERN,
        "pris": "Årlig Takvakt 3 500–3 900 kr/år inkl. mva, større anlegg 4 500–4 900 kr/år inkl. mva. Tilstandsrapport 4 900 kr inkl. mva.",
    },
    "naeringsbygg.html": {
        "metode": "Vedlikehold av næringsbygg med drift rundt leietakere, prøvefelt ved usikkert underlag og dokumentasjon per bygg.",
        "underlag": "Betong, puss, plater, glass og takflater vurderes hver for seg.",
        "vaer": "Kjemisk behandling over +5 °C. Store bygg kan kreve flere værvinduer.",
        "beskyttelse": "HMS, avsperring og fallsikring avklares før oppstart. " + OMGIVELSER_VERN,
        "pris": "Fasadevask fra 40 kr/m² eks. mva, minstepris 4 000 kr eks. mva. Tilstandsrapport " + TILSTAND_NAERING + ". Øvrige oppdrag prises etter digital vurdering.",
    },
}


def local_coverage(focus: str, *, full: bool = False) -> str:
    body = (
        f"{focus} Vi tar oppdrag i {LOCAL_AREA}. Før metodevalg gjør vi en tilstandsvurdering av underlag og begroing. Etter arbeidet dokumenterer vi funn og utført arbeid med foto, slik at eier eller styre kan følge vedlikeholdet."
        if full
        else focus
    )
    return f"""
    <section class="py-12">
      <div class="mx-auto max-w-6xl px-4">
        <h2 class="font-display text-3xl text-forest">Dekningsområde</h2>
        <p class="mt-3 max-w-3xl text-sm leading-7">{body}</p>
      </div>
    </section>"""


def google_g_icon() -> str:
    return (
        '<svg class="google-g" viewBox="0 0 48 48" width="18" height="18" aria-hidden="true">'
        '<path fill="#FFC107" d="M43.6 20.5H42V20H24v8h11.3C33.7 32.4 29.3 35 24 35c-6.6 0-12-5.4-12-12s5.4-12 12-12c3.1 0 5.9 1.2 8 3.1l5.7-5.7C34.5 5.1 29.5 3 24 3 12.4 3 3 12.4 3 24s9.4 21 21 21 21-9.4 21-21c0-1.4-.1-2.7-.4-3.5z"/>'
        '<path fill="#FF3D00" d="M6.3 14.7l6.6 4.8C14.7 16 19 13 24 13c3.1 0 5.9 1.2 8 3.1l5.7-5.7C34.5 7.1 29.5 5 24 5c-7.7 0-14.3 4.4-17.7 10.7z"/>'
        '<path fill="#4CAF50" d="M24 43c5.2 0 9.9-2 13.4-5.2l-6.2-5.2C29.2 34.4 26.7 35 24 35c-5.3 0-9.7-3.4-11.3-8.1l-6.5 5C9.6 38.4 16.2 43 24 43z"/>'
        '<path fill="#1976D2" d="M43.6 20.5H42V20H24v8h11.3c-.8 2.2-2.2 4.1-4.1 5.5l6.2 5.2C39.2 36.3 45 31.4 45 24c0-1.4-.1-2.7-.4-3.5z"/>'
        "</svg>"
    )


def star_row() -> str:
    star = (
        '<svg viewBox="0 0 20 20" width="16" height="16" aria-hidden="true">'
        '<path fill="currentColor" d="M10 1.6 12.5 7l5.9.5-4.5 3.8 1.4 5.7L10 14.8 4.7 17l1.4-5.7L1.6 7.5 7.5 7z"/>'
        "</svg>"
    )
    return f'<span class="review-stars" aria-hidden="true">{star * 5}</span>'


def team_member_card(member: dict) -> str:
    image_path = TEAM_IMAGE_DIR / member["image"]
    name = escape(member["name"])
    role = escape(member["role"])
    initials = escape(member["initials"])
    if image_path.is_file():
        media = (
            f'<div class="team-photo image-zoom-wrap">'
            f'<img src="/images/team/{escape(member["image"])}" alt="{escape(member["alt"])}" '
            f'width="{member["width"]}" height="{member["height"]}" loading="lazy" decoding="async" '
            f'style="object-position: {escape(member["image_position"])}" />'
            f"</div>"
        )
    else:
        media = (
            f'<div class="team-photo team-photo-fallback" role="img" aria-label="{escape(member["alt"])}">'
            f'<span class="team-initials">{initials}</span>'
            f"</div>"
        )
    return (
        f'<article class="team-card">'
        f"{media}"
        f'<div class="team-meta"><h3>{name}</h3><p>{role}</p></div>'
        f"</article>"
    )


def team_section() -> str:
    groups = []
    for group_id, label in TEAM_GROUPS:
        members = [member for member in TEAM_MEMBERS if member["group"] == group_id]
        cards = "".join(team_member_card(member) for member in members)
        grid_class = "team-grid team-grid-drift" if group_id == "drift" else "team-grid team-grid-bak"
        groups.append(
            f'<div class="team-group">'
            f'<p class="team-group-label">{escape(label)}</p>'
            f'<div class="{grid_class}">{cards}</div>'
            f"</div>"
        )
    return f"""
    <section id="teamet" class="team-section scroll-mt-28 py-16">
      <div class="mx-auto max-w-6xl px-4">
        <div class="team-intro">
          <h2 class="font-display text-3xl text-forest">Møt teamet</h2>
          <p class="mt-3 text-sm leading-7">Ekte ansikter, ekte fagfolk. Dette er menneskene du kan møte når vi tar vare på fasaden og taket ditt.</p>
        </div>
        {"".join(groups)}
      </div>
    </section>"""


def reviews_section(names: list[str] | None = None) -> str:
    chosen = REVIEWS if names is None else [item for item in REVIEWS if item["name"] in names]
    cards = []
    for item in chosen:
        cards.append(
            "<figure class=\"review-card\">"
            "<div class=\"review-card-head\">"
            f"<span class=\"review-avatar\" aria-hidden=\"true\">{escape(item['initials'])}</span>"
            "<div>"
            f"<figcaption>{escape(item['name'])}</figcaption>"
            f"<p class=\"review-source\">{star_row()}<span>Google</span></p>"
            "</div></div>"
            f"<blockquote>{escape(item['quote'])}</blockquote>"
            "</figure>"
        )
    grid_class = "review-grid review-grid-many" if len(chosen) >= 3 else "review-grid"
    google_link = ""
    if GOOGLE_REVIEWS_URL:
        google_link = (
            f'<p class="mt-8 text-center text-sm">'
            f'<a class="font-semibold text-forest underline" href="{GOOGLE_REVIEWS_URL}" '
            f'rel="noopener noreferrer" target="_blank">Les alle anmeldelser på Google →</a></p>'
        )
    return f"""
    <section id="anmeldelser" class="reviews-section scroll-mt-28 py-16">
      <div class="mx-auto max-w-6xl px-4">
        <h2 class="font-display text-3xl text-forest">Tilbakemeldinger fra kunder</h2>
        <p class="review-badge mt-4">
          {star_row()}
          {google_g_icon()}
          <span>5,0 av 5 – 19 anmeldelser på Google</span>
        </p>
        <div class="{grid_class} mt-8">{"".join(cards)}</div>
        {google_link}
      </div>
    </section>"""


def faq_section(faqs: list[tuple[str, str]]) -> str:
    return f"""
    <section class="bg-white py-16">
      <div class="mx-auto max-w-6xl px-4">
        <h2 class="font-display text-3xl text-forest">Ofte stilte spørsmål</h2>
        <div class="mt-6">{faq_html(faqs)}</div>
      </div>
    </section>"""


def client_logos_section() -> str:
    logos = (
        ("logo-bob.png", "BOB", 345, 184, "client-logo-bob"),
        ("logo-saso-eiendom.png", "SASO Eiendom", 448, 174, "client-logo-saso"),
        ("logo-frydenbo.png", "Frydenbø", 361, 91, "client-logo-frydenbo"),
        ("logo-malerfirma-monsen.png", "Malerfirma Monsen AS", 412, 101, "client-logo-monsen"),
    )
    items = "\n".join(
        (
            "          <li class=\"client-logo-item\">"
            f"<img src=\"/images/logos/{src}\" alt=\"{alt}\" width=\"{width}\" height=\"{height}\" "
            f"class=\"client-logo {css_class}\" loading=\"lazy\" decoding=\"async\" />"
            "</li>"
        )
        for src, alt, width, height, css_class in logos
    )
    return f"""
    <section class="client-logos" aria-labelledby="bedriftskunder-tittel">
      <div class="mx-auto max-w-6xl px-4">
        <h2 id="bedriftskunder-tittel" class="client-logos-title">NOEN AV VÅRE FORNØYDE BEDRIFTSKUNDER</h2>
        <ul class="client-logos-grid">
{items}
        </ul>
      </div>
    </section>"""


def kjemi_teknologi(*, kort: bool = False) -> str:
    punkt1 = (
        "Kjemien velges etter overflate og underlag."
        if kort
        else "Kjemien velges etter overflate og underlag. På fasade påføres den nedenfra og opp, og fasaden skylles ovenfra og ned før kjemien tørker inn. Arbeidet utføres bare over +5 °C."
    )
    punkt2 = (
        "Kjemisk takbehandling blir liggende på taksteinen og skylles ikke av."
        if kort
        else "Kjemisk takbehandling blir liggende på taksteinen og skylles ikke av. Den virker mot alger, lav og mose over tid. " + OMGIVELSER_VERN
    )
    punkt3 = (
        "Impregnering gjør tørre mineralske flater vannavvisende."
        if kort
        else "Impregnering utføres med Purewash NANO Protect 180 PRO på tørt mineralsk underlag ved temperatur over +5 °C, aldri på glass. Silanet trekker inn i porene og gjør dem vannavvisende. Materialet kan fortsatt tørke ut, fordi vanndamp slipper gjennom."
    )
    return f"""
        <div class="grid gap-4 lg:grid-cols-3">
          <article class="kjemi-point">
            <p class="kjemi-num">01</p>
            <h3 class="font-display mt-2 text-2xl text-forest">Tilpasset overflate og underlag</h3>
            <p class="mt-3 text-sm leading-7">{punkt1}</p>
          </article>
          <article class="kjemi-point">
            <p class="kjemi-num">02</p>
            <h3 class="font-display mt-2 text-2xl text-forest">Takbehandling som blir liggende</h3>
            <p class="mt-3 text-sm leading-7">{punkt2}</p>
          </article>
          <article class="kjemi-point">
            <p class="kjemi-num">03</p>
            <h3 class="font-display mt-2 text-2xl text-forest">Impregnering av mineralske flater</h3>
            <p class="mt-3 text-sm leading-7">{punkt3}</p>
          </article>
        </div>"""


def write_index() -> None:
    body = f"""
    <section class="hero-video" data-hero-video>
      <div class="hero-video-media" aria-hidden="true">
        <video class="hero-video-el" data-hero-video-el muted loop playsinline poster="{HERO_POSTER}" preload="none">
          <source src="{HERO_VIDEO_MP4}" type="video/mp4" media="(max-width: 767px)" />
          <source src="{HERO_VIDEO_MP4_DESKTOP}" type="video/mp4" />
        </video>
        <div class="hero-video-shade"></div>
      </div>
      <div class="hero-video-copy mx-auto w-full max-w-6xl px-4">
        <p class="hero-video-kicker">BERGEN · ØYGARDEN · ASKØY · SOTRA · BJØRNAFJORDEN · ALVER</p>
        <h1 class="font-display">TEKNISK BEVARING AV TAK OG FASADE</h1>
        <p class="hero-video-lead">Vi renser og beskytter eiendommen din med metode tilpasset overflate og underlag – dokumentert med foto før og etter. Skriv inn adressen din, så gir vi deg en ryddig vurdering.</p>
        {hero_search("generell")}
        <p class="hero-trust">KOSTNADSFRI VURDERING · 10 MILL. KR ANSVARSFORSIKRING · SVAR INNEN 1 VIRKEDAG</p>
        <p class="hero-drone">{KOSTNADSFRI_TEKST} Bestill <a href="/bestill?tjeneste=taksjekk">Tilstandskontroll Tak (Drone)</a> eller <a href="/bestill?tjeneste=takvakt">Årlig Takvakt</a>.</p>
      </div>
    </section>
    {trust_strip()}
    {bento()}
    <section class="about-split">
      <div class="about-dark px-4 py-16">
        <div class="mx-auto max-w-xl lg:ml-auto lg:mr-10">
          <p class="text-sm font-semibold uppercase tracking-[0.18em] text-cream/80">Fasaderen AS</p>
          <h2 class="font-display mt-2 text-3xl">Vi er Fasaderen AS</h2>
          <p class="mt-4 text-sm leading-7 text-cream/90">Fasaderen AS arbeider med teknisk eiendomsbevaring. Vi vurderer tak, fasade og uteområder ut fra underlag, fukt og begroing, og velger metode etter byggets tilstand.</p>
          <p class="mt-3 text-sm leading-7 text-cream/90">Arbeidet omfatter fasadevask, takvask og kjemisk takbehandling, mosefjerning, impregnering, vinduspuss og planlagt vedlikehold for privatboliger, borettslag, sameier og næringsbygg.</p>
          <p class="mt-3 text-sm leading-7 text-cream/90">Fasaderen AS holder til i Knarrevik. Sander Solberg er daglig leder. Benjamin Sellevold er driftssjef. Arbeidet vurderes etter underlag, begroing og tilkomst, og dokumenteres med foto.</p>
          <p class="mt-5 text-sm font-semibold">10 mill. kr ansvarsforsikring</p>
          <p class="mt-3 text-sm leading-6"><a class="font-semibold text-cream underline" href="/om-oss">Les mer om Fasaderen</a></p>
        </div>
      </div>
      <div class="about-light px-4 py-16">
        <div class="mx-auto max-w-xl lg:ml-10 lg:mr-auto">
          {photo("takvask-rodt-flermannstak-etter.jpg", "Rødt tak med takstein og takvinduer etter behandling, med skog og hus i bakgrunnen", pos="pos-upper", width=1200, height=1600)}
          <p class="mt-3 text-sm leading-6 text-muted">Rødt tak etter behandling.</p>
        </div>
      </div>
    </section>
    <section class="py-16">
      <div class="mx-auto grid max-w-6xl items-center gap-8 px-4 lg:grid-cols-2">
        <div>
          <p class="text-sm font-semibold uppercase tracking-[0.18em] text-teal-dark">HMS og fallsikring</p>
          <h2 class="font-display mt-2 text-3xl text-forest">Sikret arbeid i høyden</h2>
          <p class="mt-4 text-sm leading-7">Arbeid på tak og fasade utføres med fallsikring og tilkomst tilpasset bygget. Før oppstart vurderer vi underlag, høyde og ferdsel under arbeidsområdet.</p>
        </div>
        <div>
          {photo("hms-tekniker-rodt-tak-bergen.jpg", "Tekniker i fullt sikringsutstyr på bratt rødt tak i Bergen", pos="pos-upper", width=1350, height=1800)}
        </div>
      </div>
    </section>
    <section class="py-16">
      <div class="mx-auto grid max-w-6xl items-center gap-8 px-4 lg:grid-cols-2">
        <div>
          <p class="text-sm font-semibold uppercase tracking-[0.18em] text-teal-dark">Vestlandet</p>
          <h2 class="font-display mt-2 text-3xl text-forest">Problemet vi løser</h2>
          <p class="mt-4 text-sm leading-7">På Vestlandet gir mye nedbør gode vilkår for alger og mose på tak og fasader. Når begroingen holder på fukten, øker fuktopptaket i takstein, puss og treverk.</p>
          <p class="mt-3 text-sm leading-7">Vann som blir liggende i porøse materialer, kan fryse og gi frostsprengning over tid.</p>
        </div>
        <div>
          {photo_block("forside-problemet-begrodd-tak-mose.jpg", "Profilert takstein dekket av tykke gulgrønne moseputer, med snøfanger på tvers.", "Profilert tak med tykke moseputer og snøfanger.", width=1600, height=2134, pos="pos-center")}
        </div>
      </div>
    </section>
    <section class="py-16">
      <div class="mx-auto grid max-w-6xl items-center gap-8 px-4 lg:grid-cols-2">
        <div>
          <p class="text-sm font-semibold uppercase tracking-[0.18em] text-teal-dark">Metode</p>
          <h2 class="font-display mt-2 text-3xl text-forest">Risikoen ved feil metode</h2>
          <p class="mt-4 text-sm leading-7">Høytrykk kan åpne porene i takstein, puss og treverk. Vann kan presses inn, overflaten kan bli ruere, og ny begroing kan feste seg raskere. På isolerte pussystemer, Decra-granulat, belagte metallskjøter og eldre platetekking bruker vi aldri høytrykk.</p>
          <p class="mt-3 text-sm leading-7">Kontrollert lavtrykk og tilpasset kjemi reduserer den mekaniske belastningen på underlaget.</p>
        </div>
        <div>
          {compare_slider("fasade-flerebolig-for.jpg", "fasade-flerebolig-etter.jpg", "Platefasade på flerebolig før fasadevask", "Samme platefasade etter fasadevask", "Dra for å sammenligne fasaden før og etter", "Fasadevask – ekte før og etter på samme bygg.", width=1252, height=1600, eager=False)}
        </div>
      </div>
    </section>
    <section id="metoder" class="bg-white py-16">
      <div class="mx-auto max-w-6xl px-4">
        <p class="text-sm font-semibold uppercase tracking-[0.18em] text-teal-dark">Kjemi og teknologi</p>
        <h2 class="font-display mt-2 text-3xl text-forest">Kjemi og teknologi</h2>
        <p class="mt-3 max-w-3xl text-sm leading-7">Underlaget avgjør metoden.</p>
        <div class="mt-8">{kjemi_teknologi(kort=True)}</div>
        <p class="mt-5 text-sm leading-6"><a class="font-semibold text-forest underline" href="/kjemi-og-teknologi">Les mer om kjemi og teknologi</a></p>
        <div class="mt-8">
          <a href="/bestill" class="btn-ocher mt-5 inline-flex rounded-xl px-5 py-3 font-semibold">Start vurdering</a>
        </div>
        {audience_cards()}
        <p class="mt-5 text-sm leading-7">{TRYGGHET_TEKST}</p>
        <p class="mt-5 text-sm leading-6">{PRICE_NOTE}</p>
      </div>
    </section>
    <section class="py-16">
      <div class="mx-auto max-w-6xl px-4">
        <p class="text-sm font-semibold uppercase tracking-[0.18em] text-teal-dark">Styre og eiendom</p>
        <h2 class="font-display mt-2 text-3xl text-forest">Dokumentasjon for styrer og eiendom</h2>
        <p class="mt-3 max-w-3xl text-sm leading-7">Tilstandsvurderingen beskriver begroing og metodevalg. Fotodokumentasjonen viser flatene før og etter, slik at styret kan følge vedlikeholdet. 10 mill. kr i ansvarsforsikring.</p>
        <div class="mt-8 grid gap-6 lg:grid-cols-2">
          {photo_block("forside-dokumentasjon-naeringsfasade.jpg", "Næringsfasade med mørke felt, vindusrekker og kornete bånd under vinduene.", "Næringsfasade med mørke felt og vindusrekker.", frame="media-full", width=1600, height=2134, pos="pos-center")}
          {photo_block("utstyr-high-flow-softwash-rigg-fasaderen.jpg", "High Flow Systems softwash-rigg med doseringspanel og spesialutstyr brukt av Fasaderen AS.", "Utstyr og kapasitet", frame="media-landscape", pos="pos-center", width=1152, height=864)}
        </div>
      </div>
    </section>
    {reviews_section()}
    <section class="py-16">
      <div class="mx-auto max-w-6xl px-4">
        <div class="rounded-2xl bg-forest p-6 text-white sm:p-8">
          <h2 class="font-display text-3xl">Start vurderingen av adressen din</h2>
          <p class="mt-3 max-w-2xl text-sm leading-7 text-white/90">Start vurderingen, eller ring 55 59 05 55 om du heller vil snakke med oss.</p>
          <a href="/bestill" class="btn-ocher mt-5 inline-flex rounded-xl px-5 py-3 font-semibold">Skreddersy og bestill</a>
          <a href="/borettslag-og-sameie" class="mt-4 inline-flex rounded-xl border border-white/40 px-5 py-3 font-semibold text-white">Flere bygg / sameie</a>
        </div>
      </div>
    </section>
    {local_coverage("Fasadevask, takvask, mosefjerning, takrennerens og vinduspuss utføres etter vurdering av bygget.", full=True)}
    {faq_section(INDEX_FAQS)}
    {client_logos_section()}
    """
    page(
        filename="index.html",
        title="Fasadevask, takvask og utvendig vedlikehold i Bergen | Fasaderen AS",
        description=f"Fasaderen AS utfører fasadevask, takvask, mosefjerning, takrennerens og vinduspuss i {LOCAL_AREA}.",
        canonical=f"{SITE}/",
        active="/",
        service="generell",
        body=body,
        home=True,
        schema=[
            local_business(),
            {
                "@type": "Service",
                "name": "Utvendig vedlikehold",
                "provider": {"@id": f"{SITE}/#bedrift"},
                "areaServed": AREAS,
                "description": "Fasadevask, takvask og utvendig vedlikehold for boliger, borettslag, sameier og næringsbygg.",
            },
            faq_schema(INDEX_FAQS),
            crumbs([("Forside", f"{SITE}/")]),
        ],
    )


def service_shell(*, filename, path, title, description, h1, lead, service, cta, image, alt, intro, prices, faqs, extra="", pos="pos-mid", kicker="Bergen og omegn", local_focus="Tjenesten utføres etter tilstandsvurdering av bygget.", hero_width=1600, hero_height=1200, cta_href="", pris_tittel="Veiledende pris inkl. mva") -> None:
    price_html = price_box(prices, service, cta, href=cta_href, pris_tittel=pris_tittel) if prices else ""
    bento_html = bento() if filename in {"borettslag-og-sameie.html", "naeringsbygg.html"} else ""
    spec_html = spec_box(SPECS[filename], service, pris_label=pris_tittel) if filename in SPECS else ""
    body = f"""
    {page_hero(image, alt, kicker, h1, lead, pos, hero_width, hero_height)}
    {trust_strip()}
    {bento_html}
    {spec_html}
    <section class="py-16">
      <div class="mx-auto grid max-w-6xl gap-10 px-4 lg:grid-cols-[1.15fr_0.85fr]">
        <div>
          <h2 class="font-display text-3xl text-forest">Metode</h2>
          <div class="mt-4 space-y-3 text-sm leading-7">{intro}</div>
        </div>
        {price_html}
      </div>
    </section>
    {extra}
    {reviews_section()}
    {faq_section(faqs)}
    """
    page(
        filename=filename,
        title=title,
        description=description,
        canonical=f"{SITE}{path}",
        active=path,
        service=service,
        body=body,
        schema=[
            local_business(),
            {"@type": "Service", "name": h1, "provider": {"@id": f"{SITE}/#bedrift"}, "areaServed": AREAS, "description": description},
            faq_schema(faqs),
            crumbs([("Forside", f"{SITE}/"), (h1, f"{SITE}{path}")]),
        ],
    )


def write_services() -> None:
    service_shell(
        filename="taksjekk.html",
        path="/taksjekk",
        title="Tilstandskontroll Tak med drone i Bergen | Fasaderen AS",
        description=f"Tilstandskontroll Tak (Drone) med tidsstemplet trafikklysrapport og dronebilder. Fra 990 kr inkl. mva. Fasaderen AS i {LOCAL_AREA}.",
        h1="Tilstandskontroll Tak (Drone)",
        lead="Tilstandskontroll Tak (Drone) er et ferdig dokumentasjonsprodukt. Du får en tidsstemplet 1-sides trafikklysrapport og 5–8 høyoppløste dronebilder av pipe, kilrenner, møne, takrenner og takstein, klar for Boligmappa eller styreprotokoll. Fra 990 kr inkl. mva.",
        service="taksjekk",
        cta="Bestill Tilstandskontroll Tak",
        cta_href="/bestill?tjeneste=taksjekk",
        image="taksjekk-drone-oversikt.jpg",
        alt="Droneoversikt over mørkt tak med mose og begroing",
        hero_width=1320,
        hero_height=990,
        local_focus="Dronekontroll og kjemisk takbehandling utføres fra Valavegen 50 i Knarrevik for bygg i Bergen, Askøy, Sotra, Øygarden, Bjørnafjorden og Alver.",
        intro=f"""
          <p>Tilstandskontroll Tak (Drone) er visuell utvendig dronekontroll av synlige takflater.</p>
          <p>Du får 5–8 høyoppløste dronebilder av pipe, kilrenner, møne, takrenner og takstein, og en tidsstemplet 1-sides trafikklysrapport med grønt, gult eller rødt. Materialet er klart for Boligmappa eller styreprotokoll.</p>
          <p>Full Tilstandsrapport er et annet produkt enn dronekontrollen. <a class="underline" href="#vilkar">Se priser og vilkår</a>.</p>
          <p>{HOYTRYKK_TAK_TEKST}</p>
        """,
        prices=[
            "Tilstandskontroll Tak (Drone): fra 990 kr inkl. mva",
            "<a class=\"underline\" href=\"#vilkar\">Se priser og vilkår</a>",
        ],
        faqs=[
            ("Skylles taket etter kjemisk takbehandling?", "Nei. Behandlingen blir liggende på taksteinen for å virke mot alger, lav og mose, og skylles ikke av. Takrenner, nedløp, beslag, glass, fasade og vegetasjon fuktes, skylles og beskyttes med nøytraliserende kjemi under arbeidet."),
            ("Hvorfor brukes ikke høytrykk på taket?", "Høytrykk sliter på overflaten av taksteinen, åpner porene og kan forskyve eller skade stein. På tak med steinbelagte stålplater kan høytrykk løsne granulatet. Kjemisk behandling virker på begroingen uten å slite på overflaten."),
            ("Hvordan beskyttes hagen og fasaden?", "Planter i området der vannet renner ned, fuktes før, under og etter arbeidet. Fasade, glass og beslag fuktes, skylles og beskyttes med nøytraliserende kjemi. Avrenningen kontrolleres."),
            ("Blir taket fritt for mose i mange år?", "Behandlingen virker mot eksisterende alger, lav og mose. Se <a class=\"underline\" href=\"/kjemi-og-teknologi#varighet\">ny vekst i bergensklimaet</a>."),
            ("Er mose på taket skadelig?", "Mose holder på vann. Fukt i porene er en del av frostbelastningen på takstein. Moseputer kan også løfte eller forskyve stein over tid."),
            ("Hva koster takvask i Bergen?", "Kjemisk takbehandling og Tilstandskontroll Tak har veiledende priser. <a class=\"underline\" href=\"#vilkar\">Se priser og vilkår</a>."),
            ("Hva ser dere etter ved en taksjekk?", "Vi ser på type tekking, begroing, knekte eller forskjøvne stein, beslag, gjennomføringer, renner og nedløp. Funn dokumenteres med foto."),
            ("Må taket sjekkes før impregnering eller takfornying?", "Ja. Underlaget må være kjent, fast og egnet. Skader på stein, beslag eller renner bør være kjent før overflaten behandles."),
            ("Får jeg en rapport?", "Ja. Tilstandskontroll Tak (Drone) gir en tidsstemplet 1-sides trafikklysrapport med grønt, gult eller rødt, og 5–8 høyoppløste dronebilder av pipe, kilrenner, møne, takrenner og takstein. Dokumentasjonen er klar for Boligmappa eller styreprotokoll."),
            ("Hva er forskjellen på dronekontroll og Tilstandsrapport?", "Tilstandskontroll Tak (Drone) er visuell utvendig kontroll av synlige overflater. Full Tilstandsrapport er et annet produkt. <a class=\"underline\" href=\"#vilkar\">Se priser og vilkår</a>."),
            ("Når bør taket kontrolleres?", "Beste sesong er sen høst i oktober og november, og tidlig vår i mars og april. Om høsten er løvfall ferdig og vinteren ikke i gang. Om våren kan frost, snølast og vinterskader ses før ny vekstsesong."),
        ],
        extra=f"""
    <section class="bg-white py-16">
      <div class="mx-auto max-w-6xl px-4">
        <h2 class="font-display text-3xl text-forest">Dette får du i dokumentasjonen</h2>
        <p class="mt-3 max-w-3xl text-sm leading-7">Dronekontrollen er en visuell kontroll av taket utenfra. Trenger du fuktmåling og en grundigere vurdering, velger du Tilstandsrapport.</p>
        <div class="mt-5 flex flex-wrap gap-3">
          <a href="/bestill?tjeneste=taksjekk" class="btn-ocher rounded-xl px-5 py-3 font-semibold">Bestill Tilstandskontroll Tak</a>
          <a href="/bestill?tjeneste=takvakt" class="rounded-xl border border-forest/20 px-5 py-3 font-semibold text-forest">Start Årlig Takvakt</a>
        </div>
      </div>
    </section>
    <section id="vilkar" class="scroll-mt-28 py-16">
      <div class="mx-auto max-w-6xl px-4">
        <h2 class="font-display text-3xl text-forest">Priser og vilkår</h2>
        <div class="spec-box mt-6">
          <table class="spec-table">
            <tbody>
              <tr><th scope="row">Samkjøring i bydelen</th><td>990 kr inkl. mva</td></tr>
              <tr><th scope="row">Enkeltstående kontroll, standard</th><td>1 490 kr inkl. mva</td></tr>
              <tr><th scope="row">Enkeltstående kontroll, utvidet fotorapport</th><td>1 790 kr inkl. mva</td></tr>
              <tr><th scope="row">Årlig Takvakt, privat enebolig</th><td>1 190 kr/år inkl. mva</td></tr>
              <tr><th scope="row">Årlig Takvakt, sameie eller borettslag</th><td>3 500–3 900 kr/år inkl. mva</td></tr>
              <tr><th scope="row">Årlig Takvakt, større anlegg</th><td>4 500–4 900 kr/år inkl. mva</td></tr>
              <tr><th scope="row">Tilstandsrapport, bolig</th><td>2 500 kr inkl. mva</td></tr>
              <tr><th scope="row">Tilstandsrapport, sameie, borettslag og næring</th><td>{TILSTAND_FELLES}</td></tr>
              <tr><th scope="row">Kjemisk takbehandling</th><td>Fra 125 kr/m² inkl. mva</td></tr>
              <tr><th scope="row">Rabatt</th><td>Tilstandskontroll Tak (Drone) og Årlig Takvakt har 0 % rabatt. Samkjøringsrabatt gjelder ikke disse linjene.</td></tr>
              <tr><th scope="row">Fratrekk for dronekontroll</th><td>Hele kontrollprisen trekkes fra ved bestilling av takjobb over 15 000 kr inkl. mva etter rabatt, innen 60 dager. Gjelder ikke takrennerens alene. Fratrekket gjelder dronekontrollen, ikke full Tilstandsrapport.</td></tr>
              <tr><th scope="row">Årlig Takvakt</th><td>Avtalevarighet 12 måneder. Fornyes for nye 12 måneder med mindre den sies opp skriftlig på e-post til post@fasaderen.no før fornyelse.</td></tr>
              <tr><th scope="row">Angrerett</th><td>Forbruker har 14 dagers angrerett. Vilkårene vises før bestilling.</td></tr>
              <tr><th scope="row">Utførelse</th><td>Utføres i neste oppsatte rute i bydelen, tidspunkt etter værforhold (vår mars–april / høst oktober–november for Årlig Takvakt).</td></tr>
            </tbody>
          </table>
        </div>
      </div>
    </section>
    <section class="bg-white py-16">
      <div class="mx-auto max-w-6xl px-4">
        <h2 class="font-display text-3xl text-forest">Fem grunner til å bestille kontrollen</h2>
        <ol class="mt-4 list-decimal space-y-3 pl-5 text-sm leading-7">
          <li>Du får et ferdig dokument: tidsstemplet 1-sides trafikklysrapport og 5–8 høyoppløste dronebilder.</li>
          <li>Bildene viser pipe, kilrenner, møne, takrenner og takstein, og kan legges i Boligmappa eller styreprotokoll.</li>
          <li>Synlige avvik på overflaten kan følges opp før de utvikler seg videre.</li>
          <li>Fratrekk for kontrollprisen står under <a class="underline" href="#vilkar">pris og vilkår</a>.</li>
          <li>Årlig Takvakt gir fast årlig kontroll med daterte bilder for privatbolig, sameie, borettslag og større anlegg.</li>
        </ol>
        <h3 class="font-display mt-8 text-2xl text-forest">Beste sesong</h3>
        <p class="mt-3 max-w-3xl text-sm leading-7">Sen høst i oktober og november: løvfall er ferdig, renner og kilrenner kan ses før frost, og taket kan dokumenteres før snø og is.</p>
        <p class="mt-3 max-w-3xl text-sm leading-7">Tidlig vår i mars og april: etter vinteren kan frostsprengte eller forskjøvne stein, løse beslag og tette renner ses, før ny vekstsesong og før takarbeid over +5 °C.</p>
      </div>
    </section>
    <section class="py-16">
      <div class="mx-auto max-w-6xl px-4">
        <h2 class="font-display text-3xl text-forest">Forsikring og tilsyn</h2>
        <p class="mt-3 max-w-3xl text-sm leading-7">Daterte dronebilder dokumenterer jevnlig tilsyn og tilstand før eventuell skade, og hjelper eier å oppdage synlige skader tidlig.</p>
        <p class="mt-3 max-w-3xl text-sm leading-7"><a class="underline" href="#vilkar">Se priser og vilkår</a>.</p>
      </div>
    </section>
    <section class="bg-white py-16">
      <div class="mx-auto max-w-3xl px-4">
        <h2 class="font-display text-3xl text-forest">Kjemi og teknologi</h2>
        <p class="mt-3 text-sm leading-7">Kjemisk takbehandling, takvask og mosefjerning er beskrevet på siden om kjemi og teknologi.</p>
        <p class="mt-3 text-sm leading-6"><a class="font-semibold text-forest underline" href="/kjemi-og-teknologi">Les mer om kjemi og teknologi</a></p>
      </div>
    </section>
    <section class="py-16">
      <div class="mx-auto max-w-6xl px-4">
        <h2 class="font-display text-3xl text-forest">Tak, renner og oversikt</h2>
        <p class="mt-3 max-w-3xl text-sm leading-7">Den visuelle vurderingen ser på begroing, vannveier og detaljer på taket. Bildene under viser rene utsnitt fra taksjekk og takrenner.</p>
        <div class="mt-8 grid gap-6 lg:grid-cols-2">
          {photo_need("Gjengrodd kilrenne")}
          {photo_block("taksjekk-mose-mot-takrenne.jpg", "Mose i fugene på flate, rektangulære takplater, med knekt plate ved kanten mot takrennen.", "Mose mot takrenne.", width=1600, height=2134, pos="pos-center")}
        </div>
        <div class="mt-8 grid gap-6 lg:grid-cols-2">
          {photo_block("taksjekk-sprukket-takstein-monestein.jpg", "Nærbilde fra takkontroll som avdekker en sprukket betongtakstein rett under mønesteinen, med Fasaderen AS sin utstyrsrigg i gårdsplassen under.", "Sprukket takstein under mønesteinen", width=750, height=1000, pos="pos-center")}
          {photo_block("taksjekk-montering-moneband-takstein.jpg", "Tekniker fra Fasaderen AS monterer ventilert mønebånd langs mønet på taksteinstak under taksjekk og utbedring.", "Utbedring og sikring av møne med ventilert mønebånd.", width=1392, height=1856, pos="pos-50-25")}
        </div>
      </div>
    </section>
    <section class="bg-white py-16">
      <div class="mx-auto max-w-6xl px-4">
        <h2 class="font-display text-3xl text-forest">Dette avdekker vi før det blir dyrt</h2>
        <p class="mt-3 max-w-3xl text-sm leading-7">Den visuelle overflatevurderingen ser etter knekt eller sprukket mønepanne, tette renner, pipehatt som er blåst av, råtne lekter og lav- og mosevekst.</p>
        <div class="mt-8 grid gap-6 sm:grid-cols-2 lg:grid-cols-3">
          {photo_block("taksjekk-los-monepanne.jpg", "Knekt/sprukket mønepanne", "Knekt/sprukket mønepanne", pos="pos-upper")}
          {photo_block("taksjekk-forskjovet-monepanne-mose.jpg", "Forskjøvet mønepanne med kraftig mosevekst og åpen glippe under mønet", "Forskjøvet mønepanne med kraftig mosevekst og åpen glippe under mønet", width=1068, height=1600, pos="pos-upper")}
          {photo_block("taksjekk-mose-tett-takrenne.jpg", "Tak med kraftig mose og takrenne full av løv.", "Tett takrenne", width=1600, height=2134, pos="pos-center")}
          {photo_need("Pipehatten er blåst av")}
          {photo_block("taksjekk-ratne-lekter.jpg", "Råtne lekter og fuktskade på undertak", "Råtne lekter og fuktskade på undertak")}
          {photo_block("taksjekk-rodt-tak-lav-pipehatt.jpg", "Rødt tak med kornet overflate, høy pusset pipe og kraftig lav- og mosevekst.", "Kraftig lav- og mosevekst på rødt tak.", pos="pos-upper")}
          {photo_block("hms-bratt-tak-sele.jpg", "Arbeid på bratt tak med fallsikring", "Sikret arbeid i høyden", pos="pos-upper")}
        </div>
      </div>
    </section>
        """,
    )

    service_shell(
        filename="takrennerens.html",
        path="/takrennerens",
        title="Takrennerens og nedløp i Bergen | Fasaderen AS",
        description=f"Takrennerens fra 50 kr/lm inkl. mva, minstepris 2 500 kr inkl. mva. Fasaderen AS i {LOCAL_AREA}.",
        h1="Takrennerens",
        lead="Vi renser takrenner og nedløp slik at vann ledes bort fra bygget. Tette renner gir fukt i gesims, fasade og grunnmur.",
        service="takrennerens",
        cta="Be om kostnadsfri vurdering",
        image="taksjekk-tett-takrenne.jpg",
        alt="Takrenne fylt med barnåler og løv",
        local_focus="Vi tømmer takrenner og kontrollerer nedløp i Bergen, Askøy, Sotra, Øygarden, Bjørnafjorden og Alver, med utgangspunkt i Valavegen 50 i Knarrevik.",
        intro=f"""
          <p>Renner og nedløp tømmes for løv, mose og slam. Deretter kontrolleres gjennomløpet i nedløpene, og rennene skylles. Rennefall, skjøter, fester og utløp kontrolleres. Skader dokumenteres med foto.</p>
          <p>Etter kjemisk takbehandling fuktes, skylles og beskyttes takrenner og nedløp med nøytraliserende kjemi. Død mose som havner i rennene, fjernes slik at nedløpene ikke tettes.</p>
          <p>Rens kan gjøres i mildt, frostfritt vær.</p>
        """,
        prices=[
            "Takrennerens: fra 50 kr/lm inkl. mva",
            "Minstepris: 2 500 kr inkl. mva",
            "Reparasjon av renner og nedløp: prises etter digital vurdering eller befaring",
        ],
        faqs=[
            ("Hva koster rens av takrenner i Bergen?", "Veiledende pris er fra 50 kr/lm inkl. mva, med minstepris 2 500 kr inkl. mva."),
            ("Hvorfor bør takrennene renses jevnlig i Bergen?", "Mye nedbør gjør at løv og mose raskt tetter renner og nedløp. Når vannet renner over kanten, fuktes fasaden under, og det kan gi begroing og fuktskader."),
            ("Hva skjer med rennene etter kjemisk takbehandling?", "Takrenner og nedløp fuktes, skylles og beskyttes med nøytraliserende kjemi. Mose som løsner fra taket, fjernes fra rennene slik at nedløpene ikke tettes."),
            ("Kan tette renner gi fukt i kjelleren?", "Hvis nedløpet er tett eller leder vann mot grunnmuren, kan vann samle seg langs bygget. Vi kontrollerer hvor nedløpene ender, og dokumenterer avvik."),
            ("Reparerer dere skadde renner?", "Vi renser og kontrollerer renner og nedløp, og dokumenterer skader med foto. Reparasjon vurderes og avtales separat."),
            ("Kan takrenner renses fra bakken?", "Der høyden og plassen tillater det, renses rennene med teleskop eller lift fra bakken. Tilkomst avklares før tilbud."),
        ],
        extra=f"""
    <section class="py-4 pb-16">
      <div class="mx-auto max-w-6xl px-4">
        <h2 class="font-display text-3xl text-forest">Tette renner og vannveier</h2>
        <div class="mt-8 grid gap-6 lg:grid-cols-3">
          {photo_block("takrenne-bygard-mose-snofanger.jpg", "Mose bak snøfangere og ned mot takrenne på bygård", "Mose mot takrenne på bygård", width=1350, height=1800)}
          {photo_block("takrenne-kilrenne-gjengrodd.jpg", "Gjengrodd kilrenne med stående vann", "Gjengrodd kilrenne", width=1350, height=1800)}
          {photo_block("takrennerens-karbonstang-trekledning-bolig.jpg", "Teleskopisk karbonstang fra Fasaderen AS i bruk fra bakken ved takrenne og trekledning på bolighus.", "Karbonstang fra bakken", width=864, height=1152, pos="pos-center")}
        </div>
        <p class="mt-8 max-w-3xl text-sm leading-7">{AERLIG_SVAR}</p>
      </div>
    </section>
        """,
    )

    service_shell(
        filename="fasadevask.html",
        path="/fasadevask",
        title="Fasadevask og husvask i Bergen, Askøy og Sotra | Fasaderen AS",
        description=f"Fasadevask og husvask fra 49 kr/m² inkl. mva, minstepris 5 000 kr inkl. mva. Fasaderen AS i {LOCAL_AREA}.",
        h1="Fasadevask",
        lead="Fasadevask og husvask med pH-kalibrert overflatekjemi og kontrollert lavtrykk. Fra 49 kr/m² inkl. mva, minstepris 5 000 kr inkl. mva.",
        service="fasadevask",
        cta="Be om kostnadsfri vurdering",
        image="fasadevask-lift-hms-naerbilde-naeringsbygg.jpg",
        alt="Fasadevask fra lift med Fasaderen-logo på kurven",
        pos="pos-upper",
        local_focus="Fra Valavegen 50 i Knarrevik behandler vi fasader med kontrollert lavtrykk i Bergen, Askøy, Sotra, Øygarden, Bjørnafjorden og Alver.",
        intro=f"""
          <p>Underlaget bestemmer metode og kjemi. Trekledning, pusset fasade, betong, tegl, stålplater og belagt aluminium vurderes hver for seg. Ved usikkert underlag legger vi et prøvefelt.</p>
          <p>Kjemien påføres nedenfra og opp, og fasaden skylles ovenfra og ned før kjemien tørker inn. Vi bruker aldri høytrykk på isolerte pussystemer, Decra-granulat, belagte metallskjøter eller eldre platetekking.</p>
          <p>På PVDF-belagt aluminium brukes ikke alkalisk kjemi uten skriftlig FDV-grunnlag. Impregnering av mineralske flater kan avtales etter vask, og prises da etter digital vurdering eller befaring.</p>
          <p>Arbeidet utføres bare over +5 °C, og uten direkte sollys på våte fasadeflater.</p>
        """,
        prices=[
            "Fasadevask: fra 49 kr/m² inkl. mva",
            "Minstepris fasadevask: 5 000 kr inkl. mva",
            "Impregnering etter fasadevask: prises etter digital vurdering eller befaring",
            "Vinduspuss 0–8 m: 70 kr/vindu inkl. mva",
            "Vinduspuss 8–15 m: 90 kr/vindu inkl. mva",
            "Vinduspuss 15–21 m: 105 kr/vindu inkl. mva",
            "Minstepris vinduspuss alene: 1 900 kr inkl. mva",
            "10 % rabatt på vinduspuss kun ved samtidig fasadevask",
            "Sprosser: +50 %",
            "Vanskelig tilkomst: +50 %, ikke stablet med høyde",
            LIFT_FASADE,
        ],
        faqs=[
            ("Hva er forskjellen på fasadevask med lavtrykk og høytrykkspyling?", "Ved lavtrykk gjør den pH-kalibrerte overflatekjemien arbeidet. Den virker på alger, mose og sopp i overflaten, og skylles deretter av med kontrollert lavtrykk. Høytrykk fjerner det synlige belegget mekanisk, men kan slite på puss, treverk og maling, presse vann inn bak kledning og åpne porene i overflaten."),
            ("Hvilken kjemi brukes på fasaden?", "Det avhenger av underlag og type smuss. Biologisk vekst som alger, mose og svertesopp behandles med et oksiderende virkestoff. Sot og trafikkfilm behandles med et alkalisk middel tilpasset underlaget. Underlaget vurderes alltid først, og det legges et prøvefelt før oppstart."),
            ("Kan fasadevask skade vinduer eller beslag?", "Ved klorbasert kjemi er fukting, skylling og nøytralisering av glass og metall fast rutine. Kjemi som får tørke inn, kan gi merker på glass og aluminium. Derfor arbeider vi i små seksjoner og skyller før kjemien tørker."),
            ("Når på året kan fasaden vaskes?", "Kjemisk behandling utføres når temperaturen er over +5 °C. Vi unngår direkte sol på våt kjemi og sterk vind ved sprøyting."),
            ("Blir fasaden fri for begroing i mange år?", "Behandlingen fjerner eksisterende begroing. Se <a class=\"underline\" href=\"/kjemi-og-teknologi#varighet\">ny vekst i bergensklimaet</a>."),
            ("Hva koster fasadevask i Bergen?", "Veiledende pris er fra 49 kr/m² inkl. mva, med minstepris 5 000 kr inkl. mva."),
            ("Kan fasadevask og vindusvask gjøres i samme oppdrag?", "Ja. Vinduspuss koster 70, 90 eller 105 kr per vindu inkl. mva etter høyde. Sprosser gir +50 %. Vanskelig tilkomst gir +50 % og stables ikke med høyde. " + LIFT_VINDU + " 10 % rabatt på vinduspuss gjelder kun ved samtidig fasadevask. Minstepris når vinduspuss bestilles alene er 1 900 kr inkl. mva."),
        ],
        extra=f"""
    <section class="py-4 pb-16">
      <div class="mx-auto max-w-6xl px-4">
        <h2 class="font-display text-3xl text-forest">Før og etter fra samme vinkel</h2>
        <div class="mt-8 max-w-3xl">
            {compare_slider("fasadevask-trehus-for.jpg", "fasadevask-trehus-etter.jpg", "Bergensk trehus før fasadevask, med grønske på kledning og vinduskarmer", "Samme bergenske trehus etter fasadevask, fotografert fra samme vinkel", "Dra for å sammenligne trehuset før og etter", "Fasadevask – ekte før og etter på samme bygg. Bergen-trehuset er kun vasket, ikke malt.", width=824, height=1030, eager=False)}
        </div>
      </div>
    </section>
    <section class="bg-white py-16">
      <div class="mx-auto max-w-6xl px-4">
        <h2 class="font-display text-3xl text-forest">Betong, trekledning og inngangsparti</h2>
        <div class="mt-8">
          <figure>
            {photo_full("fasadevask-betonghjorne-5050.jpg", "Samme betongfasade i overgangssonen: venstre side etter pH-tilpasset overflatebehandling, høyre side ubehandlet", width=1583, height=1800)}
            <figcaption class="ba-caption">Samme betongfasade i overgangssonen: venstre side etter pH-tilpasset overflatebehandling, høyre side ubehandlet.</figcaption>
          </figure>
        </div>
        <div class="mt-10">
          {pair_block("fasadevask-trekledning-30min-for.jpg", "Hvit trekledning før overflatebehandling, med grønske og overflatevekst", "fasadevask-trekledning-30min-etter.jpg", "Hvit trekledning etter kontrollert lavtrykksbehandling", "Hvit trekledning før og etter vask med kontrollert lavtrykk.", width=1350, height=1800, right_width=768, right_height=1024)}
        </div>
        <div class="mt-10">
          <figure>
            <div class="pair-grid">
              {photo_need("Før")}
              {photo_need("Etter")}
            </div>
            {pair_need_caption("Betong med frilagt singel før og etter behandling.")}
          </figure>
        </div>
        <div class="mt-10 grid gap-8 lg:grid-cols-2 lg:items-center">
          {photo("fasadevask-softwash-slangetrommel-rigg.jpg", "Nærbilde av elektrisk softwash-slangetrommel med kjemikaliebestandig lavtrykksslange og vanntanker på utstyrsriggen.", pos="pos-center", width=864, height=1152)}
          <div>
            <h3 class="font-display text-2xl text-forest">Slangetrommel og dosering</h3>
            <p class="mt-3 text-sm leading-7">Softwash-slangen ligger på elektrisk slangetrommel. Vanntankene står på samme rigg. Doseringen stilles før påføring.</p>
          </div>
        </div>
        <div class="mt-10 grid gap-6 lg:grid-cols-3">
          {photo_block("fasadevask-bygard-pussfasade-mose-gesims.jpg", "Historisk murgård med pussfasade, stukkatur og mose på gesimsen som krever softwash-behandling.", "Pussfasade og gesims", width=864, height=1152, pos="pos-center")}
          {photo_block("fasadevask-karbonstang-softwash-dyse-betong-gesims.jpg", "Karbonstang med flerdysesystem i bruk ved softwash-påføring oppunder en mosebegrodd betonggesims i en trang bakgård.", "Karbonstang og dyse i bakgård", width=864, height=1152, pos="pos-center")}
          {photo_block("fasadevask-enebolig-trekledning-sprossevinduer.jpg", "Nyvasket norsk enebolig med lys trekledning, hvite sprossevinduer, rent rødt tak og nyskylt steinplatting.", "Nyvasket enebolig", width=1392, height=1856, pos="pos-50-40")}
        </div>
      </div>
    </section>
    <section id="vinduspuss" class="bg-white py-16">
      <div class="mx-auto grid max-w-6xl items-center gap-8 px-4 lg:grid-cols-2">
        <div>
          <h2 class="font-display text-3xl text-forest">Vinduspuss</h2>
          <p class="mt-3 text-sm leading-7">Glass og rekkverk rengjøres med avionisert rentvann. Fra bakken brukes teleskopstang der høyden tillater det.</p>
          <p class="mt-3 text-sm leading-6"><a class="font-semibold text-forest underline" href="/vinduspuss">Les mer om vinduspuss</a></p>
        </div>
        <div class="mx-auto w-full max-w-md">
          {photo("vindusvask-teleskopstang-naeringsbygg.jpg", "Vinduspuss med teleskopstang på næringsbygg", pos="pos-upper", width=1012, height=1800)}
        </div>
      </div>
    </section>
    <section class="py-8 pb-16">
      <div class="mx-auto max-w-6xl px-4">
        <p class="max-w-3xl text-sm leading-7">{AERLIG_SVAR}</p>
      </div>
    </section>
        """,
    )

    service_shell(
        filename="takfornying.html",
        path="/takfornying",
        title="Takfornying av eksisterende takstein i Bergen | Fasaderen AS",
        description=f"Takfornying med Gjøco Taksteinolje er Premium Care. Vask og overflatebehandling av eksisterende takstein, ikke omtekking. Fra 550 kr/m² inkl. mva. Fasaderen AS i {LOCAL_AREA}.",
        h1="Takfornying",
        lead="Takfornying er vask og overflatebehandling av eksisterende takstein, ikke omtekking. Når taket er rent og helt tørt, påføres to strøk Gjøco Taksteinolje. Takfornying med Gjøco Taksteinolje er Premium Care. Fra 550 kr/m² inkl. mva.",
        service="takfornying",
        cta="Be om kostnadsfri vurdering",
        image="takfornying-hus-ferdig.jpg",
        alt="Ferdig takfornying med mørk taksteinolje på enebolig",
        local_focus="Fra Valavegen 50 i Knarrevik fornyer vi takstein i Bergen, Askøy, Sotra, Øygarden, Bjørnafjorden og Alver.",
        intro=f"""
          <p>I markedet brukes ordet takfornying både om overflatebehandling og om nytt tak. Hos Fasaderen er takfornying vask og overflatebehandling av eksisterende takstein. Vi bytter ikke taket.</p>
          <p>Taket rengjøres for begroing og løst materiale. Oljen gir taket ny farge og en vannavvisende overflate. Underlaget vurderes visuelt før tilbud. Sprukne stein, dårlige beslag eller svikt i undertak må avklares først.</p>
          <p>Purewash NANO Protect 180 PRO: 60 kr/m² inkl. mva. SurfaPore C (Roofcare): pris etter digital vurdering.</p>
        """,
        prices=[
            "Premium Care, takfornying med Gjøco Taksteinolje: fra 550 kr/m² inkl. mva",
            "Purewash NANO Protect 180 PRO: 60 kr/m² inkl. mva. SurfaPore C (Roofcare): pris etter digital vurdering.",
            "Utskifting av ødelagt takstein: prises etter digital vurdering",
        ],
        faqs=[
            ("Hva inngår i takfornying?", "Taket rengjøres for begroing og løst materiale. Deretter påføres to strøk Gjøco Taksteinolje. Dette er Premium Care."),
            ("Er takfornying det samme som omtekking eller nytt tak?", "Nei. Takfornying hos Fasaderen er vask og overflatebehandling av eksisterende takstein. Omtekking og nytt tak er et annet tiltak, og vurderes når stein, beslag eller undertak ikke egner seg for overflatebehandling."),
            ("Hvorfor må taket være tørt før oljen påføres?", "Fukt i steinen hindrer oljen i å trekke inn og feste seg. Dugg, rim eller regn på våt eller halvtørr olje kan gi matte skjolder. Derfor legges oljen bare på tørt underlag ved minst +5 °C."),
            ("Hindrer takfornying ny mose?", "Oljen inneholder et middel som motvirker vekst av svertesopp, grønske og alger i overflaten. Se <a class=\"underline\" href=\"/kjemi-og-teknologi#varighet\">ny vekst i bergensklimaet</a>."),
            ("Kan takfornying gjøres sent på høsten i Bergen?", "Det krever et tørt værvindu med minst +5 °C i luft og underlag, og taket må være helt tørt. I perioder med mye nedbør kan arbeidet måtte flyttes til en tørrere periode."),
            ("Hva koster takfornying i Bergen?", "Premium Care, takfornying med Gjøco Taksteinolje, har veiledende pris fra 550 kr/m² inkl. mva."),
            ("Hvilke tak egner seg for takfornying?", "Betongtakstein og tegl der overflaten er falmet, porøs eller begrodd, og der stein, møne og beslag er faste nok til behandling. Underlaget vurderes før tilbud."),
        ],
        extra=f"""
    <section class="py-4 pb-16">
      <div class="mx-auto max-w-6xl px-4">
        {compare_slider("takfornying-brunt-for.jpg", "takfornying-svart-etter.jpg", "Slitt brunt betongtak før takfornying", "Samme hus etter takfornying", "Dra for å sammenligne taket før og etter takfornying", "Premium Care med Gjøco Taksteinolje – ekte før og etter på samme bygg.", width=1188, height=891, wide=True, eager=False)}
        <div class="mt-10">
          {pair_block("takfornying-pipe-for.jpg", "Slitt takstein, mose og slitt tetting ved pipefoten før takfornying", "takfornying-pipe-etter.jpg", "Nymalt sort tak, malt pipe og ny tett krage rundt pipefoten", "Tak og pipe før og etter takfornying. Bildene er tatt i ulikt vær og vises side om side.", left_label="Før: slitt takstein, mose og slitt tetting ved pipefoten", right_label="Etter: nymalt sort tak, malt pipe og ny tett krage rundt pipefoten", width=832, height=1109, right_width=1200, right_height=1600, pos="pos-top")}
        </div>
        <div class="mt-10">
          {pair_block("hero-fjordhus-for.jpg", "Hus ved fjorden før takfornying, med brun takstein", "hero-fjordhus-etter.jpg", "Hus ved fjorden etter takfornying, med mørk takstein", "Hus ved fjorden før og etter takfornying. Bildene er tatt fra ulike vinkler og i ulikt vær, og vises side om side.", width=1200, height=1600)}
        </div>
        <div class="mt-10 grid gap-6 lg:grid-cols-2">
          {photo_block("takbehandling-skum-betongtakstein-bergen.jpg", "Aktiv kjemisk takbehandling med skum på betongtakstein i Bergen, sett fra mønet med Fasaderen AS sin softwash-rigg i gårdsplassen under.", "Kjemisk takbehandling", width=750, height=1000, pos="pos-50-60")}
          {photo_block("takfornying-takvask-fallsikring-vestland.jpg", "Tekniker fra Fasaderen AS i fullt fallsikringsutstyr, hørselsvern og synlighetstøy under grundig takvask av betongtakstein i vestlandsvær.", "Grundig takvask med fullt fallsikringsutstyr og sikker metode i høyden.", width=1392, height=1856, pos="pos-50-28")}
        </div>
        <div class="mt-10 grid gap-6 lg:grid-cols-2">
          {photo_block("takfornying-detalj-telt.jpg", "Detalj fra takfornying med avdekking", "Avdekking under takfornying", width=1200, height=1600, pos="pos-upper")}
          {photo_block("takfornying-ferdig-morkt-tak.jpg", "Tak der venstre flate er behandlet mørk og høyre flate fortsatt er brun, med piper og uteplass.", "Tak under takfornying.", width=1350, height=1800, pos="pos-upper")}
        </div>
      </div>
    </section>
        {comparison_box(premium_takfornying=True, current="takfornying")}
        <p class="mx-auto mt-6 max-w-6xl px-4 text-sm leading-7">Usikker på hva fasaden eller taket ditt tåler? Ring oss på 55 59 05 55 for et ærlig svar – helt uten salgspress.</p>
        """,
    )

    service_shell(
        filename="pipe-og-taksikring.html",
        path="/pipe-og-taksikring",
        title="Pipe og taksikring i Bergen | Fasaderen AS",
        description=f"Pipebeslag, pipehatt, takstige, feieplattform og snøfangere prises etter digital vurdering og måltaking. Fasaderen AS i {LOCAL_AREA}.",
        h1="Pipe og taksikring",
        lead="Innkapsling av pipe, pipebeslag, pipehatt, takstige, feieplattform og snøfangere prises etter digital vurdering og måltaking.",
        service="pipe",
        cta="Be om kostnadsfri vurdering",
        image="pipe-beslag-hatt-stige-platting.jpg",
        alt="Ferdig montert heldekkende pipebeslag i lakkert aluminium, ny pipehatt, feieplatting og inspeksjonsstige på betongtakstein",
        pos="pos-top",
        hero_width=1350,
        hero_height=1800,
        local_focus="Fra Valavegen 50 i Knarrevik utfører vi pipearbeid og taksikring i Bergen, Askøy, Sotra, Øygarden, Bjørnafjorden og Alver.",
        intro="""
          <p>Taksikring gjelder ferdsel på taket ved feiing og vedlikehold, og snø mot inngang og gangareal. Taktype, tekking, takvinkel og soner under takfoten dokumenteres før tiltak velges.</p>
          <p>Pipebeslag, pipehatt og innkapsling utføres etter mål. Snøfangere legges som kontinuerlige rekker. Arbeidet prises etter digital vurdering og måltaking.</p>
        """,
        prices=[
            "Pipe, beslag, takstige, feieplattform og snøfangere: prises etter digital vurdering og måltaking",
        ],
        faqs=[
            ("Hva koster pipe og taksikring?", "Arbeidet prises etter digital vurdering og måltaking. Mål, taktype og tilkomst avgjør omfanget."),
            ("Kan pipearbeid tas sammen med takbehandling?", "Ja. Pipe og taksikring prises likevel for seg etter digital vurdering og måltaking."),
            ("Hva ser dere etter på pipe og beslag?", "Vi ser etter rust, løse deler, pipehatt og overganger mot taket. Funn dokumenteres med foto."),
            ("Når er snøfangere aktuelle?", "Når taktype, takvinkel og ferdsel under takfoten tilsier det, for eksempel ved inngang, gangvei eller parkering. Behovet vurderes på stedet."),
        ],
        extra=f"""
    <section class="py-4 pb-16">
      <div class="mx-auto grid max-w-6xl items-center gap-8 px-4 lg:grid-cols-2">
        {photo("taksjekk-rusten-pipe.jpg", "Pipehatt blåst av og rustent pipebeslag", pos="pos-mid")}
        <div>
          <h2 class="font-display text-3xl text-forest">Pipehatten er blåst av</h2>
          <p class="mt-3 text-sm leading-7">Pipehatt som er blåst av og rustent pipebeslag er vanlige funn ved visuell overflatevurdering. Utbedring prises etter bildevurdering og måltaking.</p>
        </div>
      </div>
    </section>
    <section class="bg-white py-16">
      <div class="mx-auto max-w-6xl px-4">
        <div class="grid gap-6 lg:grid-cols-2">
          {photo_block("pipehatt-sort-valmtak.jpg", "Sort pipehatt på pusset og malt pipe på mørkt valmtak", "Sort pipehatt på pusset og malt pipe på mørkt valmtak", width=1200, height=1600, pos="pos-top")}
        </div>
      </div>
    </section>
        """,
    )

    service_shell(
        filename="borettslag-og-sameie.html",
        path="/borettslag-og-sameie",
        title="Borettslag og sameie i Bergen | Fasaderen AS",
        description=f"Vedlikehold for borettslag og sameie i {LOCAL_AREA}. Priser inkl. mva. Årlig Takvakt, Tilstandsrapport og planlagt tiltak. Fasaderen AS.",
        h1="Borettslag og sameie",
        lead="For styreleder og forvalter. Dere får et beslutningsgrunnlag med priser inkl. mva, slik at styret kan vedta kontroll, rapport og planlagt tiltak.",
        service="borettslag",
        cta="Be om kostnadsfri vurdering",
        image="borettslag-bygard-dino-lift.jpg",
        alt="Bygård i Bergen med lift opp mot takfot",
        local_focus="Styrer i Bergen, Askøy, Sotra, Øygarden, Bjørnafjorden og Alver når oss på Valavegen 50 i Knarrevik, telefon 55 59 05 55 eller post@fasaderen.no.",
        intro=f"""
          <p>Styreleder trenger et nøkternt grunnlag før årsmøtet. Vi starter med kontroll, deretter rapport, og så planlagt tiltak når styret har vedtatt omfanget.</p>
          <p>Flyten er Årlig Takvakt, Tilstandsrapport og planlagt tiltak. Årlig Takvakt for sameie eller borettslag koster 3 500–3 900 kr/år inkl. mva. Større anlegg koster 4 500–4 900 kr/år inkl. mva. Tilstandsrapport koster 4 900 kr inkl. mva.</p>
          <p>Årlig Takvakt har avtalevarighet 12 måneder. Den fornyes med mindre den sies opp skriftlig på e-post til post@fasaderen.no før fornyelse. Forbruker har 14 dagers angrerett der angrerettloven gjelder.</p>
        """,
        prices=[
            "Fasadevask: fra 49 kr/m² inkl. mva, minstepris 5 000 kr inkl. mva",
            "Kjemisk takbehandling: fra 125 kr/m² inkl. mva",
            "Takrennerens: fra 50 kr/lm inkl. mva, minstepris 2 500 kr inkl. mva",
            "Årlig Takvakt, sameie eller borettslag: 3 500–3 900 kr/år inkl. mva",
            "Årlig Takvakt, større anlegg: 4 500–4 900 kr/år inkl. mva",
            "Tilstandsrapport: 4 900 kr inkl. mva",
        ],
        faqs=[
            ("Hva bør styreleder starte med?", "Start med Årlig Takvakt eller Tilstandskontroll Tak. Deretter kan styret bestille Tilstandsrapport og planlagt tiltak."),
            ("Vises prisene inkl. mva?", "Ja. Borettslag og sameie får priser inkl. mva."),
            ("Hva koster Årlig Takvakt for borettslag?", "3 500–3 900 kr/år inkl. mva. Større anlegg koster 4 500–4 900 kr/år inkl. mva."),
            ("Hva koster Tilstandsrapport?", "Tilstandsrapport for sameie og borettslag koster 4 900 kr inkl. mva."),
            ("Hvordan varsles beboerne?", "Beboerne varsles gjennom styret før arbeidet. Vinduer og ventiler bør holdes lukket under kjemisk behandling."),
            ("Kan vedlikehold holde bygget fritt for begroing?", "Nei. Styret kan følge utviklingen med fotodokumentasjon og planlegge vedlikeholdet etter det. Se <a class=\"underline\" href=\"/kjemi-og-teknologi#varighet\">ny vekst i bergensklimaet</a>."),
        ],
        extra=f"""
    {client_logos_section()}
    <section class="bg-white py-16">
      <div class="mx-auto max-w-6xl px-4">
        <h2 class="font-display text-3xl text-forest">Fra kontroll til planlagt tiltak</h2>
        <ol class="mt-4 list-decimal space-y-3 pl-5 text-sm leading-7">
          <li>Årlig Takvakt gir fast årlig kontroll med daterte bilder til styret.</li>
          <li>Tilstandsrapport gir et bredere grunnlag når styret skal vedta tiltak.</li>
          <li>Planlagt tiltak utføres etter vedtak, med fotodokumentasjon før og etter.</li>
        </ol>
        <p class="mt-5"><a class="font-semibold text-forest underline" href="/bestill?tjeneste=takvakt&kundetype=borettslag">Start Årlig Takvakt</a></p>
        <p class="mt-4 text-sm leading-7">Usikker på hva fasaden eller taket ditt tåler? Ring oss på 55 59 05 55 for et ærlig svar – helt uten salgspress.</p>
      </div>
    </section>
    <section class="py-16">
      <div class="mx-auto max-w-6xl px-4">
        <h2 class="font-display text-3xl text-forest">Tilkomst og betong</h2>
        <div class="mt-8 max-w-md">{photo_block("lift-og-softwash-rigg-bygate-bergen.jpg", "Utsikt fra liftkurv ned mot lift, softwash-rigg og utlagte slanger under fasadevedlikehold i en brosteinsgate i Bergen.", "Lift og rigg i brosteinsgate", width=864, height=1152, pos="pos-center")}</div>
        <div class="mt-10">{pair_block("godvik-betongfasade-for.jpg", "Betongfasade på næringsbygg før behandling", "godvik-betongfasade-etter.jpg", "Betongfasade på næringsbygg etter behandling", "Betongfasade før og etter behandling.")}</div>
        <div class="mt-10 grid gap-8 lg:grid-cols-[minmax(0,1fr)_22rem] lg:items-start">
          <div>
            <h3 class="font-display text-2xl text-forest">Fasadevask fra lift</h3>
            <p class="mt-3 text-sm leading-7">På høye fasader arbeider vi fra lift når tilkomsten krever det. Videoen viser fasadevask fra lift.</p>
          </div>
          {video_portrait("/media/fasadevask-lift.mp4", "/media/fasadevask-lift-poster.jpg", "Fasadevask fra lift.", "Fasadevask fra lift")}
        </div>
      </div>
    </section>
        """,
    )

    service_shell(
        filename="naeringsbygg.html",
        path="/naeringsbygg",
        title="Næringsbygg i Bergen | Fasaderen AS",
        description=f"Vedlikehold av næringsbygg i {LOCAL_AREA}. Fasadevask fra 40 kr/m² eks. mva, minstepris 4 000 kr eks. mva. Portefølje, drift rundt leietakere og rammeavtaler. Fasaderen AS.",
        h1="Næringsbygg",
        lead="For eier, drift og forvalter av næringsbygg. Arbeidet planlegges rundt leietakere, med HMS, prøvefelt og priser eks. mva.",
        service="naeringsbygg",
        cta="Be om kostnadsfri vurdering",
        cta_href="/bestill?kundetype=naering",
        pris_tittel="Veiledende pris eks. mva",
        image="fasadevask-lift-oversikt-naeringsbygg.jpg",
        alt="Fasadevask fra lift på næringsbygg",
        hero_width=1012,
        hero_height=1800,
        local_focus="Fra Valavegen 50 i Knarrevik vedlikeholder vi næringsbygg i Bergen, Askøy, Sotra, Øygarden, Bjørnafjorden og Alver, med fotodokumentasjon per bygg.",
        intro=f"""
          <p>Næringsbygg krever drift rundt leietakere. Vi avtaler tidspunkt, adkomst og avsperring slik at innganger og varelevering kan holdes i gang der det er mulig.</p>
          <p>Porteføljer kan samles i rammeavtale. Fakturering kan skje med EHF per bygg. Ved usikkert underlag legger vi et avgrenset prøvefelt før oppstart.</p>
          <p>HMS, fallsikring og lift avklares i tilbudet. Lift vurderes og avklares i tilbudet (fasadevask opptil 12 m vurderes uten lift først; ved behov legges lift inn som egen synlig linje).</p>
        """,
        prices=[
            "Fasadevask: fra 40 kr/m² eks. mva, minstepris 4 000 kr eks. mva",
            "Kjemisk takbehandling: fra 100 kr/m² eks. mva",
            "Takrennerens: fra 40 kr/lm eks. mva, minstepris 2 000 kr eks. mva",
            "Tilstandsrapport: " + TILSTAND_NAERING,
            "Årlig Takvakt, større anlegg: 3 600–3 920 kr/år eks. mva",
            "Høye og komplekse næringsbygg: prises etter digital vurdering",
        ],
        faqs=[
            ("Hvordan planlegges arbeid rundt leietakere?", "Tidspunkt, adkomst og avsperring avtales før oppstart, slik at drift og varelevering kan ivaretas der det er mulig."),
            ("Kan flere bygg samles?", "Ja. Porteføljer kan følges opp med rammeavtale og EHF per bygg."),
            ("Når legges prøvefelt?", "Ved usikkert underlag legger vi et avgrenset prøvefelt før oppstart."),
            ("Vises prisene eks. mva for næring?", "Ja. Næringskunder ser priser eks. mva."),
            ("Hvordan ivaretas HMS?", "Arbeid i høyden utføres med fallsikring og tilkomst tilpasset bygget. Lift avklares i tilbudet."),
            ("Kan næringsbygg holdes fritt for begroing?", "Nei. Driften kan følge utviklingen med fotodokumentasjon per bygg. Se <a class=\"underline\" href=\"/kjemi-og-teknologi#varighet\">ny vekst i bergensklimaet</a>."),
        ],
        extra=f"""
    {client_logos_section()}
    <section class="bg-white py-16">
      <div class="mx-auto max-w-6xl px-4">
        <h2 class="font-display text-3xl text-forest">Portefølje, drift og dokumentasjon</h2>
        <ul class="mt-4 list-disc space-y-2 pl-5 text-sm leading-7">
          <li>Rammeavtaler for flere bygg.</li>
          <li>EHF per bygg.</li>
          <li>Prøvefelt før oppstart ved usikkert underlag.</li>
          <li>HMS og fallsikring avklart før arbeid i høyden.</li>
        </ul>
      </div>
    </section>
    <section class="py-16">
      <div class="mx-auto max-w-6xl px-4">
        <h2 class="font-display text-3xl text-forest">Betong, lift og dokumentasjon</h2>
        <div class="mt-8 grid gap-6 lg:grid-cols-2">
          {photo_block("fasadevask-platefasade-for-etter-naeringsbygg.jpg", "Før- og etter-kontrast under fasadevask av grå fasadeplater som viser skillet mellom begrodd øvre parti og nyvasket nedre fasade.", "Platefasade før og etter", width=864, height=1152, pos="pos-center")}
          {photo_block("naeringsbygg-fasadevask-metallplater-hoyde.jpg", "Aktiv fasadevask i høyden på et moderne næringsbygg med mørke og bronsefargede fasadeplater, med skum og skyllevann over plater og vinduer.", "Aktiv fasadevask på metallplater", width=750, height=1000, pos="pos-center")}
        </div>
        <div class="mt-10">{pair_block("naering-betong-singel-for.jpg", "Betong med frilagt singel før behandling", "naering-betong-singel-etter.jpg", "Inngangsparti i betong med frilagt singel etter behandling", "Betong med frilagt singel før og etter behandling.")}</div>
        <div class="mt-10 grid gap-8 lg:grid-cols-[minmax(0,1fr)_22rem] lg:items-start">
          <div>
            <h3 class="font-display text-2xl text-forest">Fasadevask fra lift</h3>
            <p class="mt-3 text-sm leading-7">På høye fasader arbeider vi fra lift når tilkomsten krever det.</p>
          </div>
          {photo_need()}
        </div>
      </div>
    </section>
        """,
    )

    service_shell(
        filename="vinduspuss.html",
        path="/vinduspuss",
        title="Vinduspuss uten høydebegrensninger i Bergen | Fasaderen AS",
        description=f"Vinduspuss med avionisert rentvann opptil 21 m, lift og tilkomstteknikk. Priser inkl. mva. Fasaderen AS i {LOCAL_AREA}.",
        h1="Vinduspuss uten høydebegrensninger",
        lead="Rengjøring av glassflater, overlys og fasadepartier uavhengig av høyde og tilkomst. Avionisert rentvann opptil 21 m fra bakken, kombinert med lift og tilkomstteknikk for høye eller utilgjengelige bygg.",
        service="vinduspuss",
        cta="Be om kostnadsfri vurdering",
        image="vinduspuss-teleskopstang.jpg",
        alt="Vinduspuss med teleskopstang på bolig",
        pos="pos-upper",
        kicker="Glass- og fasadeforvaltning • Bergen & Vestland",
        local_focus="Fra Valavegen 50 i Knarrevik rengjør vi glass med avionisert rentvann i Bergen, Askøy, Sotra, Øygarden, Bjørnafjorden og Alver.",
        intro=f"""
          <p>Vanlig springvann inneholder kalk, salter og mineraler som etterlater hinne og binder støv og saltdrev. Avionisert rentvann er renset for mineraler og salter, og tørker uten kalk- eller såperester.</p>
          <p>Fra bakken brukes rentvann og teleskopstang opptil 21 m. Høyere eller utilgjengelige bygg tas med lift og tilkomstteknikk.</p>
          <p>Prisene under gjelder privat og borettslag/sameie, inkl. mva. Høyere bygg og næring prises etter digital vurdering eller befaring.</p>
        """,
        prices=[
            "0–8 m: 70 kr/vindu inkl. mva",
            "8–15 m: 90 kr/vindu inkl. mva",
            "15–21 m: 105 kr/vindu inkl. mva",
            "Sprosser: +50 %",
            "Vanskelig tilkomst: +50 %, ikke stablet med høyde",
            LIFT_VINDU,
            "Minstepris når vinduspuss bestilles alene: 1 900 kr inkl. mva",
            "10 % rabatt på vinduspuss ved samtidig fasadevask",
            "Høyere bygg og næring prises etter digital vurdering eller befaring",
        ],
        faqs=[
            ("Hva er avionisert rentvann?", "Det er vann som er renset for mineraler og salter. Når vannet tørker på glasset, blir det ikke igjen kalk- eller såperester."),
            ("Brukes det såpe på vinduene?", "Ved glassrengjøring med avionisert rentvann brukes det ikke såpe eller kjemi på glass og rammer. Ved klassisk vinduspuss brukes sparsomt med mild såpe."),
            ("Hvor høyt rekker teleskopstangen?", "Teleskopstang med rentvann rekker inntil 21 m uten lift. Høyere bygg eller vanskelig tilkomst løses med lift eller annen tilkomst ved behov."),
            ("Hvorfor får vinduene saltbelegg på Vestlandet?", "Vind og nedbør fra sjøen fører med seg salt som legger seg på glasset. Rentvann fjerner saltfilmen uten å etterlate mineralrester."),
            ("Hva koster utvendig vinduspuss i Bergen?", "For privat og borettslag/sameie er veiledende pris 70 kr/vindu inkl. mva for 0–8 m, 90 kr/vindu inkl. mva for 8–15 m og 105 kr/vindu inkl. mva for 15–21 m. Sprosser gir +50 %. Vanskelig tilkomst gir +50 % og stables ikke med høyde. " + LIFT_VINDU + " Minstepris alene er 1 900 kr inkl. mva. 10 % rabatt på vinduspuss gjelder kun ved samtidig fasadevask."),
            ("Vaskes karmer samtidig?", "Ved rentvannssystemet rengjøres glass og rammer uten såpe eller kjemi. Omfanget av karmvask avtales etter tilkomst og smusstype."),
        ],
        extra=f"""
    <section class="py-4 pb-16">
      <div class="mx-auto grid max-w-6xl items-center gap-8 px-4 lg:grid-cols-2">
        {photo("vindusvask-rentvannssystem-teleskopstang-enebolig.jpg", "Tekniker fra Fasaderen AS utfører utvendig vindusvask i andre etasje fra bakken med vannførende teleskopstang og rentvannssystem på en blå enebolig.", pos="pos-50-40", width=864, height=1152)}
        <div>
          <h2 class="font-display text-3xl text-forest">Tilkomst etter byggets høyde</h2>
          <p class="mt-3 text-sm leading-7">Teleskopstang og rentvann brukes der høyden tillater det. Lift prises som egen, synlig linje. På bygg over 21 m avklares tilkomst før tilbud.</p>
          <div class="mt-6">
            {photo_need("Lift ved næringsbygg")}
          </div>
        </div>
      </div>
    </section>
    <section class="py-8 pb-16">
      <div class="mx-auto max-w-6xl px-4">
        <p class="max-w-3xl text-sm leading-7">{AERLIG_SVAR}</p>
      </div>
    </section>
        """,
    )

    service_shell(
        filename="impregnering.html",
        path="/impregnering",
        title="Impregnering av takstein, mur og betong i Bergen | Fasaderen AS",
        description=f"Impregnering alene fra 60 kr/m² inkl. mva. Takvask med impregnering fra 190 kr/m² inkl. mva. Fasaderen AS i {LOCAL_AREA}.",
        h1="Vannavvisende impregnering av takstein, mur og betong",
        lead="Purewash NANO Protect 180 PRO påføres tørt mineralsk underlag ved temperatur over +5 °C, aldri på glass. Silanet trekker inn i porene og gjør dem vannavvisende. Materialet kan fortsatt tørke ut.",
        service="impregnering",
        cta="Be om kostnadsfri vurdering",
        image="impregnering-takstein-makro-vannperler-vs-poros.jpg",
        alt="Makrobilde av rød betongtakstein som viser vannperler på beskyttet, impregnert overflate til venstre sammenlignet med vannopptak på slitt og porøs betong til høyre.",
        hero_width=2000,
        hero_height=1126,
        kicker="Overflatebeskyttelse • Purewash NANO Protect 180 PRO",
        local_focus="Vi impregnerer tørt mineralsk underlag i Bergen, Askøy, Sotra, Øygarden, Bjørnafjorden og Alver, og holder til på Valavegen 50 i Knarrevik.",
        intro=f"""
          <p>Porøse mineralske flater trekker vann inn gjennom kapillæroppsug. Impregneringen trekker inn i porene og gjør dem vannavvisende. Vann perler seg på overflaten i stedet for å trekke inn. Materialet kan fortsatt tørke ut, fordi vanndamp slipper gjennom.</p>
          <p>Behandlingen utføres bare på tørt mineralsk underlag, over +5 °C, og aldri på glass. Impregneringen er fargeløs.</p>
          <p>Purewash NANO Protect 180 PRO påføres på ren, tørr takstein og mur etter tilpasset rengjøring og tørketid. Impregnering er ikke Premium Care. Premium Care er kun takfornying med Gjøco Taksteinolje fra 550 kr/m² inkl. mva.</p>
          <p>190 kr/m² inkluderer kjemisk takbehandling (125) + lett avspyling på besøk 2 (35) + impregnering (60), til 220 kr/m² verdi før pakkepris.</p>
        """,
        prices=[
            "Purewash NANO Protect 180 PRO alene: 60 kr/m² inkl. mva",
            "Takvask med impregnering: 190 kr/m² inkl. mva",
            PUNKT_LINJE,
            "Enkel avspyling før impregnering: 35 kr/m² inkl. mva",
            "SurfaPore C (Roofcare): dyrere premiumalternativ, prises etter vurdering",
        ],
        faqs=[
            ("Hva gjør impregnering med takstein, mur og betong?", "Impregneringen trekker inn i porene og gjør dem vannavvisende. Vann perler seg på overflaten i stedet for å trekke inn. Materialet kan fortsatt tørke ut, fordi vanndamp slipper gjennom."),
            ("Endrer impregneringen fargen?", "Nei. Impregneringen er fargeløs. Falmet stein forblir falmet. Ønskes ny farge, er takfornying med taksteinolje aktuelt."),
            ("Hvilket vær kreves for impregnering?", "Underlaget må være rent og helt tørt, og temperaturen over +5 °C. Det må ikke være regn, rim eller dugg under påføringen og tørkingen."),
            ("Hindrer impregnering mose og alger?", "Impregneringen reduserer fuktopptak. Se <a class=\"underline\" href=\"/kjemi-og-teknologi#varighet\">ny vekst i bergensklimaet</a>."),
            ("Hva koster impregnering av takstein?", "Impregnering alene koster 60 kr/m² inkl. mva. Takvask med impregnering koster 190 kr/m² inkl. mva. SurfaPore C (Roofcare) er et dyrere premiumalternativ og prises etter vurdering."),
            ("Hvilken effekt har impregneringen?", "Vannavvisende porestruktur. Vann perler seg på overflaten i stedet for å trekke inn."),
        ],
        extra=f"""
    <section class="py-4 pb-16">
      <div class="mx-auto max-w-6xl px-4">
        {video_landscape("/media/impregnering-vanndrape.mp4", "/media/impregnering-vanndrape-poster.jpg", "Vanndråpe på impregnert takstein", width=1280, height=720)}
      </div>
    </section>
    <section class="py-4 pb-16">
      <div class="mx-auto grid max-w-6xl items-center gap-8 px-4 lg:grid-cols-2">
        {photo_block("impregnering-roofcare-surfapore-rigg.jpg", "SurfaPore C-kanne og rigg på takstein", "SurfaPore C (Roofcare) som premiumalternativ", width=720, height=1280, pos="pos-upper")}
        <div>
          <h2 class="font-display text-3xl text-forest">Påføring på takstein og mur</h2>
          <p class="mt-3 text-sm leading-7">Impregnering alene koster 60 kr/m² inkl. mva. Takvask med impregnering koster 190 kr/m² inkl. mva. {PAKKE_METODE}{PAKKE_VARIGHET} {PAKKE_FAKTURA}</p>
          <p class="mt-3 text-sm leading-7">{PUNKT_LINJE}</p>
          <p class="mt-3 text-sm leading-7">SurfaPore C (Roofcare) er et dyrere premiumalternativ og prises etter vurdering.</p>
        </div>
      </div>
    </section>
    <section class="py-4 pb-16">
      <div class="mx-auto grid max-w-6xl items-center gap-8 px-4 lg:grid-cols-2">
        {photo("gardsplass-belegningsstein-etter.jpg", "Tørr belegningsstein som fargeløs mineralsk flate", pos="pos-mid", width=1125, height=1500)}
        <div>
          <h2 class="font-display text-3xl text-forest">Tørt underlag før påføring</h2>
          <p class="mt-3 text-sm leading-7">Impregnering legges etter nødvendig rens og tørketid. Fuktig takstein, mur eller betong tar ikke imot behandlingen slik den skal.</p>
        </div>
      </div>
    </section>
        {comparison_box(current="impregnering")}
        <p class="mx-auto mt-6 max-w-6xl px-4 text-sm leading-7">Usikker på hva fasaden eller taket ditt tåler? Ring oss på 55 59 05 55 for et ærlig svar – helt uten salgspress.</p>
        """,
    )

    service_shell(
        filename="vedlikeholdsavtaler.html",
        path="/vedlikeholdsavtaler",
        title="Vedlikeholdsavtaler for borettslag i Bergen | Fasaderen AS",
        description=f"Vedlikeholdsavtaler for borettslag, sameier og næring i {LOCAL_AREA}. Fotodokumentasjon og planlagte intervaller. Fasaderen AS.",
        h1="Vedlikeholdsavtaler for borettslag, sameier og næring",
        lead="Planlagte vedlikeholdsintervaller, kontroll av tak, takrenner, nedløp og fasader, og fotodokumentasjon til styre og forvalter.",
        service="vedlikeholdsavtaler",
        cta="Be om kostnadsfri vurdering",
        image="utstyr-softwash-rigg-henger.jpg",
        alt="Komplett Softwash-rigg klar til oppdrag",
        kicker="Planlagt eiendomsforvaltning • Borettslag, sameier & næring",
        local_focus="Fra Valavegen 50 i Knarrevik følger vi opp vedlikeholdsavtaler i Bergen, Askøy, Sotra, Øygarden, Bjørnafjorden og Alver, med fotodokumentasjon ved hvert besøk.",
        intro=f"""
          <p>Tette takrenner, mose og begroing holder på fukt. Mose som holder på vann, øker fuktbelastningen på takstein, puss og treverk. Planlagte intervaller gjør vedlikeholdet dokumentert over tid.</p>
          <p>En vedlikeholdsavtale er et planlagt program med faste kontroller og behandlinger tilpasset bygget, underlaget og eksponeringen. Tilstanden dokumenteres med foto ved hvert besøk.</p>
          <p>Med en vedlikeholdsavtale besøker vi bygget i avtalte intervaller ut fra underlag, himmelretning og fukt, og dokumenterer utviklingen med foto.</p>
        """,
        prices=[
            PRICE_LINE,
            "Borettslag og sameie får pris inkl. mva",
        ],
        faqs=[
            ("Hva er en vedlikeholdsavtale?", "Det er et planlagt program med faste kontroller og behandlinger tilpasset bygget. Tilstanden dokumenteres med foto, slik at styret eller eieren kan følge utviklingen over tid."),
            ("Hvor ofte bør bygget behandles?", "Intervallet avhenger av underlag, himmelretning, trær og hvor utsatt bygget er for fukt. Det fastsettes etter tilstandsvurdering."),
            ("Holder avtalen bygget fritt for mose?", "Avtalen holder vedlikeholdet planlagt og dokumentert. Se <a class=\"underline\" href=\"/kjemi-og-teknologi#varighet\">ny vekst i bergensklimaet</a>."),
            ("Passer vedlikeholdsavtaler for borettslag?", "Ja. For styrer gir faste kontroller og fotodokumentasjon et grunnlag for vedlikeholdsplanen."),
            ("Hva koster en vedlikeholdsavtale?", "Avtalen prises etter digital vurdering eller befaring. Intervall, flater og omfang avtales per bygg."),
        ],
        extra=f"""
    <section class="py-4 pb-16">
      <div class="mx-auto grid max-w-6xl items-center gap-8 px-4 lg:grid-cols-2">
        {photo_block("vedlikehold-arskontroll-mose-takkant-renne.jpg", "Kraftige moseputer på takkanten over snøfanger, med takrenne under.", "Kraftig mose på takkanten over snøfanger, med takrenne under.", width=1600, height=2134, pos="pos-center")}
        <div>
          <h2 class="font-display text-3xl text-forest">Årskontroll før følgeskader</h2>
          <p class="mt-3 text-sm leading-7">Tette renner, begroing på tak og fukt på fasade fanges opp i den planlagte kontrollen, slik at styret kan prioritere tiltak.</p>
        </div>
      </div>
    </section>
    <section class="bg-white py-16">
      <div class="mx-auto max-w-6xl px-4">
        <div class="grid gap-6 lg:grid-cols-3">
          {photo_block("vedlikehold-mobil-softwash-rigg-henger-oppdrag.jpg", "Mobil High Flow Systems softwash-rigg på tilhenger med slangetrommel, pumpe, vanntanker og utlagte slanger i drift ved næringsbygg.", "Mobil rigg og kapasitet", width=864, height=1152, pos="pos-50-55")}
          {photo_need("Takrenne med mose på bygård")}
          {photo_block("vedlikehold-fasade-hvit-tegl-vindu-stillas.jpg", "Hvit fasade med tegl, vindu og stillas.", "Hvit fasade med tegl, vindu og stillas.", width=1600, height=2134, pos="pos-center")}
        </div>
      </div>
    </section>
        """,
    )

    service_shell(
        filename="gardsplass-mur-og-stein.html",
        path="/gardsplass-mur-og-stein",
        title="Vask av gårdsplass, mur og belegningsstein i Bergen | Fasaderen AS",
        description=f"Vask av gårdsplass, mur og belegningsstein i {LOCAL_AREA}. Prises etter digital vurdering eller befaring. Fasaderen AS.",
        h1="Rens av gårdsplass, mur og belegningsstein",
        lead="Rens av belegningsstein, støttemur, skifer, betong og uteområder. Trykk og kjemi tilpasses underlaget. Arbeidet prises etter digital vurdering eller befaring.",
        service="gardsplass",
        cta="Be om kostnadsfri vurdering",
        image="fellesomrade-stein-hero.jpg",
        alt="Rensket belegningsstein på felles uteområde",
        hero_width=1200,
        hero_height=1600,
        kicker="Uteområder og steinflater • Bergen og omegn",
        local_focus="Fra Valavegen 50 i Knarrevik fjerner vi begroing fra gårdsplasser, mur og belegningsstein i Bergen, Askøy, Sotra, Øygarden, Bjørnafjorden og Alver.",
        intro=f"""
          <p>Alger og grønske danner et glatt belegg på fuktige og skyggefulle flater. Kjemien velges etter type smuss. Biologisk vekst behandles med et oksiderende virkestoff, fett med et alkalisk middel, og mineral- og rustflekker med et middel tilpasset mineralsk smuss. Deretter skylles flaten med kontrollert trykk.</p>
          <p>Høytrykk kan spyle ut fugesanden, slik at steinen blir ustabil. Etter rengjøring vurderes om fugene må etterfylles. Etterfylling og impregnering avtales separat.</p>
        """,
        prices=[
            PRICE_LINE,
            "Etterfylling av fugesand og impregnering avtales separat",
        ],
        faqs=[
            ("Hvorfor blir belegningsstein glatt?", "Alger og grønske danner et glatt belegg på fuktige og skyggefulle flater. Behandlingen virker på begroingen i overflaten og i fugene."),
            ("Hvorfor bør ikke belegningsstein høytrykkspyles?", "Høytrykk kan spyle ut fugesanden, slik at steinen blir ustabil. Det kan også gjøre overflaten ruere, slik at den holder mer fukt og smuss."),
            ("Kan rust og hvite utslag fjernes?", "Rust, kalk og saltutslag er mineralsk smuss og krever et annet middel enn alger og mose. Middelet velges etter underlag og prøvefelt. Syre brukes aldri sammen med klor."),
            ("Må fugene etterfylles?", "Hvis fugesanden er vasket ut eller har sunket, bør fugene etterfylles for at steinen skal ligge stabilt. Dette vurderes etter rengjøringen."),
            ("Hva koster vask av gårdsplass?", "Arbeidet prises etter digital vurdering eller befaring. Areal, steintype, fuger og tilkomst avgjør omfanget."),
        ],
        extra=f"""
    <section class="py-4 pb-16">
      <div class="mx-auto max-w-6xl px-4">
        {compare_slider("fellesomrade-stein-for.jpg", "fellesomrade-stein-etter.jpg", "Belegningsstein før rens, med mose og smuss", "Samme belegningsstein etter rens", "Dra for å sammenligne belegningssteinen før og etter", "Rens av belegningsstein – ekte før og etter på samme flate.", width=736, height=920, eager=False)}
        <div class="mt-10 grid gap-8 lg:grid-cols-2 lg:items-center">
          {photo("gardsplass-softwash-belegningsstein-inngangsparti.jpg", "Tekniker fra Fasaderen AS med vernehansker behandler belegningsstein ved et inngangsparti med softwash-lanse.", pos="pos-center", width=864, height=1152)}
          <div>
            <h2 class="font-display text-3xl text-forest">Skum og kjemi på steinen</h2>
            <p class="mt-3 text-sm leading-7">Kjemien velges etter type smuss og legges på belegningssteinen før flaten skylles med kontrollert trykk.</p>
          </div>
        </div>
        <div class="mt-10">
          <figure>
            <div class="pair-grid">
              <figure>
                {photo("gardsplass-belegningsstein-mose-fuger-for.jpg", "Nærbilde av grå belegningsstein med grønn mose i fugene før rens og vedlikehold av gårdsplass.", lazy=True, pos="pos-center", width=750, height=1000)}
                <figcaption class="mt-2 text-sm font-semibold text-forest">Før</figcaption>
              </figure>
              <figure>
                {photo("gardsplass-belegningsstein-ren-oppkjorsel-etter.jpg", "Ferdig renset oppkjørsel i belegningsstein uten mose i fugene, frem mot hvit garasje og støttemur i naturstein.", lazy=True, pos="pos-50-80", width=750, height=1000)}
                <figcaption class="mt-2 text-sm font-semibold text-forest">Etter</figcaption>
              </figure>
            </div>
            <figcaption class="ba-caption">Belegningsstein før og etter rens.</figcaption>
          </figure>
        </div>
      </div>
    </section>
        """,
    )

    service_shell(
        filename="fasademaling.html",
        path="/fasademaling",
        title="Fasademaling av tre og mur i Bergen | Fasaderen AS",
        description=f"Fasademaling etter forvask og vurdering av tre- og murfasader i {LOCAL_AREA}. Prises etter digital vurdering. Fasaderen AS.",
        h1="Fasademaling etter forvask og vurdering av underlaget",
        lead="Forvask, tørketid, forarbeid og maling av tre- og murfasader for eneboliger og borettslag/sameier. Arbeidet prises etter digital vurdering.",
        service="fasademaling",
        cta="Be om kostnadsfri vurdering",
        image="fasademaling-stillas-borettslag.jpg",
        alt="Nymalt borettslagsfasade med stillasrigg",
        hero_width=1119,
        hero_height=1600,
        kicker="Overflatebehandling og vedlikehold • Tre og mur",
        local_focus="Forvask og maling av tre- og murfasader utføres fra Valavegen 50 i Knarrevik for bygg i Bergen, Askøy, Sotra, Øygarden, Bjørnafjorden og Alver.",
        intro=f"""
          <p>Før maling rengjøres fasaden for begroing, smuss, kritting og løs maling med metode og kjemi tilpasset overflate og underlag. Maling fester dårlig på begroing, smuss, kritting og løs maling.</p>
          <p>Fasaden må være tørr før maling. Tørketiden avhenger av underlag, vær og årstid. Kravene står i malingsprodusentens anvisning. Løs maling som sitter igjen etter forvask, må fjernes før maling.</p>
          <p>Tjenesten gjelder eneboliger og borettslag/sameier.</p>
        """,
        prices=[
            "Prises etter digital vurdering. Alle priser til privat og borettslag oppgis inkl. mva i vurderingen.",
            "Privat og borettslag/sameie får pris inkl. mva",
        ],
        faqs=[
            ("Hvorfor må fasaden vaskes før maling?", "Maling fester dårlig på begroing, smuss, kritting og løs maling. Forvasken fjerner dette, slik at underlaget er rent og fast før malerarbeidet starter."),
            ("Hvor lenge må fasaden tørke etter vask?", "Fasaden må være tørr før maling. Tørketiden avhenger av underlag, vær og årstid. Kravene står i malingsprodusentens anvisning."),
            ("Kan fasaden males rett etter kjemisk behandling?", "Kjemien må være skylt bort, og underlaget må være tørt. Den som utfører malerarbeidet, kontrollerer underlaget før maling."),
            ("Fjerner forvask løs maling?", "Forvasken fjerner begroing og smuss. Løs maling som sitter igjen, må fjernes før maling. Omfanget vurderes på stedet."),
            ("Hva koster det å male huset utvendig?", "Fasademaling prises etter digital vurdering. Underlag, forarbeid, stillas og tilkomst avgjør omfanget."),
        ],
        extra=f"""
    <section class="py-4 pb-16">
      <div class="mx-auto grid max-w-6xl items-center gap-8 px-4 lg:grid-cols-2">
        <figure>
          {photo("fasadevask-trekledning-ren.jpg", "Forvask før maling: ren, hvit trekledning etter overflatebehandling", pos="pos-mid", width=768, height=1024)}
          <figcaption class="mt-3 text-sm font-semibold text-forest">Forvask før maling</figcaption>
        </figure>
        <div>
          <h2 class="font-display text-3xl text-forest">Forvask før maling</h2>
          <p class="mt-3 text-sm leading-7">Maling på uren eller fuktig fasade gir dårligere feste. Derfor vaskes fasaden først, og underlaget får tørke før forarbeid og maling. Bildet viser vasket, ikke malt, kledning.</p>
        </div>
      </div>
    </section>
        """,
    )


OM_OSS_FAQS = [
    (
        "Hvem leder Fasaderen AS?",
        "Sander Solberg er daglig leder i Fasaderen AS. Benjamin Sellevold er driftssjef. Selskapet holder til i Knarrevik og tar oppdrag i Bergen, Askøy, Sotra, Øygarden, Bjørnafjorden og Alver.",
    ),
    (
        "Hvilket utstyr bruker dere?",
        "Vi bruker Softwash-rigg, Clena-hengere og doseringsutstyr tilpasset underlag og begroing. Tilkomst med lift avklares før tilbud.",
    ),
    (
        "Hvordan ivaretas HMS på tak og i høyden?",
        "Arbeid på tak og fasade utføres med fallsikring og tilkomst tilpasset bygget. Før oppstart vurderer vi underlag, høyde og ferdsel under arbeidsområdet.",
    ),
    (
        "Hvilke områder dekker dere?",
        f"Vi tar oppdrag i {LOCAL_AREA}. Før metodevalg gjør vi en tilstandsvurdering av underlag og begroing.",
    ),
]


KJEMI_FAQS = [
    (
        "Hvordan doseres kjemien?",
        "Doseringen er mekanisk. Underlaget vurderes før metode velges.",
    ),
    (
        "Skylles kjemisk takbehandling av taksteinen?",
        "Nei. Behandlingen blir liggende på taksteinen og skylles ikke av. Takrenner, nedløp, beslag, glass, fasade og vegetasjon fuktes, skylles og beskyttes med nøytraliserende kjemi.",
    ),
    (
        "Hva viser timelapsen av mose på takstein?",
        "Timelapsen viser første virkefase: pH-kalibrert overflatekjemi løser opp biologisk vekst på takstein i løpet av den første timen. Nedbryting og utvasking fra takflaten skjer deretter gradvis med vær og nedbør.",
    ),
    (
        "Hvor lenge varer resultatet?",
        "På Vestlandet kommer nye sporer med vinden, og i bergensklimaet kommer ny vekst etter hvert. Det går gjerne raskere på fuktige flater og flater i skygge. Kjemisk takbehandling blir liggende på taksteinen og skylles ikke av. Vi velger metode etter underlaget og dokumenterer arbeidet med foto, så du kan følge med på utviklingen.",
    ),
]


def write_om_oss() -> None:
    body = f"""
    {page_hero("om-oss-suv-rigg-fjord.jpg", "Rigg ved fjorden", "Om Fasaderen", "Om Fasaderen AS", "Velkommen til Fasaderen AS. Fra Knarrevik tar vi vare på tak, fasader og uteområder i Bergen og omegn.", pos="pos-mid", width=1200, height=1600)}
    {trust_strip()}
    <section class="py-16">
      <div class="mx-auto max-w-3xl px-4">
        <h2 class="font-display text-3xl text-forest">Daglig leder og driftssjef</h2>
        <p class="mt-4 text-sm leading-7">Fasaderen AS holder til på Valavegen 50 i Knarrevik. Herfra tar vi oppdrag i {LOCAL_AREA}.</p>
        <p class="mt-3 text-sm leading-7"><strong>Sander Solberg</strong> – daglig leder i Fasaderen AS</p>
        <p class="mt-2 text-sm leading-7"><strong>Benjamin Sellevold</strong> – driftssjef i Fasaderen AS</p>
        <p class="mt-3 text-sm leading-7">Hvert bygg er forskjellig. Derfor ser vi på underlaget, fukten og begroingen før vi velger metode etter byggets tilstand, og vi dokumenterer arbeidet med foto. Har du spørsmål om huset eller bygget ditt, er du velkommen til å ringe oss på 55 59 05 55 eller skrive til post@fasaderen.no.</p>
      </div>
    </section>
    {team_section()}
    {reviews_section()}
    <section class="bg-white py-16">
      <div class="mx-auto max-w-6xl px-4">
        <h2 class="font-display text-3xl text-forest">HMS, utstyr og kapasitet</h2>
        <div class="mt-8 grid gap-6 sm:grid-cols-2">
          {photo_need("Sikret arbeid i høyden")}
          {photo_need("Clena- og Softwash-hengere")}
          {photo_block("om-oss-tekniker-fasaderen-rigg-bergen.jpg", "Tekniker fra Fasaderen AS klargjør utstyr ved softwash-riggen før oppdrag i Bergen.", "Team og drift", width=864, height=1152, pos="pos-center")}
          {photo_block("om-oss-softwash-rigg.jpg", "Softwash-rigg med slanger og tanker på henger foran bolighus", "Softwash-rigg på henger", width=1200, height=1600)}
          {photo_block("lager-kjemipaller-og-softwash-henger.jpg", "Kjemipaller og Softwash-henger på lager", "Lager med kjemi og henger", width=1033, height=1188)}
        </div>
      </div>
    </section>
    {faq_section(OM_OSS_FAQS)}
    """
    page(
        filename="om-oss.html",
        title="Om Fasaderen AS i Bergen og omegn | Daglig leder Sander Solberg",
        description=f"Om Fasaderen AS. Sander Solberg er daglig leder. Benjamin Sellevold er driftssjef. Fasadevask, takvask og utvendig vedlikehold i {LOCAL_AREA}.",
        canonical=f"{SITE}/om-oss",
        active="/om-oss",
        service="generell",
        body=body,
        schema=[
            local_business(),
            faq_schema(OM_OSS_FAQS),
            crumbs([("Forside", f"{SITE}/"), ("Om oss", f"{SITE}/om-oss")]),
        ],
    )


def write_kjemi() -> None:
    body = f"""
    {page_hero("utstyr-clena-softwash-hengere.jpg", "Clena- og Softwash-hengere", "Kjemi og teknologi", "Kjemi og teknologi", "Midwest Hydro-Mixer XL: mekanisk presisjonsdosering tilpasset underlagets porøsitet og begroingsgrad.", pos="pos-mid", width=1350, height=1800)}
    {trust_strip()}
    <section class="py-16">
      <div class="mx-auto grid max-w-6xl items-center gap-8 px-4 lg:grid-cols-2">
        {photo("kjemi-presisjonsdosering-hms-rigg.jpg", "Tekniker fra Fasaderen AS med vernebriller og hansker ved presisjonsdosering av rengjøringsmidler på softwash-riggen.", frame="media-landscape", pos="pos-center", width=1152, height=864)}
        <div>
          <h2 class="font-display text-3xl text-forest">Presisjonsdosering</h2>
          <p class="mt-4 text-sm leading-7">Kjemien velges etter overflate og underlag. På fasade påføres den nedenfra og opp, og fasaden skylles ovenfra og ned før kjemien tørker inn. Arbeidet utføres bare over +5 °C.</p>
        </div>
      </div>
    </section>
    <section class="bg-white py-16">
      <div class="mx-auto grid max-w-6xl items-center gap-8 px-4 lg:grid-cols-2">
        {photo("kjemi-dobbel-slangetrommel-vann-og-softwash.jpg", "Dobbel slangetrommel på Fasaderen AS sin utstyrsrigg med adskilt softwash-slange og vannforsyningsslange.", frame="media-landscape", pos="pos-center", width=1152, height=864)}
        <div>
          <h2 class="font-display text-3xl text-forest">Softwash-rigg</h2>
          <p class="mt-4 text-sm leading-7">Riggen samler vann, kjemi og slanger for kontrollert påføring. Dosering og trykk tilpasses underlaget.</p>
        </div>
      </div>
    </section>
    <section class="py-16">
      <div class="mx-auto max-w-6xl px-4">
        {mose_timelapse_block(show_duration=False)}
      </div>
    </section>
    <section class="bg-white py-16">
      <div class="mx-auto max-w-6xl px-4">
        <h2 class="font-display text-3xl text-forest">Tre prinsipper</h2>
        <div class="mt-8">{kjemi_teknologi()}</div>
      </div>
    </section>
    <section id="varighet" class="scroll-mt-28 bg-white py-16">
      <div class="mx-auto max-w-3xl px-4">
        <h2 class="font-display text-3xl text-forest">Ny vekst i bergensklimaet</h2>
        <p class="mt-4 text-sm leading-7">På Vestlandet kommer nye sporer med vinden, og i bergensklimaet kommer ny vekst etter hvert. Det går gjerne raskere på fuktige flater og flater i skygge.</p>
        <p class="mt-3 text-sm leading-7">Kjemisk takbehandling blir liggende på taksteinen og skylles ikke av. Behandlingen virker mot eksisterende alger, lav og mose. Vi velger metode etter underlaget og dokumenterer arbeidet med foto, så du kan følge med på utviklingen.</p>
      </div>
    </section>
    {reviews_section()}
    {faq_section(KJEMI_FAQS)}
    <section class="py-16">
      <div class="mx-auto max-w-6xl px-4">
        <div class="rounded-2xl bg-forest p-6 text-white sm:p-8">
          <h2 class="font-display text-3xl">Start vurderingen av adressen din</h2>
          <p class="mt-3 max-w-2xl text-sm leading-7 text-white/90">Skriv inn adressen, så gir vi deg en ryddig vurdering. Ring 55 59 05 55 om du heller vil snakke med oss.</p>
          <a href="/bestill" class="btn-ocher mt-5 inline-flex rounded-xl px-5 py-3 font-semibold">Start vurdering</a>
        </div>
      </div>
    </section>
    """
    page(
        filename="kjemi-og-teknologi.html",
        title="Kjemi og teknologi for tak og fasade i Bergen | Fasaderen AS",
        description=f"Kjemi og teknologi hos Fasaderen AS. Presisjonsdosering og kjemisk takbehandling i {LOCAL_AREA}.",
        canonical=f"{SITE}/kjemi-og-teknologi",
        active="/kjemi-og-teknologi",
        service="generell",
        body=body,
        schema=[
            local_business(),
            faq_schema(KJEMI_FAQS),
            crumbs([("Forside", f"{SITE}/"), ("Kjemi og teknologi", f"{SITE}/kjemi-og-teknologi")]),
        ],
    )


def write_privacy() -> None:
    body = f"""
    {page_hero("fellesomrade-kantstein-for.jpg", "Kantstein og belegningsstein på felles uteområde", "Personvern", "Personvernerklæring", "Slik behandler Fasaderen AS opplysninger når du søker adresse, deler posisjon, sender en forespørsel eller en bestilling.", width=1200, height=1600)}
    {trust_strip()}
    <section class="py-16">
      <div class="mx-auto max-w-3xl space-y-8 px-4 text-sm leading-7">
        <div>
          <h2 class="font-display text-2xl text-forest">Behandlingsansvarlig</h2>
          <p class="mt-3">Fasaderen AS, org.nr. 936 139 264 MVA, Valavegen 50, 5355 Knarrevik. E-post: <a class="underline" href="mailto:post@fasaderen.no">post@fasaderen.no</a>. Telefon: <a class="underline" href="tel:+4755590555">55 59 05 55</a>.</p>
        </div>
        <div>
          <h2 class="font-display text-2xl text-forest">Hvilke opplysninger vi bruker</h2>
          <p class="mt-3">Når du sender en forespørsel, behandler vi navn, telefonnummer eller e-post, adresse eller byggnavn, kundetype, valgt tjeneste og eventuell kommentar. Når du sender en bestilling på /bestill, behandler vi navn, telefon, påkrevd e-post, adresse, kundetype, valgte tjenester og tillegg, spesifiserte prislinjer, estimert totalsum inkl. mva, eventuell årsavtalesum, prisversjon, ønsket tidspunkt, kommentar og at vilkår og forbehold er akseptert. Hvis du har søkt opp en adresse, kan vi også lagre postnummer, poststed, kommune, gårds- og bruksnummer og koordinater. Nettleseren lagrer ikke forespørselen eller bestillingen lokalt.</p>
        </div>
        <div>
          <h2 class="font-display text-2xl text-forest">Posisjon og adressesøk</h2>
          <p class="mt-3">Posisjon hentes bare hvis du trykker «Bruk min posisjon» og godtar nettleserens eget spørsmål. Adressesøk sendes til Kartverkets åpne tjeneste. Etter at adressen er valgt, kan vi gjøre et oppslag i åpne kartdata for å estimere byggets grunnflate. Estimatet er ikke fakturagrunnlag. OpenStreetMap og Overpass mottar koordinater ved frivillig grunnflateestimat.</p>
        </div>
        <div>
          <h2 class="font-display text-2xl text-forest">Formål og rettslig grunnlag</h2>
          <p class="mt-3">Opplysningene brukes til å vurdere henvendelsen, beregne spesifisert prisestimat, bekrefte bestilling og kontakte deg. Grunnlaget er GDPR artikkel 6 nr. 1 bokstav b, fordi behandlingen er nødvendig for å gjennomføre tiltak på din forespørsel eller bestilling før en eventuell avtale. Informasjonen gis etter GDPR artikkel 13.</p>
          <p class="mt-3">Når du sender en forespørsel eller bestilling, kan Fasaderen AS kontakte deg på telefon eller e-post for å følge opp henvendelsen. Du kan valgfritt samtykke til relevante sesongtilbud og vedlikeholdspåminnelser. Samtykket kan trekkes tilbake når som helst.</p>
          <p class="mt-3">For å begrense misbruk kan vi lagre et internt flagg for manuell vurdering, blant annet ved uvanlig e-postdomene eller bransjeord i navn. Flagget stenger ikke henvendelsen automatisk. Grunnlaget for denne interne spam- og misbrukskontrollen er GDPR artikkel 6 nr. 1 bokstav f. Flagget slettes etter 90 dager.</p>
          <p class="mt-3">Dronefoto viser bare kundens takflate. Personer, bilskilt og naboinnsyn sladdes eller fjernes før rapporten lagres.</p>
        </div>
        <div>
          <h2 class="font-display text-2xl text-forest">Skjemamottak</h2>
          <p class="mt-3">Forespørselen og bestillingen sendes til Fasaderen AS sitt eget mottak på denne nettsiden og lagres i en database som bare Fasaderen AS bruker til å følge opp henvendelsen. Kartverket mottar søketekst eller koordinater når du bruker adressesøk eller posisjon. Vi selger ikke opplysningene. Skriftene på sidene lastes fra vår egen tjener.</p>
        </div>
        <div>
          <h2 class="font-display text-2xl text-forest">Lagringstid</h2>
          <p class="mt-3">Henvendelser som ikke blir til avtale, slettes senest 24 måneder etter at de ble mottatt. Blir henvendelsen til avtale, lagres nødvendige opplysninger i 5 år etter utløpet av regnskapsåret, slik bokføringsreglene krever.</p>
        </div>
        <div>
          <h2 class="font-display text-2xl text-forest">Dine rettigheter</h2>
          <p class="mt-3">Du kan be om innsyn, retting, sletting, begrensning og dataportabilitet. Kontakt oss på post@fasaderen.no. Du kan klage til Datatilsynet.</p>
        </div>
      </div>
    </section>
    {faq_section(PRIVACY_FAQS)}
    """
    page(
        filename="personvern.html",
        title="Personvernerklæring for Fasaderen AS i Knarrevik",
        description=f"Personvernerklæring for Fasaderen AS om adressesøk, posisjon, forespørsler og bestillinger i {LOCAL_AREA}.",
        canonical=f"{SITE}/personvern",
        active="/personvern",
        service="generell",
        body=body,
        schema=[
            local_business(),
            {
                "@type": "Service",
                "name": "Utvendig vedlikehold",
                "provider": {"@id": f"{SITE}/#bedrift"},
                "areaServed": AREAS,
                "description": "Fasadevask, takvask og utvendig vedlikehold.",
            },
            faq_schema(PRIVACY_FAQS),
            crumbs([("Forside", f"{SITE}/"), ("Personvern", f"{SITE}/personvern")]),
        ],
    )


BESTILL_FAQS = [
    (
        "Er prisen på bestillingssiden endelig?",
        "Nei. Her ser du et spesifisert prisestimat. Vi kontrollmåler bygget på stedet, og er avviket over ±10 %, avtaler vi det med deg før vi starter. Du får svar fra oss innen 1 virkedag, med neste steg: pris, spørsmål om underlag eller forslag til tidspunkt.",
    ),
    (
        "Hvordan vises tjenester og tillegg?",
        "Hver valgt tjeneste og hvert tillegg vises på egen synlig del-linje med pris. Privat, borettslag og sameie får priser inkl. mva. Næring får priser eks. mva. Lift og reise rabatteres aldri. Lift faktureres kun dersom den faktisk må brukes.",
    ),
    (
        "Hva gjelder for borettslag, sameie og næring?",
        "Privatbolig får direkte prisberegning inkl. mva. Borettslag og sameie får fra-priser inkl. mva. Næring får fra-priser eks. mva. Tilstandsrapport koster 2 500 kr for bolig inkl. mva, og " + TILSTAND_FELLES + " for sameie, borettslag og næring, og trekkes fra ved takjobb over 15 000 kr inkl. mva etter rabatt, innen 60 dager. Tilstandskontroll Tak (Drone) og Årlig Takvakt har 0 % samkjøringsrabatt. Hele kontrollprisen trekkes fra ved bestilling av takjobb over 15 000 kr inkl. mva etter rabatt, innen 60 dager. Gjelder ikke takrennerens alene. Årlig Takvakt vises som egen årspris og inngår ikke i engangsbeløpet.",
    ),
    (
        "Når betaler jeg, og har jeg angrerett?",
        "40 % forskudd ved aksept (for oppdrag over 50 000 kr inkl. mva), betales før oppstart med mindre annet avtales skriftlig; restbeløp faktureres med 14 dagers forfall etter utført arbeid. Ved fjernsalg har forbruker 14 dagers angrerett etter angrerettloven.",
    ),
    (
        "Hvordan utføres Takvask med impregnering?",
        "Takvask med impregnering koster 190 kr/m² inkl. mva. " + PAKKE_METODE + PAKKE_VARIGHET + " " + PAKKE_FAKTURA + " " + PUNKT_LINJE,
    ),
]


def tjeneste_kort(id_: str, tittel: str, pris: str, enhet: str, merknad: str = "", fyll: bool = False, skip_mva: bool = False) -> str:
    merknad_html = f'<p class="mt-2 text-sm leading-6 text-muted">{merknad}</p>' if merknad else ""
    skip_attr = " data-mva-skip" if skip_mva else ""
    return f"""
        <article class="rounded-2xl border border-forest/10 bg-white p-4" data-tjeneste="{id_}"{skip_attr}>
          <label class="flex items-start gap-3 text-sm font-semibold text-forest">
            <input data-velg type="checkbox" class="mt-1 h-4 w-4" />
            <span>{tittel}<span class="mt-1 block font-normal text-ink">{pris}</span></span>
          </label>
          {merknad_html}
        </article>"""


def maal_felt(id_: str, tittel: str, enhet: str) -> str:
    return f"""
          <label class="mt-3 block text-sm font-semibold" data-maal-for="{id_}">Oppgi {enhet} for {tittel}
            <input data-mengde type="number" min="0" step="1" class="mt-1 w-full rounded-xl border border-slate-300 px-3 py-3" />
          </label>"""


def write_bestill() -> None:
    faqs = BESTILL_FAQS
    body = f"""
    {page_hero("kjemi-hydro-mixer-dosering.jpg", "Midwest Hydro-Mixer XL for mekanisk presisjonsdosering", "Bestilling", "Skreddersy og bestill tjenester", "Velg adresse, kundetype og tjenester. Hver tjeneste og hvert tillegg vises på egen linje. Privat, borettslag og sameie: inkl. mva. Næring: eks. mva.", width=1350, height=1800)}
    {trust_strip()}
    <section class="py-12 pb-28" data-bestill>
      <div class="mx-auto grid max-w-6xl gap-8 px-4 lg:grid-cols-[1.15fr_0.85fr]">
        <form data-bestill-form class="space-y-8" novalidate>
          <input type="hidden" name="adresse" />
          <input type="hidden" name="postnummer" />
          <input type="hidden" name="poststed" />
          <input type="hidden" name="kommune" />
          <input type="hidden" name="kommunenummer" />
          <input type="hidden" name="gnr" />
          <input type="hidden" name="bnr" />
          <input type="hidden" name="lat" />
          <input type="hidden" name="lon" />
          <input type="hidden" name="grunnflate_estimat" />
          <div class="bestill-hp" aria-hidden="true">
            <label>Firmanettside<input name="firmanettside" tabindex="-1" autocomplete="off" aria-hidden="true" /></label>
            <label>Nettsted<input name="nettsted" tabindex="-1" autocomplete="off" aria-hidden="true" /></label>
          </div>
          <input type="hidden" name="formLoadedAt" />

          <ol class="flex gap-2 text-sm font-semibold text-forest" aria-label="Steg">
            <li>1 Adresse</li>
            <li>2 Tjenester</li>
            <li>3 Kontakt</li>
          </ol>
          <div class="rounded-2xl bg-white p-5 shadow-sm" data-steg="1">
            <h2 class="font-display text-2xl text-forest">Adresse og kundetype</h2>
            <p class="mt-2 text-sm leading-6">Søk opp adressen i Kartverket. Kartet viser grunnflate. Skråtak er typisk 15–25 % større. Fasade er brutto veggareal uten vindusfratrekk. Garasje og uthus inngår ikke automatisk.</p>
            <label class="mt-4 block text-sm font-semibold">Søk adresse
              <input data-bestill-sok type="text" class="mt-1 w-full rounded-xl border border-slate-300 px-3 py-3" placeholder="F.eks. Valavegen 50, Knarrevik" autocomplete="street-address" />
            </label>
            <div data-bestill-suggest class="relative z-10 mt-1 hidden overflow-hidden rounded-xl border border-forest/10 bg-white shadow-sm"></div>
            <p data-bestill-status class="mt-2 text-sm leading-6 text-teal-dark"></p>
            <p data-bestill-areal class="mt-2 text-sm leading-6">Veiledende areal vises når adressen er valgt.</p>
            <button type="button" data-bruk-adresse class="mt-3 text-sm font-semibold text-teal-dark underline">Bruk innskrevet adresse</button>
            <div data-sone-wrap class="mt-4 hidden">
              <label class="block text-sm font-semibold">Reisesone når adressekoordinater mangler
                <select name="reisesone" class="mt-1 w-full rounded-xl border border-slate-300 bg-white px-3 py-3">
                  <option value="">Velg sone fra Valavegen 50, Knarrevik</option>
                  <option value="0-10">0–10 km: 875 kr inkl. mva per arbeidsdag</option>
                  <option value="10-20">10–20 km: 1 750 kr inkl. mva per arbeidsdag</option>
                  <option value="20-35">20–35 km: 2 875 kr inkl. mva per arbeidsdag</option>
                  <option value="35-50">35–50 km: 4 000 kr inkl. mva per arbeidsdag</option>
                  <option value="over-50">Over 50 km: 4 000 kr per arbeidsdag + 75 kr per km over 50 km, inkl. mva</option>
                </select>
              </label>
              <label class="mt-3 block text-sm font-semibold">Antall km ved over 50 km
                <input name="reise_km" type="number" min="51" step="1" class="mt-1 w-full rounded-xl border border-slate-300 px-3 py-3" />
              </label>
            </div>
            <div class="mt-4 grid grid-cols-1 gap-2 sm:grid-cols-2">
              <label class="rounded-xl border border-slate-200 px-3 py-3 text-sm font-semibold"><input type="radio" name="kundetype" value="privat" checked class="mr-2" />Privatbolig, direkte pris inkl. mva</label>
              <label class="rounded-xl border border-slate-200 px-3 py-3 text-sm font-semibold"><input type="radio" name="kundetype" value="borettslag" class="mr-2" />Borettslag, pris inkl. mva</label>
              <label class="rounded-xl border border-slate-200 px-3 py-3 text-sm font-semibold"><input type="radio" name="kundetype" value="sameie" class="mr-2" />Sameie, pris inkl. mva</label>
              <label class="rounded-xl border border-slate-200 px-3 py-3 text-sm font-semibold"><input type="radio" name="kundetype" value="naering" class="mr-2" />Næring, pris eks. mva</label>
            </div>
            <p data-naering-fasade class="mt-3 hidden text-sm leading-6">{NAERING_FASADE_TEKST}</p>
            <div data-b2b-bestill class="mt-3 hidden grid gap-3">
              <label class="block text-sm font-semibold">Rolle
                <select name="rolle" class="mt-1 w-full rounded-xl border border-slate-300 bg-white px-3 py-3">
                  <option value="">Velg rolle</option>
                  <option value="styreleder">Styreleder</option>
                  <option value="styremedlem">Styremedlem</option>
                  <option value="forvalter">Forvalter</option>
                  <option value="daglig leder">Daglig leder</option>
                  <option value="drift">Drift eller eiendom</option>
                  <option value="annet">Annet</option>
                </select>
              </label>
              <label class="block text-sm font-semibold">Byggnavn (valgfritt)
                <input name="byggnavn" class="mt-1 w-full rounded-xl border border-slate-300 px-3 py-3" autocomplete="organization" />
              </label>
              <label class="block text-sm font-semibold">Organisasjonsnummer (valgfritt)
                <input name="organisasjon" class="mt-1 w-full rounded-xl border border-slate-300 px-3 py-3" inputmode="numeric" autocomplete="off" />
              </label>
            </div>
          </div>

          <div class="rounded-2xl bg-white p-5 shadow-sm" data-steg="2">
            <h2 class="font-display text-2xl text-forest">Tjenester med direkte pris</h2>
            <p data-mva-skip class="mt-2 text-sm leading-6">Velg tjenester. Privat, borettslag og sameie: inkl. mva. Næring: eks. mva.</p>
            <p data-steg2-adresse class="mt-2 text-sm leading-6">Adresse velges i steg 1.</p>
            <p data-naering-fasade class="mt-2 hidden text-sm leading-6">{NAERING_FASADE_TEKST}</p>
            <details class="mt-4 rounded-2xl border border-forest/10 bg-white p-4" data-egne-mal>
              <summary class="cursor-pointer font-semibold text-forest">Vil du legge inn egne mål og beregne veiledende overslag selv?</summary>
              <p class="mt-2 text-sm leading-6">Oppgi m², lm eller antall bare hvis du vil se et veiledende overslag. Uten mål gir vi deg en digital vurdering og fast pris.</p>
              {maal_felt("kjemisk_takbehandling", "Kjemisk takbehandling", "m²")}
              {maal_felt("lavtrykksvask_papp", "Lavtrykksvask av papp- eller duktak", "m²")}
              {maal_felt("impregnering_alene", "Impregnering alene", "m²")}
              {maal_felt("takvask_med_impregnering", "Takvask med impregnering", "m²")}
              {maal_felt("punktbehandling_runde2", "Runde 2 som punktbehandling", "m²")}
              {maal_felt("avspyling_for_impregnering", "Enkel avspyling før impregnering", "m²")}
              {maal_felt("premium_care", "Premium Care", "m²")}
              {maal_felt("fasadevask", "Fasadevask", "m²")}
              {maal_felt("gangsoner", "Vask av gangsoner og inngangsparti", "m²")}
              {maal_felt("takrennerens", "Takrennerens", "lm")}
              <label class="mt-3 block text-sm font-semibold" data-maal-for="vinduspuss">Antall vinduer
                <input data-antall type="number" min="0" step="1" class="mt-1 w-full rounded-xl border border-slate-300 px-3 py-3" />
              </label>
              {maal_felt("takstige", "Takstige montert", "stk")}
              {maal_felt("nytt_nedlop", "Nytt nedløp montert", "stk")}
            </details>
            <details class="bestill-gruppe mt-4" open>
              <summary class="font-display text-xl text-forest">Tak og kontroll</summary>
              <p class="mt-2 text-sm leading-6">{HOYTRYKK_TAK_TEKST}</p>
              <div class="mt-4 grid gap-3">
              {tjeneste_kort("kjemisk_takbehandling", "Kjemisk takbehandling", f"{PAKKE_TAK_KR} kr/m² inkl. mva", "m²", "Behandlingen blir liggende på taksteinen og skylles ikke av.")}
              {tjeneste_kort("lavtrykksvask_papp", "Lavtrykksvask av papp- eller duktak", f"{PAKKE_AVSPYLING_KR} kr/m² inkl. mva", "m²")}
              {tjeneste_kort("impregnering_alene", "Impregnering alene, Purewash NANO Protect 180 PRO", f"{PAKKE_IMPREGNERING_KR} kr/m² inkl. mva", "m²", f"{PAKKE_IMPREGNERING_KR} kr/m² gjelder når impregnering bestilles uten samtidig takvask.")}
              {tjeneste_kort("takvask_med_impregnering", "Takvask med impregnering", "190 kr/m² inkl. mva", "m²", f'<span data-pakke-verdi data-mva-skip>{PAKKE_VERDI_SETNING}</span> ' + PAKKE_METODE + PAKKE_VARIGHET + " " + PAKKE_FAKTURA)}
              {tjeneste_kort("punktbehandling_runde2", "Runde 2 som punktbehandling (ved kraftig begroing)", "62,50 kr/m² inkl. mva, minimum 7 500 kr inkl. mva", "m²", "Linjen er ikke med i prisen på 190 kr/m² og rabatteres ikke.")}
              {tjeneste_kort("avspyling_for_impregnering", "Enkel avspyling før impregnering", "35 kr/m² inkl. mva", "m²")}
              {tjeneste_kort("premium_care", "Premium Care, takfornying med Gjøco Taksteinolje", "550 kr/m² inkl. mva", "m²", "Vask og 2 strøk.")}
              </div>
            </details>
            <details class="bestill-gruppe mt-4" open>
              <summary class="font-display text-xl text-forest">Fasade, renner og vindu</summary>
              <div class="mt-4 grid gap-3">
              {tjeneste_kort("fasadevask", "Fasadevask, softwash", "49 kr/m² inkl. mva, minstepris 5 000 kr inkl. mva", "m²", "Vinduer trekkes aldri fra fasadeareal.")}
              {tjeneste_kort("gangsoner", "Vask av gangsoner og inngangsparti", "35 kr/m² inkl. mva", "m²")}
              {tjeneste_kort("takrennerens", "Takrennerens, renner og nedløp", "50 kr/lm inkl. mva, minstepris 2 500 kr inkl. mva", "lm")}
              <article class="rounded-2xl border border-forest/10 bg-white p-4" data-tjeneste="vinduspuss">
                <label class="flex items-start gap-3 text-sm font-semibold text-forest">
                  <input data-velg type="checkbox" class="mt-1 h-4 w-4" />
                  <span>Utvendig vinduspuss, bolig<span class="mt-1 block font-normal text-ink">0–8 m: 70 kr/vindu. 8–15 m: 90 kr/vindu. 15–21 m: 105 kr/vindu. Minstepris alene 1 900 kr inkl. mva.</span></span>
                </label>
                <label class="mt-3 block text-sm font-semibold">Høyde
                  <select data-hoyde class="mt-1 w-full rounded-xl border border-slate-300 bg-white px-3 py-3">
                    <option value="0-8">0–8 m</option>
                    <option value="8-15">8–15 m</option>
                    <option value="15-21">15–21 m</option>
                    <option value="over-21">Over 21 m (digital vurdering / lift)</option>
                  </select>
                </label>
                <label class="mt-3 flex items-start gap-3 text-sm"><input data-sprosser type="checkbox" class="mt-1 h-4 w-4" /><span>Sprosser: +50 % av prisen for høyden. Kombineres ikke med tillegget for vanskelig tilkomst; høyeste tillegg gjelder.</span></label>
                <label class="mt-2 flex items-start gap-3 text-sm"><input data-vanskelig type="checkbox" class="mt-1 h-4 w-4" /><span>Vanskelig tilkomst: +50 % av prisen for høyden. Kombineres ikke med sprosser eller lift. Høyeste tillegg gjelder.</span></label>
                <p class="mt-2 text-sm leading-6 text-muted">10 % rabatt gjelder bare vinduspuss når fasadevask er valgt samtidig. Rabatten stables ikke med samkjøringsfordel, og gjelder aldri lift eller reise.</p>
              </article>
              </div>
            </details>
            <details class="bestill-gruppe mt-4" open>
              <summary class="font-display text-xl text-forest">Kontroll og taksikring</summary>
              <div class="mt-4 grid gap-3">
              {tjeneste_kort("tilstandsrapport", "Tilstandsrapport", "2 500 kr for bolig inkl. mva. " + TILSTAND_FELLES + " for sameie, borettslag og næring.", "", "Trekkes fra ved takjobb over 15 000 kr inkl. mva etter rabatt, innen 60 dager. Ønsker du dronebilder og en 1-sides trafikklysrapport, velger du Tilstandskontroll Tak (Drone).", skip_mva=True)}
              <article class="rounded-2xl border border-forest/10 bg-white p-4" data-tjeneste="tilstandskontroll_tak">
                <label class="flex items-start gap-3 text-sm font-semibold text-forest">
                  <input data-velg type="checkbox" class="mt-1 h-4 w-4" />
                  <span>Tilstandskontroll Tak (Drone)<span class="mt-1 block font-normal text-ink">990 kr ved samkjøring i bydelen, 1 490 kr enkeltstående standard eller 1 790 kr utvidet fotorapport, inkl. mva</span></span>
                </label>
                <label class="mt-3 block text-sm font-semibold">Velg kontroll
                  <select data-variant class="mt-1 w-full rounded-xl border border-slate-300 bg-white px-3 py-3">
                    <option value="samkjoring">Samkjøring i bydelen: 990 kr inkl. mva</option>
                    <option value="standard" selected>Enkeltstående standard: 1 490 kr inkl. mva</option>
                    <option value="utvidet">Enkeltstående utvidet fotorapport: 1 790 kr inkl. mva</option>
                  </select>
                </label>
                <p class="mt-2 text-sm leading-6 text-muted">0 % samkjøringsrabatt. Hele kontrollprisen trekkes fra ved bestilling av takjobb over 15 000 kr inkl. mva etter rabatt, innen 60 dager. Gjelder ikke takrennerens alene. Fratrekket gjelder dronekontrollen, ikke full Tilstandsrapport. Utføres i neste oppsatte rute i bydelen, tidspunkt etter værforhold (vår mars–april / høst oktober–november for Årlig Takvakt).</p>
              </article>
              <article class="rounded-2xl border border-forest/10 bg-white p-4" data-tjeneste="arlig_takvakt">
                <label class="flex items-start gap-3 text-sm font-semibold text-forest">
                  <input data-velg type="checkbox" class="mt-1 h-4 w-4" />
                  <span>Årlig Takvakt<span class="mt-1 block font-normal text-ink">Privat enebolig: 1 190 kr/år inkl. mva. Sameie eller borettslag: 3 500–3 900 kr/år inkl. mva. Større anlegg: 4 500–4 900 kr/år inkl. mva.</span></span>
                </label>
                <label class="mt-3 block text-sm font-semibold">Omfang for sameie, borettslag eller næring
                  <select data-takvakt-type class="mt-1 w-full rounded-xl border border-slate-300 bg-white px-3 py-3">
                    <option value="sameie">Sameie eller borettslag: 3 500–3 900 kr/år inkl. mva</option>
                    <option value="storre">Større anlegg: 4 500–4 900 kr/år inkl. mva</option>
                  </select>
                </label>
                <p class="mt-2 text-sm leading-6 text-muted">Avtalevarighet 12 måneder. Fornyes for nye 12 måneder med mindre den sies opp skriftlig på e-post til post@fasaderen.no før fornyelse. Forbruker har 14 dagers angrerett. 0 % samkjøringsrabatt. For privatbolig gjelder 1 190 kr/år inkl. mva. Utføres i neste oppsatte rute i bydelen, tidspunkt etter værforhold (vår mars–april / høst oktober–november for Årlig Takvakt).</p>
              </article>
              {tjeneste_kort("takstige", "Takstige montert, standard bolig", "6 500 kr/stk inkl. mva", "stk")}
              {tjeneste_kort("feieplata", "Feieplatå på eksisterende takstige", "10 000 kr inkl. mva", "")}
              {tjeneste_kort("nytt_nedlop", "Nytt nedløp montert", "2 500 kr/stk inkl. mva", "stk")}
              </div>
            </details>
            <details class="bestill-gruppe mt-4" open>
              <summary class="font-display text-xl text-forest">Tjenester til digital vurdering</summary>
              <p class="mt-2 text-sm leading-6">Disse kan krysses av for vurdering. De gir ikke fast sluttsum i denne bestillingen.</p>
              <div class="mt-4 grid gap-3">
              {tjeneste_kort("fasademaling_tre", "Fasademaling av tre", "Fra 550 kr/m² inkl. mva ved normal tilstand", "")}
              {tjeneste_kort("beising_trekledning", "Beising av trekledning", "Fra 425 kr/m² inkl. mva", "")}
              {tjeneste_kort("renneskifte", "Renneskifte", "Fra 550 kr/lm + 2 500 kr/nedløp inkl. mva, minstepris 6 755 kr inkl. mva alene", "")}
              {tjeneste_kort("pipebeslag", "Pipebeslag og pipehatt", "Prises etter digital vurdering", "")}
              {tjeneste_kort("impregnering_surfapore", "SurfaPore C (Roofcare)", "Dyrere premiumalternativ, prises etter vurdering", "")}
              {tjeneste_kort("takskift", "Takskift", "Prises etter digital vurdering eller befaring", "")}
              {tjeneste_kort("gardsplass", "Gårdsplass, mur og stein", "Prises etter digital vurdering eller befaring", "")}
              {tjeneste_kort("vedlikeholdsavtale", "Årlig vedlikeholdsavtale", "Prises etter digital vurdering eller befaring", "")}
              </div>
            </details>
            <details class="bestill-gruppe mt-4" open>
              <summary class="font-display text-xl text-forest">Tilkomst og tillegg (lift og reise)</summary>
              <div class="mt-4 rounded-2xl bg-white p-5 shadow-sm">
                <label class="mt-3 flex items-start gap-3 text-sm font-semibold">
                  <input data-lift type="checkbox" class="mt-1 h-4 w-4" />
                  <span>Lift: 2 000 kr/døgn inkl. mva når vinduspuss er eneste tjeneste, ellers 3 000 kr/døgn inkl. mva. Lift rabatteres ikke.</span>
                </label>
                <label class="mt-3 block text-sm font-semibold">Antall døgn med lift
                  <input data-lift-dogn type="number" min="1" value="1" class="mt-1 w-full rounded-xl border border-slate-300 px-3 py-3" />
                </label>
                <p class="mt-2 text-sm leading-6">Lift vurderes og avklares i tilbudet (fasadevask opptil 12 m vurderes uten lift først; ved behov legges lift inn som egen synlig linje).</p>
                <p class="mt-2 text-sm leading-6">Lift faktureres kun dersom den faktisk må brukes. Tillegg rabatteres aldri.</p>
                <p class="mt-3 text-sm leading-6">Reise beregnes etter kjøreavstand fra Valavegen 50, per arbeidsdag. Mangler koordinater, velger du sone manuelt.</p>
              </div>
            </details>
            <label class="mt-4 block text-sm font-semibold">Kommentar (valgfritt)
              <textarea name="kommentar" rows="3" class="mt-1 w-full rounded-xl border border-slate-300 px-3 py-3"></textarea>
            </label>
          </div>

          <div class="rounded-2xl bg-white p-5 shadow-sm" data-steg="3">
            <h2 class="font-display text-2xl text-forest">Kontakt og bekreftelse</h2>
            <div class="mt-4 grid gap-3">
              <label class="text-sm font-semibold">Navn<input name="navn" required class="mt-1 w-full rounded-xl border border-slate-300 px-3 py-3" autocomplete="name" /></label>
              <label class="text-sm font-semibold">Telefon<input name="telefon" required class="mt-1 w-full rounded-xl border border-slate-300 px-3 py-3" autocomplete="tel" inputmode="tel" /></label>
              <label class="text-sm font-semibold">E-post<input name="epost" type="email" required class="mt-1 w-full rounded-xl border border-slate-300 px-3 py-3" autocomplete="email" /></label>
              <label class="text-sm font-semibold">Ønsket tidspunkt<input name="tidspunkt" class="mt-1 w-full rounded-xl border border-slate-300 px-3 py-3" /></label>
            </div>
            <div class="mt-5 space-y-3 text-sm leading-6">
              <p>Her ser du et spesifisert prisestimat. Vi kontrollmåler bygget på stedet, og er avviket over ±10 %, avtaler vi det med deg før vi starter. Du får svar fra oss innen 1 virkedag, med neste steg: pris, spørsmål om underlag eller forslag til tidspunkt.</p>
              <p>40 % forskudd ved aksept (for oppdrag over 50 000 kr inkl. mva), betales før oppstart med mindre annet avtales skriftlig; restbeløp faktureres med 14 dagers forfall etter utført arbeid.</p>
              <p>Ved 2 kjernetjenester gis 5 % samkjøringsfordel. Ved 3 eller flere gis 10 %. Bare én rabatt per linje. Lift, stillas, kommunale gebyrer, arbeidsvarsling, reise og utlegg rabatteres ikke. Rabatt gir aldri pris under minsteprisen.</p>
              <p>Ved fjernsalg har forbruker 14 dagers angrerett etter angrerettloven. Les <a class="underline" href="/personvern">personvernerklæringen</a>.</p>
            </div>
            <label class="mt-4 flex items-start gap-3 text-sm font-semibold">
              <input name="vilkar" type="checkbox" class="mt-1 h-4 w-4" />
              <span>Jeg har lest forbeholdene og personvernerklæringen, og jeg er kjent med 14 dagers angrerett ved fjernsalg.</span>
            </label>
            <label class="mt-3 flex items-start gap-3 text-sm">
              <input name="samtykke_markedsforing" type="checkbox" class="mt-1 h-4 w-4" />
              <span>Ja, jeg ønsker også relevante sesongtilbud og vedlikeholdspåminnelser fra Fasaderen AS (kan trekkes tilbake når som helst).</span>
            </label>
            <p class="mt-3 text-sm leading-6">Ved å sende inn ber du Fasaderen AS kontakte deg på telefon eller e-post for å følge opp denne forespørselen/bestillingen.</p>
            <p data-bestill-feil class="mt-3 hidden text-sm text-red-700"></p>
            <button type="submit" class="btn-ocher mt-4 w-full rounded-xl px-4 py-3 font-semibold">Send bestillingsforespørsel</button>
            <p class="mt-2 text-sm leading-6">Ingen betalingsforpliktelse før du har mottatt og godkjent skriftlig bekreftelse fra oss</p>
          </div>
        </form>

        <div data-flere-bygg class="hidden rounded-2xl border border-forest/15 bg-mint p-5 lg:col-span-2">
          <p class="text-sm leading-6">Sjekker du flere bygg eller et boligselskap? Legg igjen navn, mobil og adressene, så lager vi et samlet tilbud til deg.</p>
          <form data-flere-bygg-form class="mt-4 grid gap-3" novalidate>
            <label class="text-sm font-semibold">Navn<input name="navn" class="mt-1 w-full rounded-xl border border-slate-300 px-3 py-3" autocomplete="name" /></label>
            <label class="text-sm font-semibold">Mobil<input name="mobil" class="mt-1 w-full rounded-xl border border-slate-300 px-3 py-3" autocomplete="tel" inputmode="tel" /></label>
            <label class="text-sm font-semibold">E-post (valgfritt)<input name="epost" type="email" class="mt-1 w-full rounded-xl border border-slate-300 px-3 py-3" autocomplete="email" /></label>
            <label class="text-sm font-semibold">Adresser<textarea name="adresser" rows="3" class="mt-1 w-full rounded-xl border border-slate-300 px-3 py-3"></textarea></label>
            <p data-flere-bygg-feil class="hidden text-sm text-red-700"></p>
            <p data-flere-bygg-ok class="hidden text-sm text-forest">Forespørselen er mottatt. Vi lager et samlet tilbud.</p>
            <button type="submit" class="btn-ocher rounded-xl px-4 py-3 font-semibold">Send forespørsel om samlet tilbud</button>
          </form>
        </div>

        <aside class="h-fit rounded-2xl bg-white p-5 shadow-sm lg:sticky lg:top-24">
          <h2 data-pris-overskrift class="font-display text-2xl text-forest">Spesifisert prisestimat inkl. mva</h2>
          <ul data-linjer class="mt-4"></ul>
          <p data-total class="mt-4 text-2xl font-semibold text-forest">0 kr</p>
          <p data-arsavtale class="mt-2 hidden text-sm font-semibold text-forest"></p>
          <p data-mva data-mva-skip class="mt-1 text-sm text-muted">Privat, borettslag og sameie: inkl. mva. Næring: eks. mva.</p>
          <p data-prisnote class="mt-3 text-sm leading-6"></p>
          <p data-pris-avrunding class="mt-3 text-sm leading-6">Totalsum inkl. mva rundes opp til hel krone. Oppdrag i {LOCAL_AREA}.</p>
        </aside>
      </div>
    </section>
    <div data-bestill-bekreftelse class="mx-auto hidden max-w-3xl px-4 pb-16">
      <div class="rounded-2xl bg-mint p-6">
        <h2 class="font-display text-2xl text-forest">Bestillingen er mottatt</h2>
        <p class="mt-2 text-sm leading-6">Referanse: <strong data-referanse></strong></p>
        <ul data-linjer class="mt-4"></ul>
        <p data-total class="mt-4 text-xl font-semibold text-forest"></p>
        <p data-arsavtale class="mt-2 hidden text-sm font-semibold text-forest"></p>
        <p data-mva class="mt-1 text-sm"></p>
        <p class="mt-3 text-sm leading-6">Du får svar fra oss innen 1 virkedag, med neste steg: pris, spørsmål om underlag eller forslag til tidspunkt.</p>
      </div>
    </div>
    {faq_section(faqs)}
    """
    page(
        filename="bestill.html",
        title="Skreddersy og bestill tjenester i Bergen | Fasaderen AS",
        description=f"Skreddersy og bestill fasadevask, takvask og utvendig vedlikehold hos Fasaderen AS i {LOCAL_AREA}. Spesifisert prisestimat inkl. mva for privat, borettslag og sameie, og eks. mva for næring.",
        canonical=f"{SITE}/bestill",
        active="/bestill",
        service="generell",
        body=body,
        schema=[
            local_business(),
            {
                "@type": "Service",
                "name": "Skreddersy og bestill tjenester",
                "provider": {"@id": f"{SITE}/#bedrift"},
                "areaServed": AREAS,
                "description": "Spesifisert bestilling av utvendig vedlikehold med prisestimat inkl. mva.",
            },
            faq_schema(faqs),
            crumbs([("Forside", f"{SITE}/"), ("Bestill", f"{SITE}/bestill")]),
        ],
    )


def main() -> None:
    write_index()
    write_services()
    write_om_oss()
    write_kjemi()
    write_privacy()
    write_bestill()
    print("Generated 17 HTML pages")


if __name__ == "__main__":
    main()
