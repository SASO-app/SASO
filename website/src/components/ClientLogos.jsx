const CLIENTS = [
  { name: 'Frydenbø Eiendom', logo: '/logos/frydenboe.png' },
  { name: 'BOB', logo: '/logos/bob.png' },
  { name: 'SASO Eiendom', logo: '/logos/saso-eiendom.png' },
  { name: 'Monsen Malerservice', logo: '/logos/monsen.png' },
  { name: 'DURI', logo: '/logos/duri.png' },
]

export default function ClientLogos() {
  const doubled = [...CLIENTS, ...CLIENTS]

  return (
    <>
      <style>{`
        @keyframes marquee {
          from { transform: translateX(0); }
          to   { transform: translateX(-50%); }
        }
        .marquee-track {
          animation: marquee 28s linear infinite;
        }
        .marquee-track:hover {
          animation-play-state: paused;
        }
      `}</style>

      <section className="overflow-hidden bg-[#f4f6ef] py-12 sm:py-16">
        <p className="mb-10 text-center text-xs font-bold uppercase tracking-[0.2em] text-gray-400">
          Noen av våre fornøyde bedriftskunder
        </p>

        <div className="overflow-hidden">
          <div className="marquee-track flex w-max items-center gap-16 px-8">
            {doubled.map((client, i) => (
              <div
                key={i}
                className="flex flex-shrink-0 items-center justify-center"
                style={{ width: 160 }}
              >
                <img
                  src={client.logo}
                  alt={client.name}
                  className="max-h-12 max-w-[140px] object-contain opacity-70 transition-opacity hover:opacity-100"
                />
              </div>
            ))}
          </div>
        </div>
      </section>
    </>
  )
}
