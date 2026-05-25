import streamlit as st
import torch
import torch.nn as nn
import numpy as np
from PIL import Image, ImageOps
import torchvision.transforms as transforms
import matplotlib.pyplot as plt
import matplotlib
import io
import base64
from pathlib import Path

matplotlib.rcParams['font.family'] = 'DejaVu Sans'

# ─── Page config ───────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="Inko – Nhận dạng chữ viết tay",
    page_icon="✒️",
    layout="centered",
    initial_sidebar_state="collapsed",
)

# ─── Logo base64 helper ────────────────────────────────────────────────────────
def get_logo_b64():
    logo_path = Path(os.path.dirname(__file__)) / "logo_2.png"
    if logo_path.exists():
        ...

# ─── CSS ───────────────────────────────────────────────────────────────────────
st.markdown("""
<style>
  @import url('https://fonts.googleapis.com/css2?family=Playfair+Display:wght@400;600;700&family=Lora:ital,wght@0,400;0,500;1,400&family=Crimson+Pro:ital,wght@0,300;0,400;1,300&display=swap');

  :root {
    --brown-dark:   #2C1A0E;
    --brown-mid:    #6B3A1F;
    --brown-warm:   #9C5B2A;
    --brown-light:  #C8895A;
    --brown-pale:   #E8C9A0;
    --cream:        #FAF3E8;
    --cream-dark:   #F0E4CF;
    --ink:          #1A0E05;
    --gold:         #B8860B;
    --gold-light:   #D4A843;
  }

  html, body, .stApp {
    background-color: var(--cream) !important;
    background-image:
      radial-gradient(ellipse at 10% 10%, rgba(156,91,42,0.08) 0%, transparent 60%),
      radial-gradient(ellipse at 90% 90%, rgba(107,58,31,0.06) 0%, transparent 60%),
      url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='4' height='4'%3E%3Crect width='4' height='4' fill='%23FAF3E8'/%3E%3Ccircle cx='1' cy='1' r='0.5' fill='rgba(156,91,42,0.06)'/%3E%3C/svg%3E");
    font-family: 'Lora', serif;
    color: var(--brown-dark);
  }

  /* Hide default Streamlit chrome */
  #MainMenu, footer, header { visibility: hidden; }
  .block-container { padding-top: 2rem; max-width: 780px; }

  /* ── Hero header ── */
  .inko-header {
    text-align: center;
    padding: 2.8rem 0 1.6rem;
    position: relative;
  }
  .inko-logo-wrap {
    display: inline-block;
    background: linear-gradient(145deg, var(--brown-mid), var(--brown-dark));
    border-radius: 22px;
    padding: 6px;
    box-shadow: 0 8px 32px rgba(44,26,14,0.35), 0 2px 8px rgba(44,26,14,0.2);
    margin-bottom: 1rem;
  }
  .inko-logo-wrap img {
    width: 88px; height: 88px;
    border-radius: 16px;
    display: block;
  }
  .inko-logo-text {
    font-family: 'Playfair Display', serif;
    font-size: 3.2rem;
    font-weight: 700;
    color: var(--brown-dark);
    letter-spacing: -0.02em;
    line-height: 1;
    margin: 0;
  }
  .inko-tagline {
    font-family: 'Crimson Pro', serif;
    font-style: italic;
    font-size: 1.05rem;
    color: var(--brown-warm);
    margin-top: 0.35rem;
    letter-spacing: 0.04em;
  }
  .inko-divider {
    width: 80px; height: 2px;
    background: linear-gradient(90deg, transparent, var(--brown-light), transparent);
    margin: 1.2rem auto 0;
    border-radius: 2px;
  }

  /* ── Upload card ── */
  .upload-card {
    background: linear-gradient(160deg, #FFFDF8 0%, var(--cream-dark) 100%);
    border: 1.5px solid var(--brown-pale);
    border-radius: 18px;
    padding: 2rem 2rem 1.5rem;
    box-shadow: 0 4px 24px rgba(44,26,14,0.09), 0 1px 4px rgba(44,26,14,0.06);
    margin-bottom: 1.5rem;
  }
  .card-title {
    font-family: 'Playfair Display', serif;
    font-size: 1.1rem;
    font-weight: 600;
    color: var(--brown-mid);
    margin-bottom: 0.8rem;
    display: flex; align-items: center; gap: 0.5rem;
  }

  /* ── Streamlit uploader override ── */
  [data-testid="stFileUploader"] {
    border: 2px dashed var(--brown-pale) !important;
    border-radius: 14px !important;
    background: rgba(250,243,232,0.6) !important;
    transition: border-color 0.2s;
  }
  [data-testid="stFileUploader"]:hover {
    border-color: var(--brown-light) !important;
  }
  [data-testid="stFileDropzone"] { background: transparent !important; }

  /* ── Predict button ── */
  .stButton > button {
    background: linear-gradient(135deg, var(--brown-mid) 0%, var(--brown-dark) 100%) !important;
    color: var(--cream) !important;
    font-family: 'Playfair Display', serif !important;
    font-size: 1rem !important;
    font-weight: 600 !important;
    letter-spacing: 0.06em !important;
    border: none !important;
    border-radius: 12px !important;
    padding: 0.65rem 2.2rem !important;
    box-shadow: 0 4px 16px rgba(44,26,14,0.30) !important;
    transition: all 0.2s ease !important;
    width: 100%;
  }
  .stButton > button:hover {
    background: linear-gradient(135deg, var(--brown-warm) 0%, var(--brown-mid) 100%) !important;
    box-shadow: 0 6px 20px rgba(44,26,14,0.40) !important;
    transform: translateY(-1px) !important;
  }

  /* ── Result card ── */
  .result-hero {
    text-align: center;
    padding: 2rem;
    background: linear-gradient(160deg, var(--brown-dark) 0%, var(--brown-mid) 100%);
    border-radius: 18px;
    margin-bottom: 1.2rem;
    box-shadow: 0 8px 32px rgba(44,26,14,0.30);
    position: relative;
    overflow: hidden;
  }
  .result-hero::before {
    content: '';
    position: absolute; inset: 0;
    background: radial-gradient(ellipse at 30% 30%, rgba(200,137,90,0.18) 0%, transparent 70%);
  }
  .result-letter {
    font-family: 'Playfair Display', serif;
    font-size: 5.5rem;
    font-weight: 700;
    color: var(--cream);
    line-height: 1;
    text-shadow: 0 4px 24px rgba(0,0,0,0.4);
    position: relative;
  }
  .result-label {
    font-family: 'Crimson Pro', serif;
    font-style: italic;
    font-size: 1rem;
    color: var(--brown-pale);
    margin-top: 0.3rem;
    letter-spacing: 0.06em;
    position: relative;
  }
  .result-conf {
    display: inline-block;
    background: rgba(255,255,255,0.12);
    border: 1px solid rgba(255,255,255,0.2);
    border-radius: 20px;
    padding: 0.3rem 1.1rem;
    font-family: 'Lora', serif;
    font-size: 1.05rem;
    color: var(--gold-light);
    font-weight: 500;
    margin-top: 0.6rem;
    position: relative;
  }

  /* ── Top-5 bars ── */
  .top5-card {
    background: linear-gradient(160deg, #FFFDF8 0%, var(--cream-dark) 100%);
    border: 1.5px solid var(--brown-pale);
    border-radius: 18px;
    padding: 1.5rem 1.8rem;
    box-shadow: 0 4px 24px rgba(44,26,14,0.07);
  }
  .top5-title {
    font-family: 'Playfair Display', serif;
    font-size: 0.95rem;
    font-weight: 600;
    color: var(--brown-mid);
    letter-spacing: 0.05em;
    text-transform: uppercase;
    margin-bottom: 1.1rem;
  }
  .bar-row {
    display: flex; align-items: center; gap: 0.75rem;
    margin-bottom: 0.65rem;
  }
  .bar-letter {
    font-family: 'Playfair Display', serif;
    font-size: 1.15rem;
    font-weight: 700;
    color: var(--brown-dark);
    width: 24px; text-align: center; flex-shrink: 0;
  }
  .bar-track {
    flex: 1;
    height: 10px;
    background: var(--cream-dark);
    border-radius: 6px;
    overflow: hidden;
    border: 1px solid rgba(156,91,42,0.15);
  }
  .bar-fill {
    height: 100%;
    border-radius: 6px;
    transition: width 0.8s cubic-bezier(0.16,1,0.3,1);
  }
  .bar-fill.top { background: linear-gradient(90deg, var(--brown-mid), var(--brown-light)); }
  .bar-fill.rest { background: linear-gradient(90deg, var(--brown-pale), #D4B896); }
  .bar-pct {
    font-family: 'Crimson Pro', serif;
    font-size: 0.92rem;
    color: var(--brown-warm);
    width: 44px; text-align: right; flex-shrink: 0;
    font-weight: 500;
  }

  /* ── Info note ── */
  .info-note {
    font-family: 'Crimson Pro', serif;
    font-style: italic;
    font-size: 0.88rem;
    color: var(--brown-light);
    text-align: center;
    margin-top: 1.8rem;
    padding-top: 1.2rem;
    border-top: 1px solid var(--cream-dark);
  }

  /* spinners etc */
  .stSpinner > div { border-top-color: var(--brown-mid) !important; }
</style>
""", unsafe_allow_html=True)


# ─── Model ─────────────────────────────────────────────────────────────────────
LABELS = list("ABCDEFGHIJKLMNOPQRSTUVWXYZ")
DEVICE = torch.device("cuda" if torch.cuda.is_available() else "cpu")

class ANN(nn.Module):
    def __init__(self):
        super().__init__()
        self.network = nn.Sequential(
            nn.Linear(784, 512), nn.BatchNorm1d(512), nn.ReLU(), nn.Dropout(0.4),
            nn.Linear(512, 256), nn.BatchNorm1d(256), nn.ReLU(), nn.Dropout(0.3),
            nn.Linear(256, 128), nn.BatchNorm1d(128), nn.ReLU(), nn.Dropout(0.2),
            nn.Linear(128, 64),  nn.BatchNorm1d(64),  nn.ReLU(),
            nn.Linear(64, 26),
        )
    def forward(self, x):
        return self.network(x.view(x.size(0), -1))

import os

@st.cache_resource
def load_model():
    model = ANN().to(DEVICE)
    # Luôn tìm file .pth cùng thư mục với app.py
    model_path = os.path.join(os.path.dirname(__file__), "ann_letters_best.pth")
    model.load_state_dict(torch.load(model_path, map_location=DEVICE))
    model.eval()
    return model

def predict(pil_image):
    img = pil_image.convert("L")
    img = ImageOps.autocontrast(img)
    if np.array(img).mean() > 127:
        img = ImageOps.invert(img)
    arr = np.array(img)
    rows = np.any(arr > 30, axis=1)
    cols = np.any(arr > 30, axis=0)
    if rows.any() and cols.any():
        rmin, rmax = np.where(rows)[0][[0, -1]]
        cmin, cmax = np.where(cols)[0][[0, -1]]
        pad = 4
        rmin = max(0, rmin-pad); rmax = min(arr.shape[0], rmax+pad)
        cmin = max(0, cmin-pad); cmax = min(arr.shape[1], cmax+pad)
        img = img.crop((cmin, rmin, cmax, rmax))
    img = img.resize((28, 28), Image.LANCZOS)
    transform = transforms.Compose([
        transforms.ToTensor(),
        transforms.Normalize((0.1307,), (0.3081,))
    ])
    tensor = transform(img).unsqueeze(0).to(DEVICE)
    with torch.no_grad():
        probs = torch.softmax(model(tensor), dim=1).squeeze()
    top5_probs, top5_idx = probs.topk(5)
    return [(LABELS[int(i)], float(p)*100) for i, p in zip(top5_idx, top5_probs)]


# ─── Header ────────────────────────────────────────────────────────────────────
logo_b64 = get_logo_b64()
logo_html = (
    f'<div class="inko-logo-wrap"><img src="data:image/png;base64,{logo_b64}" /></div>'
    if logo_b64 else '<div style="font-size:3rem;margin-bottom:0.5rem">✒️</div>'
)

st.markdown(f"""
<div class="inko-header">
  {logo_html}
  <div class="inko-logo-text">Inko</div>
  <div class="inko-tagline">Nhận dạng chữ viết tay thông minh</div>
  <div class="inko-divider"></div>
</div>
""", unsafe_allow_html=True)


# ─── Upload card ───────────────────────────────────────────────────────────────
st.markdown('<div class="upload-card">', unsafe_allow_html=True)
st.markdown('<div class="card-title">✦ Tải ảnh chữ cái lên</div>', unsafe_allow_html=True)

uploaded = st.file_uploader(
    label="Kéo & thả hoặc nhấn để chọn ảnh",
    type=["png", "jpg", "jpeg", "bmp", "webp"],
    label_visibility="collapsed",
)

col_prev, col_btn = st.columns([1, 1], gap="medium")

if uploaded:
    pil_img = Image.open(uploaded)
    with col_prev:
        st.image(pil_img, caption="Ảnh đầu vào", use_container_width=True)

    with col_btn:
        st.markdown("<br>", unsafe_allow_html=True)
        run = st.button("✒️  Nhận dạng ngay", key="predict_btn")

st.markdown('</div>', unsafe_allow_html=True)


# ─── Prediction ────────────────────────────────────────────────────────────────
if uploaded and run:
    try:
        model = load_model()
        with st.spinner("Đang phân tích nét chữ…"):
            results = predict(pil_img)

        best_letter, best_conf = results[0]

        # Hero result
        st.markdown(f"""
        <div class="result-hero">
          <div class="result-letter">{best_letter}</div>
          <div class="result-label">Chữ cái được nhận dạng</div>
          <div class="result-conf">Độ tin cậy {best_conf:.1f}%</div>
        </div>
        """, unsafe_allow_html=True)



    except FileNotFoundError:
        st.error("⚠️ Không tìm thấy file `ann_letters_best.pth`. Vui lòng đặt model vào cùng thư mục với app.")
    except Exception as e:
        st.error(f"⚠️ Lỗi: {e}")

elif not uploaded:
    st.markdown("""
    <div style="text-align:center; padding: 1rem 0 0.5rem; color: #9C5B2A;
                font-family:'Crimson Pro',serif; font-style:italic; font-size:0.95rem;">
      Hỗ trợ ảnh PNG, JPG, BMP, WebP — chữ hoa A–Z
    </div>
    """, unsafe_allow_html=True)

st.markdown("""
<div class="info-note">
  Inko sử dụng mạng ANN huấn luyện trên bộ dữ liệu EMNIST Letters &nbsp;·&nbsp;
  Mô hình nhận dạng 26 chữ cái Latinh viết hoa
</div>
""", unsafe_allow_html=True)
