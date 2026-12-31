import { useQuoteModal } from '../context/QuoteModalContext'

const TRUST = [
  'Kostnadsfri vurdering',
  '10 mill. kr ansvarsforsikring',
  'Svar innen 1 virkedag',
  '5,0 ★ på Google',
]

export default function Hero() {
  const { openModal } = useQuoteModal()

  return (
    <>
      <section id="hjem" className="relative overflow-hidden bg-navy text-white">
        <video
          autoPlay muted loop playsInline preload="metadata"
          className="absolute inset-0 h-full w-full object-cover"
        >
          <source src="/Fasaderen%20Drone.mp4" type="video/mp4" />
        </video>

        <div className="absolute inset-0 bg-gradient-to-br from-navy/75 via-navy-dark/70 to-black/60" />

        <div className="relative mx-auto flex max-w-4xl flex-col items-center px-4 py-20 text-center sm:py-28">
          <p className="mb-5 text-xs font-bold uppercase tracking-[0.2em] text-sage/80">
            Bergen · Øygarden · Askøy · Sotra · Bjørnafjorden · Alver
          </p>

          <h1 className="max-w-2xl text-3xl font-extrabold leading-tight sm:text-4xl md:text-5xl">
            Teknisk bevaring av tak og fasade
          </h1>

          <p className="mt-5 max-w-xl text-base text-white/70 sm:text-lg">
            Vi vurderer tak, fasade og utearealer etter underlag, fukt og vekst — og velger riktig
            metode. Dokumentert med før- og etterbilder.
          </p>

          <div className="mt-8 flex flex-col items-center gap-4 sm:flex-row">
            <button
              onClick={() => openModal()}
              className="rounded-full bg-cta px-8 py-3.5 text-base font-bold text-white shadow-lg shadow-cta/30 transition hover:scale-105 hover:bg-cta-dark"
            >
              START VURDERING →
            </button>
            <a
              href="tel:+4755590555"
              className="text-sm font-semibold text-white/70 transition hover:text-white"
            >
              Ring 55 59 05 55
            </a>
          </div>
        </div>
      </section>

      <div className="bg-navy/95 py-3.5">
        <div className="mx-auto flex max-w-5xl flex-wrap items-center justify-center gap-x-6 gap-y-2 px-4">
          {TRUST.map((item, i) => (
            <span key={item} className="flex items-center gap-2 text-xs font-bold uppercase tracking-[0.15em] text-sage">
              {i > 0 && <span className="hidden text-sage/30 sm:inline">·</span>}
              {item}
            </span>
          ))}
        </div>
      </div>
    </>
  )
}
