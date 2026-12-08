import base64
import io
import os
import textwrap
import urllib.request
import streamlit as st
from PIL import Image, ImageDraw, ImageFont, ImageOps

st.set_page_config(
    page_title="Morning Light Postcards",
    page_icon="☀️",
    layout="centered",
)

CARDS = {
    "First Dawn": {
        "subtitle": "Awal Baru & Ruang Tenang",
        "message": (
            "Ngga semua awal baru harus dimulai dengan langkah besar yang terburu-buru. "
            "Kalo tahun ini terasa berat dan banyak hal yang menguras energi, semoga di "
            "halaman berikutnya kamu dikasih ruang yang lebih tenang buat bernapas. "
            "Pelan-pelan aja, kamu ngga tertinggal dari apa pun dan siapa pun, "
            "kamu cuma sedang beristirahat sebelum melangkah lagi."
        ),
        "soundtrack": "A Walk — Tycho",
        "image": "images/first_dawn.jpg",
        "audio": "audio/first_dawn.mp3",
        "crop_focus": (0.5, 0.85),
    },
    "Morning Sun": {
        "subtitle": "Kehangatan & Rasa Cukup",
        "message": (
            "Semoga di hari-hari ke depan, kamu lebih sering bertemu dengan hal-hal kecil "
            "yang bikin hati hangat tanpa alasan rumit. Kamu sudah bertahan dan melewati "
            "banyak hal sejauh ini dengan caramu sendiri, dan itu sudah lebih dari cukup. "
            "Semoga langkahmu di tahun depan terasa lebih ringan, penuh tawa yang tulus, "
            "dan dikelilingi orang-orang yang bikin kamu merasa pulang."
        ),
        "soundtrack": "Here Comes the Sun — The Beatles",
        "image": "images/morning_sun.jpg",
        "audio": "audio/morning_sun.mp3",
        "crop_focus": (0.5, 0.5),
    },
    "Noon Light": {
        "subtitle": "Keberanian & Arah Jelas",
        "message": (
            "Kalau ada rencana, mimpi, atau langkah berani yang selama ini masih kamu "
            "simpan di kepala, semoga tahun depan jadi waktu di mana semuanya menemukan "
            "jalannya. Kamu punya kapasitas lebih besar dari yang sering kamu ragukan "
            "sendiri. Jangan takut ambil ruang dan melangkah penuh, cahayamu ngga perlu "
            "dikecilkan demi siapa pun."
        ),
        "soundtrack": "Thunder — Imaginee Dragons",
        "image": "images/noon_light.jpg",
        "audio": "audio/noon_light.mp3",
        "crop_focus": (0.5, 0.5),
    },
    "Golden Hour": {
        "subtitle": "Apresiasi & Rasa Syukur",
        "message": (
            "Terima kasih sudah menjadi bagian dari cerita di tahun ini, entah lewat "
            "obrolan panjang maupun sapaan singkat di sela kesibukan. Sebelum semuanya "
            "berganti baru, semoga kamu sempat berhenti sebentar buat mengapresiasi dirimu "
            "sendiri atas semua hal yang berhasil kamu lewati. Apa pun bentuk perjalanannya, "
            "semoga kamu selalu merasa cukup dan dicintai."
        ),
        "soundtrack": "Wish You Were Here — Pink Floyd",
        "image": "images/golden_hour.jpg",
        "audio": "audio/golden_hour.mp3",
        "crop_focus": (0.5, 0.5),
    },
}

PHASE_ORDER = ["First Dawn", "Morning Sun", "Noon Light", "Golden Hour"]

st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Lora:ital,wght@0,500;0,600;0,700;1,500&family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap');

    .stApp {
        background: radial-gradient(circle at top, #FFFDF5 0%, #FEF3C7 52%, #FDE68A 100%);
        color: #3B2313;
        font-family: 'Plus Jakarta Sans', sans-serif;
    }
    .hero-card {
        background: rgba(255, 253, 247, 0.82);
        border: 1.5px solid #F59E0B;
        border-radius: 24px;
        padding: 1.6rem 1.4rem 1.4rem 1.4rem;
        margin: 0.4rem auto 1.3rem auto;
        text-align: center;
        box-shadow: 0 14px 32px rgba(146, 64, 14, 0.10);
    }
    .hero-badge {
        display: inline-block;
        padding: 0.26rem 0.85rem;
        border-radius: 999px;
        border: 1px solid #D97706;
        color: #92400E;
        font-size: 0.75rem;
        font-weight: 700;
        letter-spacing: 0.08em;
        margin-bottom: 0.65rem;
        background: #FEF3C7;
    }
    .hero-title {
        font-family: 'Lora', serif;
        color: #78350F;
        font-size: 2rem;
        font-weight: 700;
        margin-bottom: 0.45rem;
        line-height: 1.25;
    }
    .hero-sub {
        color: #5C3A21;
        font-size: 0.96rem;
        max-width: 520px;
        margin: 0 auto 0.8rem auto;
        line-height: 1.65;
    }
    .hero-rule {
        width: 72px;
        height: 2px;
        background: linear-gradient(90deg, transparent, #D97706, transparent);
        margin: 0.3rem auto 0 auto;
    }
    .postcard-wrap {
        background: #FFFDF8;
        border: 1.5px solid #F59E0B;
        border-radius: 22px;
        overflow: hidden;
        box-shadow: 0 18px 40px rgba(146, 64, 14, 0.14);
        margin-top: 0.5rem;
        margin-bottom: 1.2rem;
    }
    .postcard-inner-frame {
        margin: 0.7rem;
        border: 1px solid #FCD34D;
        border-radius: 16px;
        overflow: hidden;
        background: #FFFDFB;
    }
    .postcard-img {
        width: 100%;
        height: 265px;
        object-fit: cover;
        display: block;
        border-bottom: 1px solid #FDE68A;
    }
    .postcard-body {
        padding: 1.5rem 1.4rem 1.4rem 1.4rem;
        text-align: center;
    }
    .postcard-stamp {
        display: inline-block;
        font-size: 0.72rem;
        font-weight: 700;
        letter-spacing: 0.1em;
        color: #B45309;
        background: #FEF3C7;
        border: 1px dashed #F59E0B;
        padding: 0.22rem 0.7rem;
        border-radius: 6px;
        margin-bottom: 0.65rem;
    }
    .card-phase {
        font-family: 'Lora', serif;
        color: #78350F;
        font-size: 1.65rem;
        font-weight: 700;
        margin-bottom: 0.2rem;
    }
    .card-subtitle {
        color: #B45309;
        font-size: 0.92rem;
        font-weight: 600;
        margin-bottom: 1.15rem;
    }
    .card-message {
        font-family: 'Lora', serif;
        color: #3B2313;
        font-size: 1rem;
        line-height: 1.85;
        text-align: center;
        margin: 0 auto 1.35rem auto;
        max-width: 540px;
    }
    .card-track {
        border-top: 1px dashed #F59E0B;
        padding-top: 0.85rem;
        color: #92400E;
        font-size: 0.88rem;
        text-align: center;
    }
    div.stButton > button {
        width: 100%;
        min-height: 52px;
        border-radius: 14px;
        border: 1.5px solid #F59E0B;
        background-color: #FFFDF8;
        color: #78350F;
        padding: 0.8rem 0.75rem;
        font-family: 'Plus Jakarta Sans', sans-serif;
        font-weight: 700;
        font-size: 0.96rem;
        box-shadow: 0 5px 14px rgba(180, 83, 9, 0.08);
        transition: all 0.2s ease;
        margin-bottom: 0.35rem;
    }
    div.stButton > button:hover {
        border-color: #B45309;
        background-color: #FDE68A;
        color: #451A03;
        transform: translateY(-1px);
    }
    @media (max-width: 600px) {
        .hero-card {
            padding: 1.25rem 1rem;
            border-radius: 18px;
        }
        .hero-title {
            font-size: 1.65rem;
        }
        .postcard-img {
            height: 215px;
        }
        .postcard-body {
            padding: 1.2rem 1rem;
        }
        .card-phase {
            font-size: 1.4rem;
        }
        .card-message {
            font-size: 0.95rem;
            line-height: 1.78;
        }
    }
    </style>
    """,
    unsafe_allow_html=True,
)


@st.cache_resource
def get_fonts():
    """Mengambil font dengan cache lokal dan fallback aman ke DejaVu."""
    cache_dir = "/tmp/postcard_fonts"
    os.makedirs(cache_dir, exist_ok=True)

    font_urls = {
        "lora_bold.ttf": "https://github.com/google/fonts/raw/main/ofl/lora/Lora%5Bwght%5D.ttf",
        "sans_bold.ttf": "https://github.com/google/fonts/raw/main/ofl/plusjakartasans/PlusJakartaSans%5Bwght%5D.ttf",
    }

    local_paths = {}
    for fname, url in font_urls.items():
        fpath = os.path.join(cache_dir, fname)
        if not os.path.exists(fpath):
            try:
                urllib.request.urlretrieve(url, fpath)
            except Exception:
                pass
        if os.path.exists(fpath) and os.path.getsize(fpath) > 5000:
            local_paths[fname] = fpath

    dejavu_bold = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
    dejavu_reg = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"

    def load(size, prefer_serif=False, bold=False):
        candidates = []
        if prefer_serif and "lora_bold.ttf" in local_paths:
            candidates.append(local_paths["lora_bold.ttf"])
        if "sans_bold.ttf" in local_paths:
            candidates.append(local_paths["sans_bold.ttf"])
        candidates.append(dejavu_bold if bold else dejavu_reg)

        for path in candidates:
            if os.path.exists(path):
                try:
                    return ImageFont.truetype(path, size=size)
                except Exception:
                    continue
        return ImageFont.load_default()

    return {
        "stamp": load(22, prefer_serif=False, bold=True),
        "title": load(58, prefer_serif=True, bold=True),
        "subtitle": load(28, prefer_serif=False, bold=True),
        "body": load(31, prefer_serif=True, bold=False),
        "track": load(25, prefer_serif=False, bold=True),
    }


def image_to_base64(path: str) -> str:
    if not os.path.exists(path):
        return ""
    with open(path, "rb") as f:
        return base64.b64encode(f.read()).decode("utf-8")


def draw_centered_text(draw, text: str, center_x: int, y: int, font, fill):
    bbox = draw.textbbox((0, 0), text, font=font)
    w = bbox[2] - bbox[0]
    draw.text((center_x - w // 2, y), text, font=font, fill=fill)
    return bbox[3] - bbox[1]


def render_postcard_png(phase_name: str, data: dict) -> bytes:
    """Membuat file PNG postcard estetik bernuansa kuning hangat + foto + rata tengah."""
    width, height = 960, 1340
    bg_cream = (255, 253, 247)
    warm_panel = (255, 254, 251)
    border_amber = (245, 158, 11)
    inner_gold = (252, 211, 77)
    soft_amber = (253, 230, 138)
    title_brown = (120, 53, 15)
    sub_amber = (180, 83, 9)
    body_brown = (59, 35, 19)

    canvas = Image.new("RGB", (width, height), bg_cream)
    draw = ImageDraw.Draw(canvas)

    # Bingkai luar & dalam ala postcard
    draw.rounded_rectangle([32, 32, width - 32, height - 32], radius=34, outline=border_amber, width=4)
    draw.rounded_rectangle([50, 50, width - 50, height - 50], radius=24, fill=warm_panel, outline=inner_gold, width=2)

    # Area foto di bagian atas
    photo_box = (74, 74, width - 74, 474)
    photo_w = photo_box[2] - photo_box[0]
    photo_h = photo_box[3] - photo_box[1]

    if os.path.exists(data["image"]):
        photo = Image.open(data["image"]).convert("RGB")
        focus = data.get("crop_focus", (0.5, 0.5))
        photo = ImageOps.fit(photo, (photo_w, photo_h), centering=focus)
        canvas.paste(photo, (photo_box[0], photo_box[1]))
    else:
        draw.rectangle(photo_box, fill=soft_amber)

    draw.rectangle(photo_box, outline=inner_gold, width=2)

    fonts = get_fonts()
    cx = width // 2

    y = 508
    draw_centered_text(draw, "YEAR-END POSTCARD", cx, y, fonts["stamp"], sub_amber)

    y += 42
    draw_centered_text(draw, phase_name, cx, y, fonts["title"], title_brown)

    y += 74
    draw_centered_text(draw, data["subtitle"], cx, y, fonts["subtitle"], sub_amber)

    y += 56
    draw.line([(cx - 110, y), (cx + 110, y)], fill=border_amber, width=3)

    y += 34
    wrapped = textwrap.wrap(data["message"], width=46)
    for line in wrapped:
        draw_centered_text(draw, line, cx, y, fonts["body"], body_brown)
        y += 47

    # Footer soundtrack
    y = height - 122
    draw.line([(90, y - 24), (width - 90, y - 24)], fill=soft_amber, width=2)
    draw_centered_text(draw, f"Soundtrack: {data['soundtrack']}", cx, y, fonts["track"], sub_amber)

    buf = io.BytesIO()
    canvas.save(buf, format="PNG")
    return buf.getvalue()


if "locked_phase" not in st.session_state:
    st.session_state.locked_phase = None

# Halaman awal: pilih satu fase cahaya
if st.session_state.locked_phase is None:
    st.markdown(
        """
        <div class="hero-card">
            <div class="hero-badge">YEAR-END POSTCARD COLLECTION</div>
            <div class="hero-title">Pilih Satu Fase Cahayamu</div>
            <div class="hero-sub">
                Terima kasih sudah meluangkan waktu buat mengisi form tadi.
                Pilih <strong>satu</strong> fase cahaya yang paling pas buat nemenin kamu ke depan.
            </div>
            <div class="hero-rule"></div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    # Baris 1: First Dawn & Morning Sun (urutan terjaga di semua ukuran layar)
    r1_col1, r1_col2 = st.columns(2)
    with r1_col1:
        if st.button("First Dawn", key="pick_First Dawn"):
            st.session_state.locked_phase = "First Dawn"
            st.rerun()
    with r1_col2:
        if st.button("Morning Sun", key="pick_Morning Sun"):
            st.session_state.locked_phase = "Morning Sun"
            st.rerun()

    # Baris 2: Noon Light & Golden Hour
    r2_col1, r2_col2 = st.columns(2)
    with r2_col1:
        if st.button("Noon Light", key="pick_Noon Light"):
            st.session_state.locked_phase = "Noon Light"
            st.rerun()
    with r2_col2:
        if st.button("Golden Hour", key="pick_Golden Hour"):
            st.session_state.locked_phase = "Golden Hour"
            st.rerun()

# Halaman postcard setelah satu fase dipilih
else:
    active_phase = st.session_state.locked_phase
    active_data = CARDS[active_phase]
    img_b64 = image_to_base64(active_data["image"])

    img_html = (
        f'<img src="data:image/jpeg;base64,{img_b64}" class="postcard-img" alt="{active_phase}">'
        if img_b64
        else ""
    )

    st.markdown(
        f"""
        <div class="postcard-wrap">
            <div class="postcard-inner-frame">
                {img_html}
                <div class="postcard-body">
                    <div class="postcard-stamp">YEAR-END POSTCARD</div>
                    <div class="card-phase">{active_phase}</div>
                    <div class="card-subtitle">{active_data['subtitle']}</div>
                    <div class="card-message">{active_data['message']}</div>
                    <div class="card-track"><strong>Soundtrack:</strong> {active_data['soundtrack']}</div>
                </div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    if os.path.exists(active_data["audio"]):
        st.audio(active_data["audio"], format="audio/mp3", autoplay=True)

    png_bytes = render_postcard_png(active_phase, active_data)
    file_slug = active_phase.lower().replace(" ", "_")

    st.download_button(
        label=f"Simpan Postcard {active_phase} (PNG)",
        data=png_bytes,
        file_name=f"{file_slug}_postcard.png",
        mime="image/png",
        use_container_width=True,
    )

    st.write("")
    if st.button("Pilih ulang fase cahaya", key="reset_choice"):
        st.session_state.locked_phase = None
        st.rerun()
