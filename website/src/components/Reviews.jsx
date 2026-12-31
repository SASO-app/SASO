const REVIEWS = [
  {
    name: 'Marita Morlandstø',
    initials: 'MM',
    text: 'Veldig hyggelig og flink personale. Rask tilbakemelding, flott resultat og god pris. Vil anbefale Fasaderen til alle!',
  },
  {
    name: 'Alexander Stadheim',
    initials: 'AS',
    text: 'Godt resultat og god service. Fikk også nyttige råd om vedlikehold av taket fremover.',
  },
  {
    name: 'Kjell-Frode Sivertsen',
    initials: 'KS',
    text: 'Mosebehandling av tak samt full fasadevask. Ryddig og profesjonelt utført. Svært fornøyd!',
  },
  {
    name: 'Nina Elisabeth Skår',
    initials: 'NE',
    text: 'Takrennerens og fasadevask. Meget fornøyd med jobben som ble gjort.',
  },
]

function Stars({ size = 'md' }) {
  const cls = size === 'lg' ? 'h-6 w-6' : 'h-3.5 w-3.5'
  return (
    <div className="flex gap-0.5">
      {[...Array(5)].map((_, i) => (
        <svg key={i} className={`${cls} fill-cta`} viewBox="0 0 20 20">
          <path d="M9.049 2.927c.3-.921 1.603-.921 1.902 0l1.07 3.292a1 1 0 00.95.69h3.462c.969 0 1.371 1.24.588 1.81l-2.8 2.034a1 1 0 00-.364 1.118l1.07 3.292c.3.921-.755 1.688-1.54 1.118l-2.8-2.034a1 1 0 00-1.175 0l-2.8 2.034c-.784.57-1.838-.197-1.539-1.118l1.07-3.292a1 1 0 00-.364-1.118L2.98 8.72c-.783-.57-.38-1.81.588-1.81h3.461a1 1 0 00.951-.69l1.07-3.292z" />
        </svg>
      ))}
    </div>
  )
}

export default function Reviews() {
  return (
    <section id="omdomme" className="bg-cream py-16 sm:py-20">
      <div className="mx-auto max-w-6xl px-4 sm:px-6">
        <div className="mb-10 text-center">
          <Stars size="lg" />
          <h2 className="mt-3 text-2xl font-bold text-navy sm:text-3xl">
            5,0 av 5 — 19 anmeldelser på Google
          </h2>
          <a
            href="https://www.google.com/maps/search/Fasaderen+AS"
            target="_blank"
            rel="noopener noreferrer"
            className="mt-2 inline-block text-sm text-sky underline underline-offset-4 hover:text-navy"
          >
            Les alle anmeldelser på Google →
          </a>
        </div>

        <div className="grid gap-5 sm:grid-cols-2 lg:grid-cols-4">
          {REVIEWS.map((r) => (
            <div
              key={r.name}
              className="rounded-2xl bg-white p-5 shadow-sm ring-1 ring-black/5"
            >
              <div className="mb-3 flex items-center gap-3">
                <div className="flex h-9 w-9 flex-shrink-0 items-center justify-center rounded-full bg-navy text-sm font-bold text-white">
                  {r.initials}
                </div>
                <div>
                  <p className="text-sm font-semibold text-navy">{r.name}</p>
                  <Stars />
                </div>
              </div>
              <p className="text-sm leading-relaxed text-gray-600">"{r.text}"</p>
            </div>
          ))}
        </div>
      </div>
    </section>
  )
}
