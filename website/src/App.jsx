import { Routes, Route } from 'react-router-dom'
import { QuoteModalProvider } from './context/QuoteModalContext'
import Navbar from './components/Navbar'
import Hero from './components/Hero'
import ClientLogos from './components/ClientLogos'
import Services from './components/Services'
import WhyUs from './components/WhyUs'
import Team from './components/Team'
import Process from './components/Process'
import Gallery from './components/Gallery'
import Reviews from './components/Reviews'
import FAQ from './components/FAQ'
import CTASection from './components/CTASection'
import Footer from './components/Footer'
import StickyCTA from './components/StickyCTA'
import QuoteModal from './components/QuoteModal'
import ScrollOfferPopup from './components/ScrollOfferPopup'
import Personvern from './pages/Personvern'
import BorettslagPage from './pages/BorettslagPage'

function HomePage() {
  return (
    <QuoteModalProvider>
      <Navbar />
      <main className="pb-16 lg:pb-0">
        <Hero />
        <ClientLogos />
        <Services />
        <WhyUs />
        <Team />
        <Process />
        <Gallery />
        <Reviews />
        <FAQ />
        <CTASection />
      </main>
      <Footer />
      <StickyCTA />
      <ScrollOfferPopup />
      <QuoteModal />
    </QuoteModalProvider>
  )
}

export default function App() {
  return (
    <Routes>
      <Route path="/" element={<HomePage />} />
      <Route path="/borettslag-og-sameie" element={<BorettslagPage />} />
      <Route path="/personvern" element={<Personvern />} />
    </Routes>
  )
}
