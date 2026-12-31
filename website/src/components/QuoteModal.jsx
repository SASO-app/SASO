import { useEffect, useState } from 'react'
import { useQuoteModal } from '../context/QuoteModalContext'
import FormSuccessSteps from './FormSuccessSteps'

const CRM_URL = 'https://script.google.com/macros/s/AKfycbzRKZc8b2A_aMYwIO0xKRkkHODm4ZNXG-9D6-0nvUYPn_CtC1gzkhJ8gFA_azfHhrKi/exec'

const SERVICES = [
  'Fasadevask',
  'Takbehandling',
  'Takfornying',
  'Takrennerens',
  'Vinduspuss',
  'Impregnering',
  'Vedlikeholdsavtaler',
  'Fasademaling',
  'Pipe og taksikring',
  'Gårdsplass/mur/stein',
  'Utvendig vedlikehold',
]

function encodeForm(data) {
  return Object.keys(data)
    .map((key) => `${encodeURIComponent(key)}=${encodeURIComponent(data[key])}`)
    .join('&')
}

const INPUT = 'w-full rounded-lg border border-gray-300 px-3 py-2.5 text-sm outline-none focus:border-sky focus:ring-2 focus:ring-sky/30'

export default function QuoteModal() {
  const { isOpen, closeModal, preselectedService } = useQuoteModal()
  const [step, setStep] = useState(1)
  const [status, setStatus] = useState('idle')
  const [crmError, setCrmError] = useState(null)
  const [form, setForm] = useState({
    adresse: '',
    byggtype: 'Privatbolig',
    borettslagNavn: '',
    services: [],
    vinduspussUpsell: false,
    name: '',
    phone: '',
    email: '',
    message: '',
  })

  useEffect(() => {
    if (isOpen) {
      setStep(1)
      setStatus('idle')
      setCrmError(null)
      const preselected = preselectedService
        ? SERVICES.find((s) => s.toLowerCase().includes(preselectedService.toLowerCase())) || ''
        : ''
      setForm((f) => ({ ...f, services: preselected ? [preselected] : [] }))
      document.body.style.overflow = 'hidden'
    } else {
      document.body.style.overflow = ''
    }
    return () => { document.body.style.overflow = '' }
  }, [isOpen, preselectedService])

  if (!isOpen) return null

  const toggleService = (s) => {
    setForm((f) => ({
      ...f,
      services: f.services.includes(s) ? f.services.filter((x) => x !== s) : [...f.services, s],
    }))
  }

  const hasFasadevask = form.services.includes('Fasadevask')

  const handleSubmit = async (e) => {
    e.preventDefault()
    setStatus('sending')
    setCrmError(null)

    const allServices = [...form.services]
    if (form.vinduspussUpsell && !allServices.includes('Vinduspuss')) allServices.push('Vinduspuss')

    const data = {
      skjema: 'quote',
      navn: form.name,
      telefon: form.phone,
      epost: form.email,
      adresse: form.adresse,
      tjeneste: allServices,
      kundetype: form.byggtype === 'Privatbolig' ? 'Privat' : 'Bedrift / borettslag / sameie',
      melding: form.borettslagNavn
        ? `Borettslag/sameie: ${form.borettslagNavn}${form.message ? '\n' + form.message : ''}`
        : form.message,
      side: location.href,
      nettside: '',
    }

    let crmOk = false, crmFeil = null
    try {
      const r = await fetch(CRM_URL, {
        method: 'POST',
        headers: { 'Content-Type': 'text/plain;charset=utf-8' },
        body: JSON.stringify(data),
      })
      const d = await r.json()
      crmOk = d.ok === true
      if (!crmOk) crmFeil = d.feil || null
    } catch (err) { console.error('[CRM]', err) }

    let netlifyOk = false
    try {
      const response = await fetch('/', {
        method: 'POST',
        headers: { 'Content-Type': 'application/x-www-form-urlencoded' },
        body: encodeForm({
          'form-name': 'quote',
          name: form.name,
          phone: form.phone,
          email: form.email,
          address: form.adresse,
          service: allServices.join(', '),
          message: data.melding,
          kundetype: data.kundetype,
        }),
      })
      netlifyOk = response.ok
    } catch {}

    if (crmOk || netlifyOk) setStatus('success')
    else if (crmFeil) { setCrmError(crmFeil); setStatus('idle') }
    else setStatus('error')
  }

  return (
    <div
      className="fixed inset-0 z-50 flex items-center justify-center bg-black/60 p-4"
      onClick={closeModal}
    >
      <div
        className="relative w-full max-w-lg rounded-2xl bg-white shadow-2xl"
        onClick={(e) => e.stopPropagation()}
      >
        <div className="flex items-center justify-between border-b border-gray-100 px-6 py-4">
          <div>
            <h3 className="text-base font-bold text-navy">Vurdering av adressen din</h3>
            {status !== 'success' && (
              <p className="text-xs text-gray-400">Steg {step} av 2</p>
            )}
          </div>
          <button
            onClick={closeModal}
            aria-label="Lukk"
            className="text-2xl leading-none text-gray-400 hover:text-gray-600"
          >
            &times;
          </button>
        </div>

        <div className="max-h-[80vh] overflow-y-auto px-6 py-5">
          {status === 'success' ? (
            <FormSuccessSteps
              onClose={closeModal}
              note="Vi svarer innen 1 virkedag med neste steg — pris, spørsmål om underlaget og forslag til tidspunkt."
            />
          ) : step === 1 ? (
            <div className="space-y-4">
              <div>
                <label className="mb-1 block text-sm font-medium text-gray-700">
                  Adresse eller byggnavn
                </label>
                <input
                  value={form.adresse}
                  onChange={(e) => setForm((f) => ({ ...f, adresse: e.target.value }))}
                  placeholder="Gateveien 1, Bergen"
                  className={INPUT}
                />
              </div>

              <div>
                <label className="mb-2 block text-sm font-medium text-gray-700">Byggtype</label>
                <div className="flex gap-3">
                  {['Privatbolig', 'Borettslag, sameie & næring'].map((t) => (
                    <button
                      key={t}
                      type="button"
                      onClick={() => setForm((f) => ({ ...f, byggtype: t }))}
                      className={`flex-1 rounded-lg border px-3 py-2 text-xs font-medium transition sm:text-sm ${
                        form.byggtype === t
                          ? 'border-sky bg-sky/10 text-navy'
                          : 'border-gray-200 text-gray-600 hover:border-sky/50'
                      }`}
                    >
                      {t}
                    </button>
                  ))}
                </div>
              </div>

              {form.byggtype !== 'Privatbolig' && (
                <div>
                  <label className="mb-1 block text-sm font-medium text-gray-700">
                    Navn på borettslag / sameie
                  </label>
                  <input
                    value={form.borettslagNavn}
                    onChange={(e) => setForm((f) => ({ ...f, borettslagNavn: e.target.value }))}
                    placeholder="Strandlien Borettslag"
                    className={INPUT}
                  />
                </div>
              )}

              <div>
                <label className="mb-2 block text-sm font-medium text-gray-700">
                  Hva trenger du hjelp med?{' '}
                  <span className="font-normal text-gray-400">(valgfritt)</span>
                </label>
                <div className="grid grid-cols-2 gap-2 sm:grid-cols-3">
                  {SERVICES.map((s) => (
                    <label
                      key={s}
                      className={`flex cursor-pointer items-center gap-2 rounded-lg border px-3 py-2 text-xs font-medium transition ${
                        form.services.includes(s)
                          ? 'border-sky bg-sky/10 text-navy'
                          : 'border-gray-200 text-gray-600 hover:border-sky/40'
                      }`}
                    >
                      <input
                        type="checkbox"
                        className="accent-sky"
                        checked={form.services.includes(s)}
                        onChange={() => toggleService(s)}
                      />
                      {s}
                    </label>
                  ))}
                </div>
              </div>

              {hasFasadevask && (
                <label className="flex cursor-pointer items-center gap-3 rounded-xl border border-cta/40 bg-cta/5 px-4 py-3">
                  <input
                    type="checkbox"
                    className="accent-cta"
                    checked={form.vinduspussUpsell}
                    onChange={(e) => setForm((f) => ({ ...f, vinduspussUpsell: e.target.checked }))}
                  />
                  <div>
                    <span className="text-sm font-medium text-navy">Legg til vinduspuss</span>
                    <span className="ml-2 rounded-full bg-cta/10 px-2 py-0.5 text-xs font-bold text-cta">
                      10% rabatt
                    </span>
                    <p className="mt-0.5 text-xs text-gray-500">
                      Kombinér fasadevask og vinduspuss til lavere pris
                    </p>
                  </div>
                </label>
              )}

              <button
                onClick={() => setStep(2)}
                className="w-full rounded-full bg-navy px-6 py-3 text-sm font-bold text-white transition hover:bg-navy/90"
              >
                Neste →
              </button>
            </div>
          ) : (
            <form onSubmit={handleSubmit} name="quote" data-netlify="true" className="space-y-4">
              <input type="hidden" name="form-name" value="quote" />

              <div>
                <label className="mb-1 block text-sm font-medium text-gray-700">Navn *</label>
                <input
                  required
                  value={form.name}
                  onChange={(e) => setForm((f) => ({ ...f, name: e.target.value }))}
                  placeholder="Ola Nordmann"
                  className={INPUT}
                />
              </div>

              <div className="flex gap-3">
                <div className="flex-1">
                  <label className="mb-1 block text-sm font-medium text-gray-700">Telefon *</label>
                  <input
                    required
                    type="tel"
                    value={form.phone}
                    onChange={(e) => setForm((f) => ({ ...f, phone: e.target.value }))}
                    placeholder="123 45 678"
                    className={INPUT}
                  />
                </div>
                <div className="flex-1">
                  <label className="mb-1 block text-sm font-medium text-gray-700">E-post</label>
                  <input
                    type="email"
                    value={form.email}
                    onChange={(e) => setForm((f) => ({ ...f, email: e.target.value }))}
                    placeholder="ola@epost.no"
                    className={INPUT}
                  />
                </div>
              </div>

              <div>
                <label className="mb-1 block text-sm font-medium text-gray-700">
                  Kommentar <span className="font-normal text-gray-400">(valgfritt)</span>
                </label>
                <textarea
                  value={form.message}
                  onChange={(e) => setForm((f) => ({ ...f, message: e.target.value }))}
                  rows={2}
                  placeholder="Beskriv kort hva du ønsker hjelp med"
                  className={INPUT}
                />
              </div>

              <div className="rounded-lg bg-sky-light/50 px-4 py-3 text-xs text-gray-600">
                Vi svarer innen <strong>1 virkedag</strong> med neste steg — pris, spørsmål om
                underlaget og forslag til tidspunkt.
              </div>

              {(status === 'error' || crmError) && (
                <p className="text-sm text-red-600">
                  {crmError ||
                    'Noe gikk galt. Ring oss på 55 59 05 55 eller send e-post til post@fasaderen.no.'}
                </p>
              )}

              <div className="flex gap-3">
                <button
                  type="button"
                  onClick={() => setStep(1)}
                  className="rounded-full border border-gray-300 px-5 py-2.5 text-sm font-medium text-gray-600 hover:bg-gray-50"
                >
                  ← Tilbake
                </button>
                <button
                  type="submit"
                  disabled={status === 'sending'}
                  className="flex-1 rounded-full bg-cta px-6 py-2.5 text-sm font-bold text-white shadow-lg shadow-cta/30 transition hover:bg-cta-dark disabled:opacity-60"
                >
                  {status === 'sending' ? 'Sender...' : 'Send forespørsel til Fasaderen'}
                </button>
              </div>

              <p className="text-center text-xs text-gray-400">
                Forespørselen er uforpliktende. Du bestemmer selv om du ønsker å gå videre.{' '}
                <a href="/personvern" className="underline">
                  Personvern
                </a>
              </p>
            </form>
          )}
        </div>
      </div>
    </div>
  )
}
