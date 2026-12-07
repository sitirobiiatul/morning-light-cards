import io
import textwrap
import streamlit as st
from PIL import Image, ImageDraw, ImageFont

# Konfigurasi halaman (harus di atas sebelum st.markdown / elemen UI lain)
st.set_page_config(
    page_title="Morning Light Cards",
    page_icon="🌅",
    layout="centered",
)

# Data 4 fase cahaya/matahari
CARDS = {
    "First Dawn": {
        "emoji": "🌅",
        "subtitle": "Fajar Pertama — Ruang Tenang & Awal Baru",
        "message": (
            "Nggak semua awal baru harus dimulai dengan langkah besar yang terburu-buru. "
            "Kalau tahun ini terasa berat dan banyak hal yang menguras energi, semoga di "
            "halaman berikutnya kamu dikasih ruang yang lebih tenang buat bernapas. "
            "Pelan-pelan aja—kamu nggak tertinggal apa pun, kamu cuma lagi mengambil jeda "
            "sebelum cahaya pagi benar-benar terang."
        ),
        "soundtrack": "Prologue — Reality Club",
    },
    "Morning Sun": {
        "emoji": "🌤️",
        "subtitle": "Matahari Pagi — Kehangatan & Rasa Cukup",
        "message": (
            "Semoga di hari-hari ke depan, kamu lebih sering ketemu sama hal-hal kecil "
            "yang bikin hati hangat tanpa alasan rumit. Kamu sudah bertahan dan melewati "
            "banyak hal sejauh ini dengan caramu sendiri—dan itu sudah lebih dari cukup. "
            "Semoga langkahmu di tahun depan terasa lebih ringan, penuh tawa yang tulus, "
            "dan dikelilingi orang-orang yang bikin kamu merasa pulang."
        ),
        "soundtrack": "Here Comes the Sun — The Beatles",
    },
    "Noon Light": {
        "emoji": "☀️",
        "subtitle": "Cahaya Tengah Hari — Keberanian & Arah Jelas",
        "message": (
            "Kalau ada rencana, mimpi, atau langkah berani yang selama ini masih kamu "
            "simpan di kepala, semoga tahun depan jadi waktu di mana semuanya menemukan "
            "jalannya. Kamu punya kapasitas lebih besar dari yang sering kamu ragukan "
            "sendiri. Jangan takut ambil ruang dan melangkah penuh—cahayamu nggak perlu "
            "dikecilkan demi siapa pun."
        ),
        "soundtrack": "Don't Look Back in Anger — Oasis",
    },
    "Golden Hour": {
        "emoji": "🌇",
        "subtitle": "Senja Keemasan — Apresiasi & Rasa Syukur",
        "message": (
            "Terima kasih sudah menjadi bagian dari cerita di tahun ini—entah lewat "
            "obrolan panjang maupun sapaan singkat di sela kesibukan. Sebelum semuanya "
            "berganti baru, semoga kamu sempat berhenti sebentar buat mengapresiasi dirimu "
            "sendiri atas semua hal yang berhasil kamu lewati. Apa pun bentuk perjalanannya, "
            "semoga kamu selalu merasa cukup dan dicintai."
        ),
        "soundtrack": "Wish You Were Here — Pink Floyd",
    },
}

# Styling Deep Blue & Yellow
st.markdown(
    """
    <style>
    .stApp {
        background: radial-gradient(circle at top, #182B5C 0%, #0B132B 65%, #060A17 100%);
        color: #F4F6FB;
    }
    .hero-box {
        text-align: center;
        padding: 1.2rem 1rem 0.6rem 1rem;
    }
    .hero-badge {
        display: inline-block;
        padding: 0.25rem 0.8rem;
        border-radius: 999px;
        border: 1px solid rgba(246, 174, 45, 0.45);
        color: #FFD166;
        font-size: 0.82rem;
        letter-spacing: 0.04em;
        margin-bottom: 0.7rem;
        background: rgba(246, 174, 45, 0.08);
    }
    .hero-title {
        color: #FFD166;
        font-size: 2.1rem;
        font-weight: 700;
        margin-bottom: 0.4rem;
    }
    .hero-sub {
        color: #CBD5E1;
        font-size: 0.98rem;
        max-width: 560px;
        margin: 0 auto 1.2rem auto;
        line-height: 1.6;
    }
    .gift-card {
        background: linear-gradient(160deg, rgba(22, 39, 82, 0.92) 0%, rgba(12, 22, 48, 0.96) 100%);
        border: 1.5px solid #F6AE2D;
        border-radius: 22px;
        padding: 2rem 1.8rem;
        box-shadow: 0 18px 45px rgba(0, 0, 0, 0.45), 0 0 28px rgba(246, 174, 45, 0.12);
        margin-top: 1rem;
        margin-bottom: 1.2rem;
    }
    .card-phase {
        color: #FFD166;
        font-size: 1.45rem;
        font-weight: 700;
        margin-bottom: 0.2rem;
    }
    .card-subtitle {
        color: #F6AE2D;
        font-size: 0.92rem;
        opacity: 0.9;
        margin-bottom: 1.2rem;
    }
    .card-message {
        color: #F8FAFC;
        font-size: 1.03rem;
        line-height: 1.78;
        margin-bottom: 1.4rem;
    }
    .card-track {
        border-top: 1px dashed rgba(246, 174, 45, 0.35);
        padding-top: 0.9rem;
        color: #FDE68A;
        font-size: 0.9rem;
    }
    div.stButton > button {
        width: 100%;
        border-radius: 12px;
        border: 1px solid rgba(246, 174, 45, 0.4);
        background-color: rgba(19, 34, 71, 0.85);
        color: #F8FAFC;
        padding: 0.65rem 0.5rem;
        font-weight: 600;
        transition: all 0.2s ease;
    }
    div.stButton > button:hover {
        border-color: #FFD166;
        color: #FFD166;
        background-color: rgba(246, 174, 45, 0.14);
    }
    </style>
    """,
    unsafe_allow_html=True,
)


def render_card_image(phase_name: str, data: dict) -> bytes:
    """Membuat gambar kartu PNG bertema Deep Blue & Yellow."""
    width, height = 900, 1125
    bg_color = (11, 19, 43)
    accent_gold = (246, 174, 45)
    soft_gold = (253, 230, 138)
    text_white = (248, 250, 252)
    muted_text = (203, 213, 225)

    img = Image.new("RGB", (width, height), bg_color)
    draw = ImageDraw.Draw(img)

    # Bingkai luar & dalam
    draw.rounded_rectangle([36, 36, width - 36, height - 36], radius=36, outline=accent_gold, width=4)
    draw.rounded_rectangle([54, 54, width - 54, height - 54], radius=28, outline=(56, 78, 130), width=1)

    # Dekorasi lingkaran cahaya lembut di kanan atas
    draw.ellipse([610, -90, 990, 290], fill=(24, 43, 92))

    try:
        font_tag = ImageFont.truetype("arial.ttf", 24)
        font_title = ImageFont.truetype("arialbd.ttf", 52)
        font_sub = ImageFont.truetype("arial.ttf", 28)
        font_body = ImageFont.truetype("arial.ttf", 31)
        font_track = ImageFont.truetype("arialbd.ttf", 26)
    except IOError:
        font_tag = ImageFont.load_default()
        font_title = ImageFont.load_default()
        font_sub = ImageFont.load_default()
        font_body = ImageFont.load_default()
        font_track = ImageFont.load_default()

    y = 105
    draw.text((95, y), "FROM MOON TO MORNING LIGHT", fill=soft_gold, font=font_tag)

    y += 58
    draw.text((95, y), f"{data['emoji']}  {phase_name}", fill=accent_gold, font=font_title)

    y += 72
    draw.text((95, y), data["subtitle"], fill=muted_text, font=font_sub)

    # Garis pemisah
    y += 58
    draw.line([(95, y), (width - 95, y)], fill=accent_gold, width=2)

    # Isi pesan
    y += 42
    wrapped_lines = textwrap.wrap(data["message"], width=42)
    for line in wrapped_lines:
        draw.text((95, y), line, fill=text_white, font=font_body)
        y += 46

    # Soundtrack di bagian bawah
    y = height - 180
    draw.line([(95, y - 24), (width - 95, y - 24)], fill=(56, 78, 130), width=2)
    draw.text((95, y), f"♫  {data['soundtrack']}", fill=soft_gold, font=font_track)

    buf = io.BytesIO()
    img.save(buf, format="PNG")
    return buf.getvalue()


if "selected_phase" not in st.session_state:
    st.session_state.selected_phase = "Morning Sun"

st.markdown(
    """
    <div class="hero-box">
        <div class="hero-badge">🌙 → ☀️ YEAR-END GIFT CARD</div>
        <div class="hero-title">Pilih Fase Cahayamu</div>
        <div class="hero-sub">
            Terima kasih sudah menitipkan jejakmu di bawah cahaya bulan tadi.
            Sekarang pilih satu fase cahaya yang paling pas buat nemenin langkahmu ke depan.
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)

# Tombol pilihan 4 fase cahaya
cols = st.columns(4)
for idx, (phase_key, phase_val) in enumerate(CARDS.items()):
    with cols[idx]:
        label = f"{phase_val['emoji']} {phase_key}"
        if st.button(label, key=f"btn_{phase_key}"):
            st.session_state.selected_phase = phase_key

active_phase = st.session_state.selected_phase
active_data = CARDS[active_phase]

# Render kartu interaktif
st.markdown(
    f"""
    <div class="gift-card">
        <div class="card-phase">{active_data['emoji']} {active_phase}</div>
        <div class="card-subtitle">{active_data['subtitle']}</div>
        <div class="card-message">{active_data['message']}</div>
        <div class="card-track"><strong>Soundtrack:</strong> {active_data['soundtrack']}</div>
    </div>
    """,
    unsafe_allow_html=True,
)

# Tombol download PNG
img_bytes = render_card_image(active_phase, active_data)
file_slug = active_phase.lower().replace(" ", "_")

st.download_button(
    label=f"⬇️ Simpan Kartu {active_phase} (PNG)",
    data=img_bytes,
    file_name=f"{file_slug}_gift_card.png",
    mime="image/png",
    use_container_width=True,
)
