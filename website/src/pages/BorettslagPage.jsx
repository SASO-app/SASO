import { useQuoteModal } from '../context/QuoteModalContext'
import Navbar from '../components/Navbar'
import Footer from '../components/Footer'
import QuoteModal from '../components/QuoteModal'
import ClientLogos from '../components/ClientLogos'
import { QuoteModalProvider } from '../context/QuoteModalContext'
import FAQ from '../components/FAQ'

const TRUST_BLOCKS = [
  { value: '21 m', label: 'Rekkevidde fra bakken', desc: 'Med karbonstenger og avionisert vann. Lift og rigg for større høyder.' },
  { value: '10 mill.', label: 'Ansvarsforsikring', desc: 'På alle oppdrag. Org.nr. 936 139 264 MVA.' },
  { value: 'Før/etter', label: 'Fotodokumentasjon', desc: 'Systematisk bildedokumentasjon av tilstand og utført arbeid.' },
  { value: '1 virkedag', label: 'Responstid', desc: 'Vi svarer på alle henvendelser innen én virkedag.' },
]

const SERVICES = [
  { name: 'Fasadevask', price: 'fra 49 kr/m² inkl. mva', min: 'min. 5 000 kr' },
  { name: 'Kjemisk takbehandling', price: 'fra 125 kr/m² inkl. mva', min: null },
  { name: 'Takrennerens', price: 'fra 50 kr/lm inkl. mva', min: 'min. 2 500 kr' },
  { name: 'Vinduspuss', price: 'fra 70 kr/vindu inkl. mva', min: 'min. 1 900 kr' },
  { name: 'Tilstandsrapport tak', price: '4 900 kr inkl. mva', min: null },
  { name: 'Årlig Takvakt', price: '3 500–3 900 kr/år', min: 'standard borettslag' },
]

function BorettslagContent() {
  const { openModal } = useQuoteModal()

  return (
    <>
      <Navbar />
      <main>
        {/* Hero */}
        <section className="relative overflow-hidden bg-navy text-white">
          <div className="absolute inset-0 bg-gradient-to-br from-navy/80 to-navy-dark/95" />
          <div className="relative mx-auto max-w-4xl px-4 py-20 text-center sm:py-28">
            <p className="mb-4 text-xs font-bold uppercase tracking-[0.2em] text-sage/80">
              For styreleder og forretningsfører
            </p>
            <h1 className="text-3xl font-extrabold leading-tight sm:text-4xl md:text-5xl">
              Borettslag og sameie
            </h1>
            <p className="mx-auto mt-5 max-w-xl text-base text-white/70 sm:text-lg">
              Priser inkl. mva — styret kan godkjenne tilstandsvurdering, rapport og planlagt arbeid
              i ett møte. Vi starter med en visuell overflatesjekk.
            </p>
            <div className="mt-8 flex flex-col items-center gap-4 sm:flex-row sm:justify-center">
              <button
                onClick={() => openModal()}
                className="rounded-full bg-cta px-8 py-3.5 text-base font-bold text-white shadow-lg shadow-cta/30 transition hover:scale-105 hover:bg-cta-dark"
              >
                START VURDERING →
              </button>
              <a
                href="tel:+4755590555"
                className="text-sm font-semibold text-white/70 hover:text-white"
              >
                Ring 55 59 05 55
              </a>
            </div>
          </div>
        </section>

        {/* Trust strip */}
        <div className="bg-navy/95 py-3.5">
          <div className="mx-auto flex max-w-5xl flex-wrap items-center justify-center gap-x-6 gap-y-2 px-4 text-xs font-bold uppercase tracking-[0.15em] text-sage">
            <span>Kostnadsfri vurdering</span>
            <span className="hidden text-sage/30 sm:inline">·</span>
            <span>10 mill. kr ansvarsforsikring</span>
            <span className="hidden text-sage/30 sm:inline">·</span>
            <span>Svar innen 1 virkedag</span>
            <span className="hidden text-sage/30 sm:inline">·</span>
            <span>5,0 ★ på Google</span>
          </div>
        </div>

        {/* Trust blocks */}
        <section className="bg-sky-light/40 py-14">
          <div className="mx-auto grid max-w-5xl gap-6 px-4 sm:grid-cols-2 sm:px-6 lg:grid-cols-4">
            {TRUST_BLOCKS.map((b) => (
              <div key={b.value} className="rounded-2xl bg-white p-5 shadow-sm ring-1 ring-black/5">
                <p className="text-2xl font-extrabold text-navy">{b.value}</p>
                <p className="mt-1 text-sm font-semibold text-sky">{b.label}</p>
                <p className="mt-2 text-xs text-gray-500">{b.desc}</p>
              </div>
            ))}
          </div>
        </section>

        {/* Pricing table */}
        <section className="bg-white py-16 sm:py-20">
          <div className="mx-auto max-w-4xl px-4 sm:px-6">
            <h2 className="mb-3 text-center text-3xl font-extrabold text-navy sm:text-4xl">
              Veiledende priser
            </h2>
            <p className="mx-auto mb-10 max-w-xl text-center text-sm text-gray-500">
              Fast pris gis alltid skriftlig etter befaring og mål. Lift, stillas, reise og
              kommunale tillatelser vises alltid som egne linjer.
            </p>
            <div className="overflow-hidden rounded-2xl ring-1 ring-gray-200">
              <table className="w-full">
                <thead>
                  <tr className="bg-navy text-white">
                    <th className="px-5 py-3 text-left text-sm font-semibold">Tjeneste</th>
                    <th className="px-5 py-3 text-right text-sm font-semibold">Pris</th>
                    <th className="hidden px-5 py-3 text-right text-sm font-semibold sm:table-cell">Minimumsbeløp</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-gray-100">
                  {SERVICES.map((s, i) => (
                    <tr key={s.name} className={i % 2 === 0 ? 'bg-white' : 'bg-gray-50'}>
                      <td className="px-5 py-3.5 text-sm font-medium text-navy">{s.name}</td>
                      <td className="px-5 py-3.5 text-right text-sm text-gray-700">{s.price}</td>
                      <td className="hidden px-5 py-3.5 text-right text-sm text-gray-500 sm:table-cell">
                        {s.min || '—'}
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>
        </section>

        {/* Process */}
        <section className="bg-sky-light/40 py-16 sm:py-20">
          <div className="mx-auto max-w-4xl px-4 sm:px-6">
            <h2 className="mb-10 text-center text-3xl font-extrabold text-navy sm:text-4xl">
              Metode og prosess
            </h2>
            <div className="grid gap-6 sm:grid-cols-3">
              {[
                {
                  step: '01',
                  title: 'Tilstandsvurdering',
                  desc: 'Visuell overflatesjekk av tak og fasade. Vi kan avtale et begrenset prøvefelt på større bygg.',
                },
                {
                  step: '02',
                  title: 'Tilstandsrapport',
                  desc: 'Rapport med fotodokumentasjon av vekst, tilstand og anbefalt metode. Styret godkjenner omfang.',
                },
                {
                  step: '03',
                  title: 'Planlagt arbeid',
                  desc: 'Gjennomføring med bildelogg før og etter. Beboere varsles gjennom styret.',
                },
              ].map((p) => (
                <div key={p.step} className="rounded-2xl bg-white p-6 shadow-sm ring-1 ring-black/5">
                  <span className="text-3xl font-extrabold text-sky/30">{p.step}</span>
                  <h3 className="mt-2 text-base font-bold text-navy">{p.title}</h3>
                  <p className="mt-2 text-sm text-gray-600">{p.desc}</p>
                </div>
              ))}
            </div>
          </div>
        </section>

        {/* Client logos */}
        <ClientLogos />

        {/* FAQ */}
        <FAQ />

        {/* CTA */}
        <section className="bg-navy py-16 text-white sm:py-20">
          <div className="mx-auto max-w-2xl px-4 text-center sm:px-6">
            <h2 className="text-3xl font-extrabold sm:text-4xl">
              Klar for en vurdering?
            </h2>
            <p className="mt-4 text-base text-white/70">
              Vi starter med en kostnadsfri overflatesjekk. Du bestemmer om du ønsker å gå videre.
            </p>
            <button
              onClick={() => openModal()}
              className="mt-8 rounded-full bg-cta px-8 py-3.5 text-base font-bold text-white shadow-lg shadow-cta/30 transition hover:scale-105 hover:bg-cta-dark"
            >
              START VURDERING →
            </button>
          </div>
        </section>
      </main>
      <Footer />
      <QuoteModal />
    </>
  )
}

export default function BorettslagPage() {
  return (
    <QuoteModalProvider>
      <BorettslagContent />
    </QuoteModalProvider>
  )
}
