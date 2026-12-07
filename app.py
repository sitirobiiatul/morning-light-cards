import base64
import io
import os
import textwrap
import streamlit as st
from PIL import Image, ImageDraw, ImageFont, ImageOps

st.set_page_config(
    page_title="Morning Light Postcards",
    page_icon="☀️",
    layout="centered",
)

CARDS = {
    "First Dawn": {
        "tag": "FIRST DAWN",
        "subtitle": "First Dawn — Ruang Tenang & Awal Baru",
        "message": (
            "Ngga semua awal baru harus dimulai dengan langkah besar yang terburu-buru. "
            "Kalo tahun ini terasa berat dan banyak hal yang menguras energi, semoga di "
            "halaman berikutnya kamu dikasih ruang yang lebih tenang buat bernapas. "
            "Pelan-pelan aja okeyy, kamu ngga tertinggal apa pun, kamu cuma lagi mengambil jeda "
            "sebelum cahaya pagi benar-benar terang."
        ),
        "soundtrack": "A Walk — Tycho",
        "image": "images/first_dawn.jpg",
        "audio": "audio/first_dawn.mp3",
    },
    "Morning Sun": {
        "tag": "MORNING SUN",
        "subtitle": "Morning Sun — Kehangatan & Rasa Cukup",
        "message": (
            "Semoga di hari-hari ke depan, kamu lebih sering ketemu sama hal-hal kecil "
            "yang bikin hati hangat tanpa alasan rumit. Kamu sudah bertahan dan melewati "
            "banyak hal sejauh ini dengan caramu sendiri. Dan itu sudah lebih dari cukup. "
            "Semoga langkahmu di tahun depan terasa lebih ringan, penuh tawa yang tulus, "
            "dan dikelilingi orang-orang yang bikin kamu merasa pulang."
        ),
        "soundtrack": "Here Comes the Sun — The Beatles",
        "image": "images/morning_sun.jpg",
        "audio": "audio/morning_sun.mp3",
    },
    "Noon Light": {
        "tag": "NOON LIGHT",
        "subtitle": "Noon Light — Keberanian & Arah Jelas",
        "message": (
            "Kalo ada rencana, mimpi, atau langkah berani yang selama ini masih kamu "
            "simpan di kepala, semoga tahun depan jadi waktu di mana semuanya menemukan "
            "jalannya. Kamu punya kapasitas lebih besar dari yang sering kamu ragukan "
            "sendiri. Jangan takut ambil ruang dan melangkah penuh. Cahayamu ngga perlu "
            "dikecilkan demi siapa pun."
        ),
        "soundtrack": "Thunder — Imagine Dragons",
        "image": "images/noon_light.jpg",
        "audio": "audio/noon_light.mp3",
    },
    "Golden Hour": {
        "tag": "GOLDEN HOUR",
        "subtitle": "Golden Hour — Apresiasi & Rasa Syukur",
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
    },
}

# Styling Warm Yellow & Golden Cream
st.markdown(
    """
    <style>
    .stApp {
        background: radial-gradient(circle at top, #FFFBEB 0%, #FEF3C7 55%, #FDE68A 100%);
        color: #3B2313;
    }
    .hero-box {
        text-align: center;
        padding: 1.2rem 1rem 0.8rem 1rem;
    }
    .hero-badge {
        display: inline-block;
        padding: 0.28rem 0.9rem;
        border-radius: 999px;
        border: 1px solid #D97706;
        color: #92400E;
        font-size: 0.8rem;
        font-weight: 600;
        letter-spacing: 0.05em;
        margin-bottom: 0.7rem;
        background: rgba(255, 255, 255, 0.7);
    }
    .hero-title {
        color: #78350F;
        font-size: 2.15rem;
        font-weight: 800;
        margin-bottom: 0.45rem;
    }
    .hero-sub {
        color: #5C3A21;
        font-size: 0.98rem;
        max-width: 540px;
        margin: 0 auto 1.2rem auto;
        line-height: 1.65;
    }
    .postcard-wrap {
        background: #FFFDF9;
        border: 1.5px solid #F59E0B;
        border-radius: 22px;
        overflow: hidden;
        box-shadow: 0 18px 40px rgba(146, 64, 14, 0.14);
        margin-top: 0.6rem;
        margin-bottom: 1.2rem;
    }
    .postcard-img {
        width: 100%;
        height: 280px;
        object-fit: cover;
        display: block;
        border-bottom: 1.5px solid #FDE68A;
    }
    .postcard-body {
        padding: 1.7rem 1.8rem 1.5rem 1.8rem;
    }
    .postcard-stamp {
        display: inline-block;
        font-size: 0.75rem;
        font-weight: 700;
        letter-spacing: 0.08em;
        color: #B45309;
        background: #FEF3C7;
        border: 1px dashed #F59E0B;
        padding: 0.22rem 0.65rem;
        border-radius: 6px;
        margin-bottom: 0.65rem;
    }
    .card-phase {
        color: #78350F;
        font-size: 1.55rem;
        font-weight: 800;
        margin-bottom: 0.15rem;
    }
    .card-subtitle {
        color: #B45309;
        font-size: 0.92rem;
        font-weight: 500;
        margin-bottom: 1.15rem;
    }
    .card-message {
        color: #3B2313;
        font-size: 1.02rem;
        line-height: 1.8;
        margin-bottom: 1.35rem;
    }
    .card-track {
        border-top: 1px dashed #F59E0B;
        padding-top: 0.85rem;
        color: #92400E;
        font-size: 0.9rem;
    }
    div.stButton > button {
        width: 100%;
        border-radius: 14px;
        border: 1.5px solid #F59E0B;
        background-color: #FFFBEB;
        color: #78350F;
        padding: 0.85rem 0.6rem;
        font-weight: 700;
        box-shadow: 0 4px 12px rgba(180, 83, 9, 0.08);
        transition: all 0.2s ease;
    }
    div.stButton > button:hover {
        border-color: #B45309;
        background-color: #FDE68A;
        color: #451A03;
        transform: translateY(-1px);
    }
    </style>
    """,
    unsafe_allow_html=True,
)


def image_to_base64(path: str) -> str:
    if not os.path.exists(path):
        return ""
    with open(path, "rb") as f:
        return base64.b64encode(f.read()).decode("utf-8")


def render_postcard_png(phase_name: str, data: dict) -> bytes:
    """Membuat file PNG postcard"""
    width, height = 900, 1260
    bg_cream = (255, 253, 247)
    border_amber = (245, 158, 11)
    soft_amber = (253, 230, 138)
    title_brown = (120, 53, 15)
    sub_amber = (180, 83, 9)
    body_brown = (59, 35, 19)

    canvas = Image.new("RGB", (width, height), bg_cream)
    draw = ImageDraw.Draw(canvas)

    # Bingkai postcard
    draw.rounded_rectangle([32, 32, width - 32, height - 32], radius=32, outline=border_amber, width=4)

    # Area foto di bagian atas postcard
    photo_box = (56, 56, width - 56, 496)
    photo_w = photo_box[2] - photo_box[0]
    photo_h = photo_box[3] - photo_box[1]

    if os.path.exists(data["image"]):
        photo = Image.open(data["image"]).convert("RGB")
        photo = ImageOps.fit(photo, (photo_w, photo_h), centering=(0.5, 0.5))
        canvas.paste(photo, (photo_box[0], photo_box[1]))
    else:
        draw.rectangle(photo_box, fill=soft_amber)

    draw.line([(56, 498), (width - 56, 498)], fill=border_amber, width=3)

    # Load font bawaan Linux/Windows dengan ukuran terbaca jelas
    font_candidates_bold = [
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
        "arialbd.ttf",
    ]
    font_candidates_reg = [
        "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        "arial.ttf",
    ]

    def load_font(candidates, size):
        for fp in candidates:
            if os.path.exists(fp):
                return ImageFont.truetype(fp, size)
        return ImageFont.load_default()

    font_tag = load_font(font_candidates_bold, 22)
    font_title = load_font(font_candidates_bold, 48)
    font_sub = load_font(font_candidates_reg, 26)
    font_body = load_font(font_candidates_reg, 29)
    font_track = load_font(font_candidates_bold, 24)

    y = 535
    draw.text((76, y), "YEAR-END POSTCARD  •  MORNING LIGHT", fill=sub_amber, font=font_tag)

    y += 46
    draw.text((76, y), phase_name, fill=title_brown, font=font_title)

    y += 66
    draw.text((76, y), data["subtitle"], fill=sub_amber, font=font_sub)

    y += 52
    draw.line([(76, y), (width - 76, y)], fill=soft_amber, width=3)

    y += 34
    wrapped = textwrap.wrap(data["message"], width=44)
    for line in wrapped:
        draw.text((76, y), line, fill=body_brown, font=font_body)
        y += 44

    # Bagian soundtrack di bawah
    y = height - 125
    draw.line([(76, y - 22), (width - 76, y - 22)], fill=soft_amber, width=2)
    draw.text((76, y), f"Soundtrack: {data['soundtrack']}", fill=sub_amber, font=font_track)

    buf = io.BytesIO()
    canvas.save(buf, format="PNG")
    return buf.getvalue()


if "locked_phase" not in st.session_state:
    st.session_state.locked_phase = None

# Tampilan sebelum memilih (4 opsi fase cahaya)
if st.session_state.locked_phase is None:
    st.markdown(
        """
        <div class="hero-box">
            <div class="hero-badge">FROM MOONLIGHT TO MORNING SUN</div>
            <div class="hero-title">Pilih Satu Fase Cahayamu</div>
            <div class="hero-sub">
                Terima kasih sudah menitipkan ceritamu di bawah cahaya bulan tadi.
                Sekarang pilih <strong>satu</strong> fase cahaya yang paling kamu butuhkan—kartu
                khususmu akan langsung terbuka.
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    col1, col2 = st.columns(2)
    phases = list(CARDS.keys())
    for idx, phase_key in enumerate(phases):
        target_col = col1 if idx % 2 == 0 else col2
        with target_col:
            if st.button(f"{phase_key}", key=f"pick_{phase_key}"):
                st.session_state.locked_phase = phase_key
                st.rerun()

# Tampilan setelah memilih (terkunci ke 1 postcard eksklusif)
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
            {img_html}
            <div class="postcard-body">
                <div class="postcard-stamp">POSTCARD UNTUKMU  •  {active_data['tag']}</div>
                <div class="card-phase">{active_phase}</div>
                <div class="card-subtitle">{active_data['subtitle']}</div>
                <div class="card-message">{active_data['message']}</div>
                <div class="card-track"><strong>Soundtrack:</strong> {active_data['soundtrack']}</div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    # Pemutar lagu (mencoba autoplay setelah klik tombol pilihan)
    if os.path.exists(active_data["audio"]):
        st.audio(active_data["audio"], format="audio/mp3", autoplay=True)

    # Tombol download postcard PNG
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
