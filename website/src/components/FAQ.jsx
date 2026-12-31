import { useState } from 'react'

const FAQS = [
  {
    q: 'Hvilke områder dekker dere?',
    a: 'Vi tar oppdrag i Bergen, Askøy, Sotra, Øygarden, Bjørnafjorden og Alver. Ta kontakt for oppdrag utenfor disse kommunene.',
  },
  {
    q: 'Hva koster fasadevask og takvask?',
    a: 'Fasadevask fra 49 kr/m² inkl. mva, minimum 5 000 kr inkl. mva. Kjemisk takbehandling (mosebehandling) fra 125 kr/m² inkl. mva. Fast pris gis alltid skriftlig etter befaring og mål.',
  },
  {
    q: 'Hva er forskjellen på takvask og kjemisk takbehandling?',
    a: 'Kjemisk takbehandling er en behandling som blir sittende på taksteinen og virker mot alger, lav og mose over tid. Den skylles ikke av. Under arbeidet fuktes og skylles omgivelsene grundig.',
  },
  {
    q: 'Er takfornying det samme som omlekking?',
    a: 'Nei. Takfornying betyr vask og overflatebehandling av eksisterende takstein. Etter at taket er rent og tørt, legges to strøk Gjøco Taksteinolje (Premium Care). Pris fra 550 kr/m² inkl. mva.',
  },
  {
    q: 'Får jeg dokumentasjon på jobben?',
    a: 'Ja. Tilstand dokumenteres med bilder av overflater før og etter. Omfanget av skriftlig rapport avtales per oppdrag. For en strukturell vurdering anbefaler vi en uavhengig takstmann.',
  },
  {
    q: 'Hvem varsler beboerne i et borettslag?',
    a: 'Vi varsler beboerne gjennom styret med informasjon om arbeid, tidspunkt og eventuelle tiltak. Styret godkjenner innhold og distribusjon.',
  },
]

export default function FAQ() {
  const [open, setOpen] = useState(null)

  return (
    <section className="bg-white py-16 sm:py-20">
      <div className="mx-auto max-w-3xl px-4 sm:px-6">
        <h2 className="mb-10 text-center text-3xl font-extrabold text-navy sm:text-4xl">
          Ofte stilte spørsmål
        </h2>
        <div className="divide-y divide-gray-200">
          {FAQS.map((faq, i) => (
            <div key={i}>
              <button
                onClick={() => setOpen(open === i ? null : i)}
                className="flex w-full items-center justify-between gap-4 py-4 text-left"
              >
                <span className="text-base font-semibold text-navy">{faq.q}</span>
                <svg
                  className={`h-5 w-5 flex-shrink-0 text-sky transition-transform duration-200 ${
                    open === i ? 'rotate-180' : ''
                  }`}
                  fill="none" viewBox="0 0 24 24" stroke="currentColor"
                >
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M19 9l-7 7-7-7" />
                </svg>
              </button>
              {open === i && (
                <p className="pb-4 text-sm leading-relaxed text-gray-600">{faq.a}</p>
              )}
            </div>
          ))}
        </div>
      </div>
    </section>
  )
}
