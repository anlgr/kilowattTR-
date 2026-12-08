import type { Metadata } from 'next';
import PortalApp from '../components/PortalApp';

export const metadata: Metadata = {
  title: 'Kilowatt Günlüğü | Türkiye Elektrikli Araç & Şarj Portalı',
  description:
    'Türkiye elektrikli araç rehberi: EV gündem haberleri, şarj maliyeti hesaplayıcı, 81 il otoyol rota planlayıcı, EV seçim sihirbazı, gerçek menzil rehberi ve 2026 güncel şarj tarifeleri.',
  alternates: {
    canonical: 'https://www.kilowattgunlugu.com.tr/',
  },
};

export default function HomePage() {
  return <PortalApp initialTab="tum" />;
}
