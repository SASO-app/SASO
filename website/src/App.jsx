import { Routes, Route } from 'react-router-dom'
import { QuoteModalProvider } from './context/QuoteModalContext'
import { CampaignModalProvider } from './context/CampaignModalContext'
import CampaignModal from './components/CampaignModal'
import Navbar from './components/Navbar'
import Hero from './components/Hero'
import ClientLogos from './components/ClientLogos'
import Services from './components/Services'
import WhyUs from './components/WhyUs'
import Team from './components/Team'
import Process from './components/Process'
import Gallery from './components/Gallery'
import Testimonials from './components/Testimonials'
import CTASection from './components/CTASection'
import SeasonalCampaign from './components/SeasonalCampaign'
import Footer from './components/Footer'
import StickyCTA from './components/StickyCTA'
import QuoteModal from './components/QuoteModal'
import ScrollOfferPopup from './components/ScrollOfferPopup'
import Personvern from './pages/Personvern'

function HomePage() {
  return (
    <CampaignModalProvider>
    <QuoteModalProvider>
      <Navbar />
      <main className="pb-16 lg:pb-0">
        <Hero />
        <SeasonalCampaign />
        <ClientLogos />
        <Services />
        <WhyUs />
        <Team />
        <Process />
        <Gallery />
        <Testimonials />
        <CTASection />
      </main>
      <Footer />
      <StickyCTA />
      <ScrollOfferPopup />
      <QuoteModal />
      <CampaignModal />
    </QuoteModalProvider>
    </CampaignModalProvider>
  )
}

export default function App() {
  return (
    <Routes>
      <Route path="/" element={<HomePage />} />
      <Route path="/personvern" element={<Personvern />} />
    </Routes>
  )
}
