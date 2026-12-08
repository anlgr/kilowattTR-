import type { Metadata } from 'next';
import PortalApp from '../../components/PortalApp';

export const metadata: Metadata = {
  title: 'EV Seçim Sihirbazı: Hangi Elektrikli Aracı Almalıyım? | Kilowatt Günlüğü',
  description:
    'Bütçenize, otoyol menzil ihtiyacınıza ve kullanım önceliğinize göre Türkiye pazarındaki en uygun elektrikli otomobili akıllı puanlama ile keşfedin.',
  alternates: {
    canonical: 'https://www.kilowattgunlugu.com.tr/ev-sihirbazi',
  },
};

export default function EvSihirbaziPage() {
  return <PortalApp initialTab="sihirbaz" />;
}
