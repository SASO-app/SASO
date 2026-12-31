import { Link } from 'react-router-dom'
import logo from '../assets/logo/fasaderen-icon.png'

export default function Personvern() {
  return (
    <div className="min-h-screen bg-white">
      <header className="border-b border-gray-100 py-4">
        <div className="mx-auto flex max-w-3xl items-center gap-3 px-4">
          <Link to="/" className="flex items-center gap-2 text-navy hover:opacity-80">
            <img src={logo} alt="Fasaderen" className="h-8 w-auto" />
            <span className="font-display text-base font-bold tracking-wide">FASADEREN</span>
          </Link>
        </div>
      </header>

      <main className="mx-auto max-w-3xl px-4 py-12 sm:px-6">
        <h1 className="mb-2 text-3xl font-black text-navy">Personvernerklæring</h1>
        <p className="mb-10 text-sm text-gray-400">Sist oppdatert: november 2026</p>

        <section className="prose prose-sm max-w-none text-gray-700 [&_h2]:mb-3 [&_h2]:mt-8 [&_h2]:text-lg [&_h2]:font-bold [&_h2]:text-navy [&_p]:mb-4 [&_ul]:mb-4 [&_ul]:space-y-1 [&_ul]:pl-5 [&_ul]:list-disc">

          <h2>1. Behandlingsansvarlig</h2>
          <p>
            Fasaderen AS<br />
            Valavegen 50, 5355 Knarrevik<br />
            E-post: <a href="mailto:post@fasaderen.no" className="text-sky underline">post@fasaderen.no</a><br />
            Telefon: <a href="tel:+4755590555" className="text-sky underline">555 90 555</a>
          </p>

          <h2>2. Hvilke opplysninger samler vi inn</h2>
          <p>Når du fyller ut et kontakt- eller tilbudsskjema på fasaderen.no, samler vi inn:</p>
          <ul>
            <li>Navn</li>
            <li>Telefonnummer</li>
            <li>E-postadresse</li>
            <li>Adresse (gateadresse, postnummer og poststed)</li>
            <li>Ønsket tjeneste og eventuelle meldinger du skriver</li>
          </ul>
          <p>
            Vi samler ikke inn betalingsinformasjon, og vi bruker ikke informasjonskapsler (cookies)
            til sporing eller markedsføring.
          </p>

          <h2>3. Formål og rettslig grunnlag</h2>
          <p>
            Opplysningene brukes utelukkende for å besvare din henvendelse, gi deg et pristilbud og
            avtale eventuell befaring. Rettslig grunnlag er berettiget interesse (GDPR art. 6 nr. 1
            bokstav f) og, der relevant, oppfyllelse av en avtale (art. 6 nr. 1 bokstav b).
          </p>
          <p>Vi bruker aldri opplysningene dine til reklame fra tredjeparter.</p>

          <h2>4. Hvor lagres opplysningene</h2>
          <p>Skjemainnsendinger lagres på to steder:</p>
          <ul>
            <li>
              <strong>Netlify Forms</strong> – en infrastrukturtjeneste driftet av Netlify Inc. (USA).
              Data lagres inntil vi manuelt sletter dem i dashboardet.
            </li>
            <li>
              <strong>Fasaderen CRM</strong> – et internt system basert på Google Apps Script og
              Google Sheets, tilgjengelig kun for Fasaderen-ansatte. Data lagres i EU-regionen
              til Google Workspace.
            </li>
          </ul>

          <h2>5. Deling med tredjeparter</h2>
          <p>
            Vi deler ikke personopplysninger med andre selskaper for kommersielle formål.
            Databehandlerne nevnt ovenfor (Netlify, Google) er bundet av databehandleravtaler
            og behandler data utelukkende på våre vegne.
          </p>

          <h2>6. Lagringstid</h2>
          <p>
            Vi oppbevarer opplysningene så lenge det er nødvendig for å følge opp henvendelsen,
            normalt inntil 12 måneder. Deretter slettes de med mindre en avtale er inngått
            som krever lengre oppbevaring.
          </p>

          <h2>7. Dine rettigheter</h2>
          <p>Du har rett til å:</p>
          <ul>
            <li>Få innsyn i hvilke opplysninger vi har om deg</li>
            <li>Kreve retting eller sletting</li>
            <li>Trekke tilbake samtykke der behandlingen er basert på samtykke</li>
            <li>Klage til Datatilsynet (datatilsynet.no)</li>
          </ul>
          <p>
            For å benytte deg av rettighetene, ta kontakt på{' '}
            <a href="mailto:post@fasaderen.no" className="text-sky underline">post@fasaderen.no</a>.
            Vi svarer innen 30 dager.
          </p>

          <h2>8. Sikkerhet</h2>
          <p>
            All kommunikasjon mellom nettleseren og fasaderen.no er kryptert med TLS (HTTPS).
            Tilgang til CRM er begrenset med passord og to-faktor-autentisering.
          </p>

          <h2>9. Endringer</h2>
          <p>
            Vi kan oppdatere denne erklæringen. Vesentlige endringer varsles på nettsiden.
            Dato øverst på siden viser når erklæringen sist ble revidert.
          </p>
        </section>
      </main>

      <footer className="border-t border-gray-100 py-6 text-center text-xs text-gray-400">
        © {new Date().getFullYear()} Fasaderen AS ·{' '}
        <Link to="/" className="underline hover:text-gray-600">Tilbake til forsiden</Link>
      </footer>
    </div>
  )
}
