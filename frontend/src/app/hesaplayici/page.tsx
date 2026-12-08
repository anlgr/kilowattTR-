import type { Metadata } from 'next';
import PortalApp from '../../components/PortalApp';

export const metadata: Metadata = {
  title: 'Elektrikli Araç Şarj Maliyeti Hesaplayıcı (2026) | Kilowatt Günlüğü',
  description:
    'Togg T10X, T10F, Tesla Model Y, BYD ve tüm EV modelleri için ZES, Trugo, Eşarj, Astor ve Evde Şarj maliyetini benzinli araçla karşılaştırarak hesaplayın.',
  alternates: {
    canonical: 'https://www.kilowattgunlugu.com.tr/hesaplayici',
  },
};

export default function HesaplayiciPage() {
  return <PortalApp initialTab="hesaplayici" />;
}
