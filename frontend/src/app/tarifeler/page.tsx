import type { Metadata } from 'next';
import PortalApp from '../../components/PortalApp';

export const metadata: Metadata = {
  title: '2026 Güncel Elektrikli Araç Şarj Tarifeleri (ZES, Trugo, Eşarj, Astor) | Kilowatt Günlüğü',
  description:
    'ZES, Trugo, Eşarj, Astor Şarj ve EPDK evde şarj 2026 güncel AC, DC ve Ultra HPC kWh birim fiyatları, üye indirimleri ve istasyon sayıları.',
  alternates: {
    canonical: 'https://www.kilowattgunlugu.com.tr/tarifeler',
  },
};

export default function TarifelerPage() {
  return <PortalApp initialTab="tarifeler" />;
}
