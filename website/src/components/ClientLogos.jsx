const CLIENTS = [
  { name: 'Frydenbø Eiendom', logo: '/logos/frydenboe.png' },
  { name: 'BOB', logo: '/logos/bob.png' },
  { name: 'SASO Eiendom', logo: '/logos/saso-eiendom.png' },
  { name: 'Monsen Malerservice', logo: '/logos/monsen.png' },
  { name: 'DURI', logo: '/logos/duri.png' },
]

export default function ClientLogos() {
  return (
    <section className="bg-[#f4f6ef] py-12 sm:py-16">
      <p className="mb-10 text-center text-xs font-bold uppercase tracking-[0.2em] text-gray-400">
        Noen av våre fornøyde bedriftskunder
      </p>

      <div className="mx-auto flex max-w-5xl flex-wrap items-center justify-center gap-x-10 gap-y-8 px-8 sm:gap-x-16">
        {CLIENTS.map((client) => (
          <div
            key={client.name}
            className="flex h-14 w-36 flex-shrink-0 items-center justify-center sm:h-16 sm:w-40"
          >
            <img
              src={client.logo}
              alt={client.name}
              className="max-h-full max-w-full object-contain opacity-70 transition-opacity hover:opacity-100"
            />
          </div>
        ))}
      </div>
    </section>
  )
}
