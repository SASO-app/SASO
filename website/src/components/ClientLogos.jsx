const CLIENTS = [
  { name: 'Frydenbø Eiendom', logo: '/logos/frydenboe.png' },
  { name: 'BOB', logo: '/logos/bob.png' },
  { name: 'OBOS', logo: '/logos/obos.png' },
  { name: 'SASO Eiendom', logo: '/logos/saso-eiendom.png' },
  { name: 'Monsen Malerservice', logo: '/logos/monsen.png' },
  { name: 'DURI', logo: '/logos/duri.png' },
]

export default function ClientLogos() {
  return (
    <section className="bg-white py-16 sm:py-20">
      <div className="mx-auto max-w-4xl px-4 sm:px-6">
        <p className="text-center text-lg text-gray-400 sm:text-xl">Noen av våre fornøyde bedriftskunder</p>

        <div className="mt-12 grid grid-cols-2 sm:grid-cols-3">
          {CLIENTS.map((client, i) => {
            const col = i % 3
            const totalRows = Math.ceil(CLIENTS.length / 3)
            const row = Math.floor(i / 3)
            const isLastRow = row === totalRows - 1
            const className = [
              'flex items-center justify-center px-6 py-10',
              isLastRow ? '' : 'border-b border-gray-100',
              col < 2 ? 'border-r border-gray-100' : '',
            ]
              .filter(Boolean)
              .join(' ')

            return (
              <div key={client.name} className={className}>
                <img
                  src={client.logo}
                  alt={client.name}
                  className="h-10 max-w-[160px] object-contain opacity-75 transition-opacity hover:opacity-100"
                />
              </div>
            )
          })}
        </div>
      </div>
    </section>
  )
}
