import type { Metadata } from 'next';
import PortalApp from '../../components/PortalApp';

export const metadata: Metadata = {
  title: 'EV Gündem & Son Elektrikli Araç Haberleri | Kilowatt Günlüğü',
  description:
    'Türkiye ve dünyadan en güncel elektrikli otomobil haberleri, Togg, Tesla, BYD gelişmeleri, batarya teknolojileri ve şarj ağı duyuruları.',
  alternates: {
    canonical: 'https://www.kilowattgunlugu.com.tr/gundem',
  },
};

export default function GundemPage() {
  return <PortalApp initialTab="gundem" />;
}
