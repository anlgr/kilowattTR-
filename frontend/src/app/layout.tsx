import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  metadataBase: new URL("https://www.kilowattgunlugu.com.tr"),
  alternates: {
    canonical: "/",
  },
  title: "Kilowatt Günlüğü | Türkiye Elektrikli Araç, Şarj Maliyeti & Menzil Rehberi",
  description:
    "Kilowatt Günlüğü (kilowattgunlugu.com.tr): Türkiye'deki elektrikli araçların (Togg T10X, Togg T10F, Tesla Model Y, BYD) gerçek menzil verileri, ZES, Trugo, Eşarj ve Astor güncel kWh şarj tarifeleri, 81 il uzun yol rota planlayıcısı ve maliyet hesaplayıcısı.",
  keywords: [
    "Kilowatt Günlüğü",
    "KilowattGünlüğü",
    "kilowatt gunlugu",
    "kilowattgunlugu",
    "kilowattgunlugu.com.tr",
    "elektrikli araç şarj maliyeti hesaplama",
    "Togg T10X menzil",
    "Togg T10F menzil",
    "Trugo şarj fiyatları 2026",
    "ZES şarj fiyatları 2026",
    "Astor Şarj fiyatları",
    "Eşarj tarifeleri",
    "elektrikli araç uzun yol rota planlayıcı",
    "elektrikli otomobil haberleri",
  ],
  verification: {
    google: "TQJGQ5KBybmhcPRXk3LHbNgLEy4zuAJhxuQnZe_Jqaw",
  },
  openGraph: {
    title: "Kilowatt Günlüğü | Sürücünün Elektrikli Araç & Şarj Rehberi",
    description:
      "Kilowatt Günlüğü ile Togg T10F, T10X, Tesla ve BYD gerçek otoyol/kış menzilleri, güncel ZES-Trugo-Eşarj-Astor kWh tarifeleri ve 81 il şarj rota planlayıcısı.",
    type: "website",
    locale: "tr_TR",
    url: "https://www.kilowattgunlugu.com.tr",
    siteName: "Kilowatt Günlüğü",
  },
  robots: {
    index: true,
    follow: true,
    googleBot: {
      index: true,
      follow: true,
      "max-snippet": -1,
      "max-image-preview": "large",
    },
  },
  icons: {
    icon: "/favicon.ico",
  },
};

export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  const jsonLd = [
    {
      "@context": "https://schema.org",
      "@type": "WebSite",
      name: "Kilowatt Günlüğü",
      alternateName: ["KilowattGünlüğü", "kilowattgunlugu", "kilowattgunlugu.com.tr"],
      url: "https://www.kilowattgunlugu.com.tr",
      sameAs: [
        "https://www.instagram.com/kilowatt_gunlugu/",
        "https://www.tiktok.com/@kilowattgunlugu",
      ],
      description:
        "Kilowatt Günlüğü: Türkiye'deki elektrikli araçların gerçek menzil verileri, ZES, Trugo, Eşarj, Astor güncel kWh tarifeleri ve 81 il uzun yol şarj rota planlayıcısı.",
      inLanguage: "tr-TR",
    },
    {
      "@context": "https://schema.org",
      "@type": "FAQPage",
      mainEntity: [
        {
          "@type": "Question",
          name: "Kilowatt Günlüğü nedir?",
          acceptedAnswer: {
            "@type": "Answer",
            text: "Kilowatt Günlüğü (kilowattgunlugu.com.tr), Türkiye'deki elektrikli otomobil sürücüleri için güncel ZES, Trugo, Eşarj ve Astor kWh şarj tarifelerini, Togg T10F, Togg T10X, Tesla Model Y ve BYD gerçek menzil verilerini, şarj maliyeti hesaplayıcısını ve 81 il uzun yol şarj rota planlayıcısını tek adreste sunan ücretsiz EV veri portalıdır.",
          },
        },
        {
          "@type": "Question",
          name: "2026 güncel elektrikli araç şarj fiyatları (ZES, Trugo, Eşarj, Astor) ne kadar?",
          acceptedAnswer: {
            "@type": "Answer",
            text: "2026 güncel tarifelerine göre AC şarj ortalama 9.89–9.99 TL/kWh, DC hızlı şarj ise Astor Şarj'da 13.99 TL/kWh, Eşarj'da 13.50–14.90 TL/kWh, Trugo'da 12.99–14.98 TL/kWh ve ZES'te 12.99–16.49 TL/kWh seviyesindedir. Evde gece tarifesi vergiler dahil yaklaşık 3.26 TL/kWh'dir.",
          },
        },
      ],
    },
  ];

  return (
    <html lang="tr" className="scroll-smooth">
      <head>
        <script
          type="application/ld+json"
          dangerouslySetInnerHTML={{ __html: JSON.stringify(jsonLd) }}
        />
      </head>
      <body className="min-h-screen bg-[#e6f4fc] text-slate-900 antialiased selection:bg-[#0284c7] selection:text-white">
        {children}
      </body>
    </html>
  );
}
