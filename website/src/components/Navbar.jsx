import { useState, useRef, useEffect } from 'react'
import { Link } from 'react-router-dom'
import { useQuoteModal } from '../context/QuoteModalContext'
import logo from '../assets/logo/fasaderen-icon.png'

const TJENESTER = [
  {
    category: 'Tak og beslag',
    items: ['Taksjekk & takbehandling', 'Takfornying', 'Takrennerens', 'Pipe og taksikring'],
  },
  {
    category: 'Fasade og glass',
    items: ['Fasadevask', 'Vinduspuss', 'Fasademaling'],
  },
  {
    category: 'Stein, mur og beskyttelse',
    items: ['Impregnering', 'Gårdsplass og mur'],
  },
]

export default function Navbar() {
  const { openModal } = useQuoteModal()
  const [menuOpen, setMenuOpen] = useState(false)
  const [dropOpen, setDropOpen] = useState(false)
  const dropRef = useRef(null)

  useEffect(() => {
    function handleClick(e) {
      if (dropRef.current && !dropRef.current.contains(e.target)) setDropOpen(false)
    }
    document.addEventListener('mousedown', handleClick)
    return () => document.removeEventListener('mousedown', handleClick)
  }, [])

  return (
    <header className="sticky top-0 z-40 border-b border-gray-100 bg-white/90 backdrop-blur">
      <div className="mx-auto flex max-w-6xl items-center justify-between px-4 py-3 sm:px-6">
        <Link to="/" className="flex items-center gap-2">
          <img src={logo} alt="Fasaderen" className="h-9 w-auto" />
          <span className="font-display text-lg font-bold tracking-wide text-navy">FASADEREN</span>
        </Link>

        <nav className="hidden items-center gap-6 lg:flex">
          <div ref={dropRef} className="relative">
            <button
              onClick={() => setDropOpen((o) => !o)}
              className="flex items-center gap-1 text-sm font-medium text-gray-600 transition hover:text-navy"
            >
              Tjenester
              <svg
                className={`h-3.5 w-3.5 transition-transform ${dropOpen ? 'rotate-180' : ''}`}
                fill="none" viewBox="0 0 24 24" stroke="currentColor"
              >
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M19 9l-7 7-7-7" />
              </svg>
            </button>

            {dropOpen && (
              <div className="absolute left-0 top-full mt-2 w-64 rounded-xl border border-gray-100 bg-white py-3 shadow-xl">
                {TJENESTER.map((group) => (
                  <div key={group.category} className="px-4 py-2">
                    <p className="mb-1 text-xs font-bold uppercase tracking-wide text-gray-400">
                      {group.category}
                    </p>
                    {group.items.map((item) => (
                      <a
                        key={item}
                        href="#tjenester"
                        onClick={() => setDropOpen(false)}
                        className="block rounded px-2 py-1 text-sm text-gray-700 hover:bg-sky-light hover:text-navy"
                      >
                        {item}
                      </a>
                    ))}
                  </div>
                ))}
              </div>
            )}
          </div>

          <Link to="/borettslag-og-sameie" className="text-sm font-medium text-gray-600 hover:text-navy">
            Borettslag & Sameie
          </Link>
          <a href="#teamet" className="text-sm font-medium text-gray-600 hover:text-navy">
            Om oss
          </a>
        </nav>

        <div className="hidden items-center gap-4 lg:flex">
          <a href="tel:+4755590555" className="text-sm font-semibold text-navy">
            55 59 05 55
          </a>
          <button
            onClick={() => openModal()}
            className="rounded-full bg-cta px-5 py-2 text-sm font-bold text-white shadow-md shadow-cta/30 transition hover:bg-cta-dark"
          >
            START VURDERING
          </button>
        </div>

        <button
          className="flex flex-col gap-1.5 p-2 lg:hidden"
          aria-label="Meny"
          onClick={() => setMenuOpen(!menuOpen)}
        >
          <span className="block h-0.5 w-6 bg-navy" />
          <span className="block h-0.5 w-6 bg-navy" />
          <span className="block h-0.5 w-6 bg-navy" />
        </button>
      </div>

      {menuOpen && (
        <div className="border-t border-gray-100 bg-white px-4 py-4 lg:hidden">
          <nav className="flex flex-col gap-3">
            <a
              href="#tjenester"
              onClick={() => setMenuOpen(false)}
              className="text-base font-medium text-gray-700"
            >
              Tjenester
            </a>
            <Link
              to="/borettslag-og-sameie"
              onClick={() => setMenuOpen(false)}
              className="text-base font-medium text-gray-700"
            >
              Borettslag & Sameie
            </Link>
            <a
              href="#teamet"
              onClick={() => setMenuOpen(false)}
              className="text-base font-medium text-gray-700"
            >
              Om oss
            </a>
            <a href="tel:+4755590555" className="text-base font-medium text-gray-700">
              55 59 05 55
            </a>
          </nav>
          <button
            onClick={() => { setMenuOpen(false); openModal() }}
            className="mt-4 w-full rounded-full bg-cta px-5 py-3 text-sm font-bold text-white shadow-md shadow-cta/30"
          >
            START VURDERING
          </button>
        </div>
      )}
    </header>
  )
}
