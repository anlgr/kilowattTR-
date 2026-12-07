"""
KilowattTR - Otomatik 9:16 Dikey Short / Reels / TikTok Video Üreticisi
=======================================================================
Özellikler:
- Sitenizdeki canlı sarj_tarifeleri.json ve ev_haberleri.json verilerini okur.
- Ücretsiz Microsoft Neural Türkçe yapay zeka sesi (edge-tts) ile seslendirir.
- 1080x1920 (9:16 dikey) profesyonel KilowattTR tasarım kartları ve altyazılar üretir.
- YouTube Shorts, Instagram Reels ve TikTok'a doğrudan yüklenmeye hazır MP4 + başlık/hashtag çıktısı verir.
"""

import asyncio
import io
import json
import os
import subprocess
import sys
import tempfile
import textwrap
from datetime import datetime
from pathlib import Path
from typing import List, Dict, Any

import edge_tts
import imageio_ffmpeg
import requests
from PIL import Image, ImageDraw, ImageFont, ImageOps

# Dizinler
SCRIPT_DIR = Path(__file__).resolve().parent
PROJECT_ROOT = SCRIPT_DIR.parent
DATA_DIR = PROJECT_ROOT / "frontend" / "public" / "data"
OUTPUT_DIR = SCRIPT_DIR / "ciktilar"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

WIDTH, HEIGHT = 1080, 1920
VOICE_MALE = "tr-TR-AhmetNeural"
VOICE_FEMALE = "tr-TR-EmelNeural"


def get_font(size: int, bold: bool = False) -> ImageFont.FreeTypeFont:
    """Windows sistem fontlarından Türkçe karakter destekli font yükler."""
    candidates = (
        [
            r"C:\Windows\Fonts\segoeuib.ttf",
            r"C:\Windows\Fonts\arialbd.ttf",
            r"C:\Windows\Fonts\calibrib.ttf",
        ]
        if bold
        else [
            r"C:\Windows\Fonts\segoeui.ttf",
            r"C:\Windows\Fonts\arial.ttf",
            r"C:\Windows\Fonts\calibri.ttf",
        ]
    )
    for path in candidates:
        if os.path.exists(path):
            return ImageFont.truetype(path, size=size)
    return ImageFont.load_default()


def load_json_safe(filename: str) -> Dict[str, Any]:
    path = DATA_DIR / filename
    if path.exists():
        try:
            with open(path, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            pass
    return {}


def draw_vertical_gradient(img: Image.Image, top_rgb, bottom_rgb):
    """Şık dikey koyu arka plan degrade oluşturur."""
    draw = ImageDraw.Draw(img)
    for y in range(HEIGHT):
        ratio = y / HEIGHT
        r = int(top_rgb[0] * (1 - ratio) + bottom_rgb[0] * ratio)
        g = int(top_rgb[1] * (1 - ratio) + bottom_rgb[1] * ratio)
        b = int(top_rgb[2] * (1 - ratio) + bottom_rgb[2] * ratio)
        draw.line([(0, y), (WIDTH, y)], fill=(r, g, b))


def draw_centered_wrapped_text(
    draw: ImageDraw.ImageDraw,
    text: str,
    y_start: int,
    font: ImageFont.FreeTypeFont,
    fill,
    max_chars: int = 24,
    line_spacing: int = 16,
) -> int:
    lines = textwrap.wrap(text, width=max_chars)
    y = y_start
    for line in lines:
        bbox = draw.textbbox((0, 0), line, font=font)
        tw = bbox[2] - bbox[0]
        th = bbox[3] - bbox[1]
        draw.text(((WIDTH - tw) // 2, y), line, font=font, fill=fill)
        y += th + line_spacing
    return y


def render_slide_image(slide: Dict[str, Any], slide_idx: int, total_slides: int, out_path: Path):
    """1080x1920 dikey KilowattTR Short slayt görseli oluşturur."""
    img = Image.new("RGB", (WIDTH, HEIGHT), (11, 17, 32))
    draw_vertical_gradient(img, (10, 18, 36), (17, 29, 52))
    draw = ImageDraw.Draw(img)

    # Üst ilerleme çubuğu (Instagram Reels / Stories tarzı)
    bar_margin = 54
    gap = 14
    bar_w = (WIDTH - 2 * bar_margin - (total_slides - 1) * gap) // total_slides
    for i in range(total_slides):
        x0 = bar_margin + i * (bar_w + gap)
        color = (6, 182, 212) if i <= slide_idx else (51, 65, 85)
        draw.rounded_rectangle([x0, 68, x0 + bar_w, 80], radius=6, fill=color)

    # Üst Marka Başlığı (KILOWATTGÜNLÜĞÜ.COM.TR)
    brand_font = get_font(40, bold=True)
    sub_font = get_font(22, bold=True)
    draw.rounded_rectangle([260, 115, 820, 185], radius=22, fill=(15, 23, 42), outline=(6, 182, 212), width=2)
    b_text = "KILOWATTGÜNLÜĞÜ.COM.TR"
    bbox = draw.textbbox((0, 0), b_text, font=brand_font)
    draw.text(((WIDTH - (bbox[2] - bbox[0])) // 2, 124), b_text, font=brand_font, fill=(255, 255, 255))

    # Kategori Rozeti
    badge_text = slide.get("badge", "EV VERİ MERKEZİ").upper()
    badge_color = slide.get("accent", (6, 182, 212))
    badge_font = get_font(28, bold=True)
    bb = draw.textbbox((0, 0), badge_text, font=badge_font)
    bw = (bb[2] - bb[0]) + 64
    bx0 = (WIDTH - bw) // 2
    draw.rounded_rectangle([bx0, 255, bx0 + bw, 318], radius=30, fill=badge_color)
    draw.text((bx0 + 32, 267), badge_text, font=badge_font, fill=(255, 255, 255))

    # Ana Başlık
    title_font = get_font(68, bold=True)
    next_y = draw_centered_wrapped_text(
        draw, slide["title"], 370, title_font, fill=(255, 255, 255), max_chars=21, line_spacing=22
    )

    # Ana KPI / Veri Kartı
    card_top = max(620, next_y + 45)
    card_bottom = card_top + 540
    draw.rounded_rectangle(
        [68, card_top, WIDTH - 68, card_bottom],
        radius=38,
        fill=(18, 28, 49),
        outline=badge_color,
        width=4,
    )

    if slide.get("image_url"):
        photo_placed = False
        try:
            resp = requests.get(
                slide["image_url"],
                headers={"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"},
                timeout=8,
            )
            if resp.status_code == 200:
                photo = Image.open(io.BytesIO(resp.content)).convert("RGB")
                pw = (WIDTH - 68) - 68 - 16
                ph = 540 - 16
                fitted = ImageOps.fit(photo, (pw, ph), method=Image.Resampling.LANCZOS)
                mask = Image.new("L", (pw, ph), 0)
                mask_draw = ImageDraw.Draw(mask)
                mask_draw.rounded_rectangle([0, 0, pw, ph], radius=32, fill=255)
                img.paste(fitted, (76, card_top + 8), mask)
                photo_placed = True
        except Exception:
            photo_placed = False

        if not photo_placed and slide.get("kpi_value"):
            kpi_val_font = get_font(124, bold=True)
            draw_centered_wrapped_text(
                draw, slide["kpi_value"], card_top + 145, kpi_val_font, fill=badge_color, max_chars=14
            )
    elif slide.get("kpi_value"):
        kpi_label_font = get_font(34, bold=True)
        kpi_val_font = get_font(124, bold=True)
        kpi_sub_font = get_font(36, bold=False)

        draw_centered_wrapped_text(
            draw, slide.get("kpi_label", ""), card_top + 60, kpi_label_font, fill=(148, 163, 184), max_chars=30
        )
        draw_centered_wrapped_text(
            draw, slide["kpi_value"], card_top + 145, kpi_val_font, fill=badge_color, max_chars=14
        )
        if slide.get("kpi_sub"):
            draw_centered_wrapped_text(
                draw, slide["kpi_sub"], card_top + 345, kpi_sub_font, fill=(226, 232, 240), max_chars=30, line_spacing=14
            )
    elif slide.get("rows"):
        row_title_font = get_font(36, bold=True)
        row_val_font = get_font(44, bold=True)
        ry = card_top + 55
        for label, val, val_color in slide["rows"]:
            draw.rounded_rectangle([108, ry, WIDTH - 108, ry + 115], radius=22, fill=(15, 23, 42), outline=(51, 65, 85), width=2)
            draw.text((142, ry + 34), label, font=row_title_font, fill=(226, 232, 240))
            vb = draw.textbbox((0, 0), val, font=row_val_font)
            vw = vb[2] - vb[0]
            draw.text((WIDTH - 142 - vw, ry + 29), val, font=row_val_font, fill=val_color)
            ry += 142

    # Alt Altyazı Kutusu (Büyük ve Okunaklı Reels/Shorts Altyazısı)
    sub_box_top = card_bottom + 75
    draw.rounded_rectangle(
        [68, sub_box_top, WIDTH - 68, sub_box_top + 300],
        radius=30,
        fill=(15, 23, 42),
        outline=(51, 65, 85),
        width=2,
    )
    narration_font = get_font(40, bold=True)
    draw_centered_wrapped_text(
        draw,
        slide["subtitle"],
        sub_box_top + 48,
        narration_font,
        fill=(250, 204, 21),  # Parlak sarı Reels altyazı rengi
        max_chars=30,
        line_spacing=18,
    )

    # En Alt Çağrı Bandı (CTA)
    cta_font = get_font(28, bold=True)
    cta_text = "Detaylı hesaplayıcı ve canlı veriler için: kilowattgunlugu.com.tr"
    cb = draw.textbbox((0, 0), cta_text, font=cta_font)
    draw.text(((WIDTH - (cb[2] - cb[0])) // 2, HEIGHT - 125), cta_text, font=cta_font, fill=(148, 163, 184))

    img.save(out_path, "PNG")


def build_templates() -> Dict[str, Dict[str, Any]]:
    """Canlı JSON verilerinden 4 farklı Short video şablonu hazırlar."""
    tariffs = load_json_safe("sarj_tarifeleri.json")
    news = load_json_safe("ev_haberleri.json")

    ops = {op["id"]: op for op in tariffs.get("all_tariffs", [])}
    zes_hpc = ops.get("zes", {}).get("dc_180kw_plus_rate_tl", 16.49)
    zes_dc = ops.get("zes", {}).get("dc_60kw_rate_tl", 12.99)
    trugo_hpc = ops.get("trugo", {}).get("dc_180kw_plus_rate_tl", 14.98)
    esarj_hpc = ops.get("esarj", {}).get("dc_180kw_plus_rate_tl", 13.50)
    ev_gece = ops.get("home-night", {}).get("ac_rate_tl", 2.35)

    # 1. Şarj Tarifeleri Kıyaslaması
    t1_slides = [
        {
            "badge": "2026 GÜNCEL TARİFELER",
            "accent": (6, 182, 212),
            "title": "ZES mi, Trugo mu, Eşarj mı? Hangisi Daha Ucuz?",
            "kpi_label": "GÜNCEL DC HIZLI ŞARJ FİYATLARI",
            "kpi_value": f"{esarj_hpc:.2f} ₺",
            "kpi_sub": "Başlayan hızlı şarj tarifeleriyle 2026 güncel karşılaştırma!",
            "subtitle": "Elektrikli aracını dışarıda şarj ederken en uygun ağ hangisi? İşte 2026 güncel kWh fiyatları!",
            "voice": "Elektrikli aracını dışarıda şarj ederken en uygun ağ hangisi? İşte iki bin yirmi altı güncel kilovat saat fiyatları!",
        },
        {
            "badge": "HIZLI DC / HPC TARİFELERİ",
            "accent": (16, 185, 129),
            "title": "Türkiye'nin En Büyük 3 Şarj Ağı Karşılaştırması",
            "rows": [
                ("Eşarj (DC HPC)", f"{esarj_hpc:.2f} ₺/kWh", (249, 115, 22)),
                ("Trugo (180+ kW)", f"{trugo_hpc:.2f} ₺/kWh", (16, 185, 129)),
                ("ZES (DC / HPC)", f"{zes_dc:.2f} - {zes_hpc:.2f} ₺", (56, 189, 248)),
            ],
            "subtitle": f"Eşarj {esarj_hpc:.2f} lira, Trugo {trugo_hpc:.2f} lira, ZES ise {zes_dc:.2f} ile {zes_hpc:.2f} lira arasında değişiyor.",
            "voice": f"Eşarj on üç buçuk lira, Trugo on dört nokta doksan sekiz lira, Zes ise istasyon gücüne göre on iki doksan dokuz ile on altı kırk dokuz lira arasında değişiyor.",
        },
        {
            "badge": "EN BÜYÜK TASARRUF SIRRI",
            "accent": (245, 158, 11),
            "title": "Evde Gece Şarjı İle 6 Kat Daha Ucuz!",
            "kpi_label": "EPDK GECE TARİFESİ (22:00 - 06:00)",
            "kpi_value": f"{ev_gece:.2f} ₺",
            "kpi_sub": "100 km yol maliyeti sadece ~38 TL! Benzinlide ~326 TL.",
            "subtitle": f"Ama asıl fark evde şarjda! Gece tarifesiyle kilovat saati sadece {ev_gece:.2f} TL!",
            "voice": f"Ama asıl fark evde şarjda! Gece yirmi iki ile sabah altı arasında kilovat saati sadece iki lira otuz beş kuruş. Yani yüz kilometrede yaklaşık otuz sekiz lira!",
        },
        {
            "badge": "SENİN ARACIN KAÇ TL YAKAR?",
            "accent": (6, 182, 212),
            "title": "Kendi Aracınla Anında Hesapla!",
            "kpi_label": "ÜCRETSİZ ŞARJ & ROTA HESAPLAYICI",
            "kpi_value": "KILOWATT GÜNLÜĞÜ",
            "kpi_sub": "Togg T10F, T10X, Tesla Model Y ve BYD modelleri tek sitede!",
            "subtitle": "Kendi aracının maliyetini hesaplamak için profildeki kilowattgunlugu.com.tr linkine tıkla, takip etmeyi unutma!",
            "voice": "Kendi elektrikli aracının şarj maliyetini saniyeler içinde hesaplamak için profildeki Kilowatt Günlüğü linkine tıkla, yeni veriler için takip etmeyi unutma!",
        },
    ]

    # 2. Togg T10F İstanbul -> İzmir Maliyet Kıyaslaması
    t10f_ist_izm_cost = round(48 * trugo_hpc)  # ~1 durak 48 kWh HPC
    t2_slides = [
        {
            "badge": "UZUN YOL TESTİ",
            "accent": (6, 182, 212),
            "title": "Togg T10F ile İstanbul → İzmir Kaç TL Yakar?",
            "kpi_label": "O-5 OTOYOLU • 480 KM • 120 KM/S",
            "kpi_value": "1 DURAK",
            "kpi_sub": "600 km WLTP menzilli yerli fastback uzun yolda ne yakıyor?",
            "subtitle": "Togg T10F ile İstanbul'dan İzmir'e gitmek kaç dakika şarj ve kaç TL tutuyor? Hesapladık!",
            "voice": "Togg T on F ile İstanbul'dan İzmir'e gitmek kaç dakika şarj ve kaç lira tutuyor? Gerçek otoyol verileriyle hesapladık!",
        },
        {
            "badge": "OTOYOL ŞARJ PLANI",
            "accent": (16, 185, 129),
            "title": "Susurluk Oksijen Tesisi'nde Tek Mola Yeterli!",
            "rows": [
                ("Otoyol Menzili", "460 km (120 km/s)", (56, 189, 248)),
                ("Önerilen Mola", "Oksijen Susurluk", (250, 204, 21)),
                ("Şarj Süresi", "Sadece ~22 dk", (16, 185, 129)),
            ],
            "subtitle": "480 kilometrelik yolda Susurluk'ta vereceğiniz 22 dakikalık tek bir kahve molası İzmir'e ulaşmaya yetiyor!",
            "voice": "Dört yüz seksen kilometrelik otoyolda Susurluk tesisinde vereceğiniz yirmi iki dakikalık tek bir kahve molası İzmir'e rahatça ulaşmaya yetiyor!",
        },
        {
            "badge": "BENZİNLİ İLE FARK",
            "accent": (245, 158, 11),
            "title": "Yol Maliyeti Karşılaştırması",
            "rows": [
                ("Togg T10F (Yol Şarjı)", f"~{t10f_ist_izm_cost} ₺", (16, 185, 129)),
                ("Benzinli Sedan", "~1.545 ₺", (248, 113, 113)),
                ("Tek Yön Kazanç", f"+{1545 - t10f_ist_izm_cost} ₺", (250, 204, 21)),
            ],
            "subtitle": f"Benzinli bir araç 1.545 TL yakarken Togg T10F ile yolda sadece {t10f_ist_izm_cost} TL ödüyorsunuz!",
            "voice": f"Benzinli bir sedan bin beş yüz kırk beş lira yakarken, Togg T on F ile otoyol şarjında yaklaşık {t10f_ist_izm_cost} lira ödüyorsunuz!",
        },
        {
            "badge": "81 İL ROTA PLANLAYICI",
            "accent": (6, 182, 212),
            "title": "Kendi Rotanı Şimdi Planla!",
            "kpi_label": "TÜRKİYE'NİN 81 İLİ İÇİN ÜCRETSİZ",
            "kpi_value": "KILOWATT GÜNLÜĞÜ",
            "kpi_sub": "Hangi şehirde, hangi tesiste kaç dk şarj edeceğini anında gör!",
            "subtitle": "Kendi şehrinden gideceğin rotayı hesaplamak için bio'daki kilowattgunlugu.com.tr linkine tıkla!",
            "voice": "Kendi şehrinden gideceğin rotayı ve şarj duraklarını hesaplamak için profildeki Kilowatt Günlüğü linkine hemen tıkla!",
        },
    ]

    # 3. Kış & Otoyol Gerçek Menzil Karşılaştırması
    t3_slides = [
        {
            "badge": "GERÇEK MENZİL TESTİ",
            "accent": (59, 130, 246),
            "title": "Kışın -5°C'de Elektrikli Araçlar Kaç KM Gider?",
            "kpi_label": "FABRİKA WLTP DEĞİL, GERÇEK VERİ!",
            "kpi_value": "-5°C KIŞ",
            "kpi_sub": "Soğuk havada ısıtma açıkken gerçek menzil ne kadar düşüyor?",
            "subtitle": "Katalogda 500 kilometre yazan elektrikli araçlar kışın eksi beş derecede gerçekten kaç kilometre gidiyor?",
            "voice": "Katalogda beş yüz kilometre yazan elektrikli araçlar kışın eksi beş derecede gerçekten kaç kilometre gidiyor? Gelin bakalım!",
        },
        {
            "badge": "GERÇEK KIŞ MENZİLLERİ",
            "accent": (6, 182, 212),
            "title": "Popüler Modellerde Kış (-5°C) Performansı",
            "rows": [
                ("Togg T10F Uzun", "415 km (WLTP 600)", (56, 189, 248)),
                ("Togg T10X Uzun", "360 km (WLTP 523)", (16, 185, 129)),
                ("Tesla Model Y SR", "325 km (WLTP 466)", (250, 204, 21)),
            ],
            "subtitle": "Kışın soğuk hava ve kabin ısıtması nedeniyle menziller ortalama %20 ile %25 arasında düşer.",
            "voice": "Togg T on F uzun menzil dört yüz on beş, Togg T on X üç yüz altmış, Tesla Model Y arkadan itiş ise üç yüz yirmi beş kilometre gerçek kış menzili sunuyor.",
        },
        {
            "badge": "KIŞIN MENZİL KURTARMA TÜYOSU",
            "accent": (16, 185, 129),
            "title": "Yola Çıkmadan Kabini Fişteyken Isıtın!",
            "kpi_label": "BATARYA & KABİN ÖN ISITMA",
            "kpi_value": "+40 KM",
            "kpi_sub": "Aracı şarja takılıyken ısıtmak bataryadan harcamayı önler.",
            "subtitle": "Aracınızı şarja takılıyken uygulamadan ön ısıtma yaparsanız kışın 40 km'ye kadar ekstra menzil kazanırsınız!",
            "voice": "Aracınızı yola çıkmadan şarja takılıyken mobil uygulamadan ısıtırsanız, bataryadan enerji harcamadan kırk kilometreye kadar ekstra menzil kazanabilirsiniz!",
        },
        {
            "badge": "16 MODELİN GERÇEK MENZİLİ",
            "accent": (6, 182, 212),
            "title": "Tüm Modelleri Yan Yana Kıyasla!",
            "kpi_label": "MENZİL REHBERİ & KIYASLAMA",
            "kpi_value": "KILOWATT GÜNLÜĞÜ",
            "kpi_sub": "Otoyol, Kış ve Şehir İçi gerçek tüketim rehberi yayında!",
            "subtitle": "16 elektrikli aracın gerçek menzil kıyaslaması için profildeki kilowattgunlugu.com.tr linkine göz at!",
            "voice": "On altı popüler elektrikli aracın gerçek kış ve otoyol menzil kıyaslaması için profildeki Kilowatt Günlüğü linkine göz atmayı unutma!",
        },
    ]

    # 4. Canlı EV Gündemi (ev_haberleri.json'dan otomatik + orijinal haber görselleri!)
    articles = news.get("all_articles", [])[:3]
    t4_slides = [
        {
            "badge": "45 SANİYEDE EV GÜNDEMİ",
            "accent": (239, 68, 68),
            "title": "Türkiye ve Dünyadan Son Elektrikli Araç Haberleri!",
            "kpi_label": datetime.now().strftime("%d.%m.%Y • GÜNCEL BÜLTEN"),
            "kpi_value": "SON DAKİKA",
            "kpi_sub": "Günün en önemli 3 elektrikli otomobil gelişmesi!",
            "subtitle": "Elektrikli otomobil dünyasında öne çıkan en önemli 3 gelişmeyi 45 saniyede özetliyoruz!",
            "voice": "Elektrikli otomobil dünyasında öne çıkan en önemli üç gelişmeyi kırk beş saniyede özetliyoruz!",
        }
    ]
    news_caption_lines = []
    for idx, art in enumerate(articles, start=1):
        title_short = art.get("title", "Elektrikli Araç Gündemi")[:88]
        desc_short = art.get("description", "").strip()
        src = art.get("source", "EV Gündem")
        # İlk cümleyi al (kısa ve akıcı seslendirme için)
        first_sentence = desc_short.split(".")[0].strip() if desc_short else ""
        if len(first_sentence) > 135:
            first_sentence = first_sentence[:132].rsplit(" ", 1)[0] + "..."
        voice_text = f"Haber {idx}: {title_short}."
        if first_sentence and len(first_sentence) > 25:
            voice_text += f" {first_sentence}."

        subtitle_display = first_sentence if (first_sentence and len(first_sentence) > 25) else title_short
        if len(subtitle_display) > 115:
            subtitle_display = subtitle_display[:112].rsplit(" ", 1)[0] + "..."

        news_caption_lines.append(f"🔹 {idx}. {title_short} ({src})")

        t4_slides.append(
            {
                "badge": f"HABER #{idx} • {src}",
                "accent": (6, 182, 212) if idx % 2 == 1 else (16, 185, 129),
                "title": title_short,
                "image_url": art.get("imageUrl"),
                "kpi_label": art.get("tag", "EV GÜNDEM"),
                "kpi_value": f"#{idx}",
                "kpi_sub": desc_short[:115],
                "subtitle": subtitle_display,
                "voice": voice_text,
            }
        )
    t4_slides.append(
        {
            "badge": "CANLI EV HABER MERKEZİ",
            "accent": (6, 182, 212),
            "title": "Tüm Haberler ve Tarifeler Tek Adreste!",
            "kpi_label": "HER GÜN CANLI GÜNCELLENİR",
            "kpi_value": "KILOWATT GÜNLÜĞÜ",
            "kpi_sub": "Elektrikli araç dünyasından geri kalmamak için takip et!",
            "subtitle": "Haberlerin detayları ve şarj hesaplayıcı için profildeki kilowattgunlugu.com.tr linkine tıkla!",
            "voice": "Haberlerin tüm detayları ve güncel şarj hesaplayıcı için profildeki Kilowatt Günlüğü linkine tıkla, bizi takip etmeyi unutma!",
        }
    )
    news_caption_block = "\n".join(news_caption_lines)

    return {
        "1": {
            "slug": "sarj_tarifeleri_kiyaslama",
            "label": "ZES vs Trugo vs Eşarj 2026 Fiyat Karşılaştırması",
            "slides": t1_slides,
            "caption": (
                "⚡ ZES mi, Trugo mu, Eşarj mı? 2026 güncel elektrikli araç şarj fiyatları belli oldu!\n\n"
                f"🔹 Eşarj DC HPC: {esarj_hpc:.2f} ₺/kWh\n"
                f"🔹 Trugo 180+ kW: {trugo_hpc:.2f} ₺/kWh\n"
                f"🔹 ZES DC / HPC: {zes_dc:.2f} – {zes_hpc:.2f} ₺/kWh\n"
                f"🏠 Evde Gece Şarjı (22:00-06:00): {ev_gece:.2f} ₺/kWh\n\n"
                "👉 Kendi aracınızın maliyetini saniyeler içinde hesaplamak için profildeki kilowattgunlugu.com.tr linkine tıklayın!\n\n"
                "#elektrikliaraç #togg #t10x #t10f #teslamodely #trugo #zes #eşarj #kilowattgunlugu #otomobil"
            ),
        },
        "2": {
            "slug": "togg_t10f_istanbul_izmir",
            "label": "Togg T10F İstanbul → İzmir Uzun Yol Maliyeti",
            "slides": t2_slides,
            "caption": (
                "🚗 Togg T10F ile İstanbul'dan İzmir'e gitmek kaç TL yakar? Benzinliyle farkı hesapladık!\n\n"
                "📍 Rota: 480 km (O-5 Otoyolu • 120 km/s)\n"
                "⚡ Önerilen Mola: Oksijen Susurluk (~22 dk tek şarj)\n"
                f"💰 Togg T10F Yol Şarjı: ~{t10f_ist_izm_cost} ₺ | Benzinli: ~1.545 ₺\n\n"
                "👉 81 il arası kendi rotanızı planlamak için profildeki kilowattgunlugu.com.tr linkine tıklayın!\n\n"
                "#toggt10f #togg #elektrikliotomobil #istanbulizmir #uzunyol #trugo #kilowattgunlugu"
            ),
        },
        "3": {
            "slug": "kis_gercek_menzil_testi",
            "label": "Kışın -5°C'de Elektrikli Araçlar Kaç KM Gider?",
            "slides": t3_slides,
            "caption": (
                "❄️ Kışın -5°C'de elektrikli araçların gerçek menzili ne kadar düşüyor?\n\n"
                "🔹 Togg T10F Uzun Menzil: 415 km (WLTP 600 km)\n"
                "🔹 Togg T10X Uzun Menzil: 360 km (WLTP 523 km)\n"
                "🔹 Tesla Model Y SR: 325 km (WLTP 466 km)\n\n"
                "💡 İpucu: Yola çıkmadan aracı şarja takılıyken ön ısıtma yaparak +40 km'ye kadar menzil kazanabilirsiniz!\n\n"
                "#elektrikliaraç #kışmenzili #togg #tesla #byd #kilowattgunlugu #otomobilrehberi"
            ),
        },
        "4": {
            "slug": "gunun_ev_gundemi",
            "label": "45 Saniyede Günün Canlı EV Gündemi (Orijinal Görselli)",
            "slides": t4_slides,
            "caption": (
                f"🔥 45 saniyede günün en önemli elektrikli otomobil haberleri ({datetime.now().strftime('%d.%m.%Y')})!\n\n"
                f"{news_caption_block}\n\n"
                "👉 Canlı haberler, güncel şarj tarifeleri ve 81 il rota planlayıcı için profildeki kilowattgunlugu.com.tr linkine tıklayın!\n\n"
                "#evgündem #elektrikliaraç #otomobilhaberleri #togg #tesla #byd #kilowattgunlugu"
            ),
        },
    }


async def generate_voice_mp3(text: str, voice: str, out_mp3: Path):
    communicate = edge_tts.Communicate(text, voice=voice, rate="+6%")
    await communicate.save(str(out_mp3))


async def create_short_video(template_key: str, voice: str = VOICE_MALE) -> Path:
    templates = build_templates()
    tpl = templates[template_key]
    slides = tpl["slides"]
    ffmpeg_exe = imageio_ffmpeg.get_ffmpeg_exe()

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    final_mp4 = OUTPUT_DIR / f"kilowattgunlugu_{tpl['slug']}_{timestamp}.mp4"
    caption_txt = OUTPUT_DIR / f"kilowattgunlugu_{tpl['slug']}_{timestamp}_aciklama.txt"

    print(f"\n🎬 Video hazırlanıyor: {tpl['label']}")
    print(f"🎙️ Seslendirme: {voice} | Slayt sayısı: {len(slides)}")

    with tempfile.TemporaryDirectory() as tmpdir:
        tmp_path = Path(tmpdir)
        segment_files: List[Path] = []

        for idx, slide in enumerate(slides):
            img_path = tmp_path / f"slide_{idx}.png"
            mp3_path = tmp_path / f"voice_{idx}.mp3"
            seg_path = tmp_path / f"seg_{idx}.mp4"

            print(f"  [{idx + 1}/{len(slides)}] Slayt çiziliyor ve seslendiriliyor...")
            render_slide_image(slide, idx, len(slides), img_path)
            await generate_voice_mp3(slide["voice"], voice, mp3_path)

            # FFmpeg ile tek slayt + ses segmenti oluştur (1080x1920, H.264 + AAC)
            cmd = [
                ffmpeg_exe,
                "-y",
                "-loop", "1",
                "-i", str(img_path),
                "-i", str(mp3_path),
                "-c:v", "libx264",
                "-tune", "stillimage",
                "-r", "30",
                "-c:a", "aac",
                "-b:a", "192k",
                "-pix_fmt", "yuv420p",
                "-shortest",
                str(seg_path),
            ]
            subprocess.run(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=True)
            segment_files.append(seg_path)

        # Segmentleri tek MP4 olarak birleştir
        concat_list = tmp_path / "concat.txt"
        with open(concat_list, "w", encoding="utf-8") as f:
            for seg in segment_files:
                f.write(f"file '{seg.as_posix()}'\n")

        print("  [Birleştiriliyor] Final 9:16 Full HD MP4 dosyası yazılıyor...")
        concat_cmd = [
            ffmpeg_exe,
            "-y",
            "-f", "concat",
            "-safe", "0",
            "-i", str(concat_list),
            "-c", "copy",
            str(final_mp4),
        ]
        subprocess.run(concat_cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=True)

    # Hazır sosyal medya açıklamasını ve hashtag'leri kaydet
    with open(caption_txt, "w", encoding="utf-8") as f:
        f.write(tpl["caption"])

    print(f"\n✅ TAMAMLANDI! Video hazır: {final_mp4}")
    print(f"📝 Hazır Reels/Shorts açıklaması ve hashtag'ler: {caption_txt}")
    return final_mp4


def main():
    templates = build_templates()

    # Komut satırından direkt seçim: python short_uretici.py 1 [erkek|kadin]
    if len(sys.argv) >= 2 and sys.argv[1] in templates:
        choice = sys.argv[1]
        voice = VOICE_FEMALE if (len(sys.argv) >= 3 and sys.argv[2].lower() == "kadin") else VOICE_MALE
        asyncio.run(create_short_video(choice, voice))
        return

    print("\n" + "=" * 58)
    print("  KILOWATTTR - OTOMATİK 9:16 SHORT / REELS VİDEO ÜRETİCİ")
    print("=" * 58)
    for k, v in templates.items():
        print(f"  [{k}] {v['label']}")
    print("=" * 58)

    choice = input("\nÜretmek istediğiniz video numarasını seçin (1-4): ").strip()
    if choice not in templates:
        print("Geçersiz seçim, varsayılan olarak [1] seçildi.")
        choice = "1"

    v_choice = input("Seslendirme tercihi — [1] Erkek (Ahmet) / [2] Kadın (Emel): ").strip()
    voice = VOICE_FEMALE if v_choice == "2" else VOICE_MALE

    asyncio.run(create_short_video(choice, voice))


if __name__ == "__main__":
    main()
