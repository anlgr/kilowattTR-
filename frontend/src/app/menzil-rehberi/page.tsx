import type { Metadata } from 'next';
import PortalApp from '../../components/PortalApp';

export const metadata: Metadata = {
  title: 'Elektrikli Araç Menzil Rehberi & Gerçek Tüketim | Kilowatt Günlüğü',
  description:
    'Türkiye’de satılan elektrikli araçların otoyol (120 km/s), kış (-5°C), şehir içi ve WLTP gerçek menzil verilerini filtreleyin ve yan yana kıyaslayın.',
  alternates: {
    canonical: 'https://www.kilowattgunlugu.com.tr/menzil-rehberi',
  },
};

export default function MenzilRehberiPage() {
  return <PortalApp initialTab="menzil" />;
}
