import type { Metadata } from 'next';
import PortalApp from '../../components/PortalApp';

export const metadata: Metadata = {
  title: 'Uzun Yol Elektrikli Araç Rota Planlayıcı (81 İl) | Kilowatt Günlüğü',
  description:
    'Türkiye 81 il ve tatil beldeleri arası elektrikli araç uzun yol rota planlayıcı. Otoyol HPC şarj durakları, şarj süresi, toplam maliyet ve benzin tasarrufu simülatörü.',
  alternates: {
    canonical: 'https://www.kilowattgunlugu.com.tr/rota-planlayici',
  },
};

export default function RotaPlanlayiciPage() {
  return <PortalApp initialTab="rota" />;
}
