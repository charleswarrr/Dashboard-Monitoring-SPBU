import sqlite3
import json
import base64

from datetime import datetime, date
from pathlib import Path
from uuid import uuid4
from io import BytesIO

import pandas as pd
import plotly.express as px
import streamlit as st

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.pdfbase.pdfmetrics import stringWidth
from reportlab.pdfgen import canvas
from reportlab.lib.utils import ImageReader

def apply_custom_theme(mode="light"):
    """Menerapkan tema visual bernuansa Pertamina Retail."""
    if mode == "light":
        bg_main = "#F4F7FA"
        bg_card = "#FFFFFF"
        bg_sidebar_top = "#0A2850"
        bg_sidebar_bottom = "#073B73"
        text_main = "#182230"
        text_muted = "#667085"
        border = "#D9E2EC"
        input_bg = "#FFFFFF"
        tab_bg = "#EAF2FA"
        placeholder_text = "#667085"

        uploader_bg = "#FFFFFF"
        uploader_text = "#182230"
        uploader_muted = "#667085"
        uploader_button_bg = "#EEF4FA"

        accent_blue = "#0054A6"
        camera_bg = "#EAF2FA"
        camera_border = "#D9E2EC"
        

    else:
        bg_main = "#0A1220"
        bg_card = "#111C2E"
        bg_sidebar_top = "#071A33"
        bg_sidebar_bottom = "#0A315E"
        text_main = "#F7FAFC"
        text_muted = "#AEBBCD"
        border = "#2A3A50"
        input_bg = "#17253A"
        tab_bg = "#162A44"
        placeholder_text = "#FFFFFF"

        uploader_bg = "#17253A"
        uploader_text = "#F7FAFC"
        uploader_muted = "#BBC5D6"
        uploader_button_bg = "#22344D"

        accent_blue = "#4DA3FF"
        camera_bg = "#0E1B2D"
        camera_border = "#2A3A50"

    blue = "#0054A6"
    red = "#E2231A"
    green = "#00A651"
    yellow = "#F6C700"
    sidebar_input_bg = "#FFFFFF"
    sidebar_input_text = "#172033"

    st.markdown(
        f"""
        <style>
        :root {{
            --prt-blue: {blue};
            --prt-red: {red};
            --prt-green: {green};
            --prt-yellow: {yellow};
            --app-bg: {bg_main};
            --card-bg: {bg_card};
            --main-text: {text_main};
            --muted-text: {text_muted};
            --line: {border};
            --input-bg: {input_bg};
            --tab-bg: {tab_bg};
        }}

        /* Area utama */
        .stApp {{
            background: {bg_main};
            color: {text_main};
        }}

        [data-testid="stHeader"] {{
            background: rgba(0, 0, 0, 0);
        }}

        .block-container {{
            max-width: 1500px;
            padding-top: 1.4rem;
            padding-bottom: 3rem;
        }}

        /* Sidebar */
        section[data-testid="stSidebar"] {{
            background: linear-gradient(
                180deg,
                {bg_sidebar_top} 0%,
                {bg_sidebar_bottom} 100%
            );
            border-right: 1px solid rgba(255,255,255,0.08);
        }}

        section[data-testid="stSidebar"] [data-testid="stWidgetLabel"] p,
        section[data-testid="stSidebar"] .stRadio label p,
        section[data-testid="stSidebar"] .stToggle label p {{
            color: #FFFFFF !important;
            font-weight: 600;
        }}

        .brand-lockup {{
            padding: 0.85rem 0.85rem 0.95rem;
            margin-bottom: 0.55rem;
            border: 1px solid rgba(255,255,255,0.14);
            border-radius: 15px;
            background: rgba(255,255,255,0.06);
            box-shadow: 0 10px 25px rgba(0,0,0,0.10);
        }}

        .brand-name {{
            color: #FFFFFF;
            font-size: 1.05rem;
            font-weight: 800;
            letter-spacing: 0.07em;
            line-height: 1.2;
        }}

        .brand-subtitle {{
            color: rgba(255,255,255,0.73);
            font-size: 0.78rem;
            margin-top: 0.22rem;
        }}

        .brand-stripe {{
            display: grid;
            grid-template-columns: 2fr 1fr 1fr;
            gap: 4px;
            margin-top: 0.7rem;
        }}

        .brand-stripe span {{
            display: block;
            height: 5px;
            border-radius: 999px;
        }}

        .brand-stripe .blue {{ background: {blue}; }}
        .brand-stripe .red {{ background: {red}; }}
        .brand-stripe .green {{ background: {green}; }}

        /* Kotak pilihan pada sidebar: sengaja putih agar teks selalu terlihat */
        section[data-testid="stSidebar"] div[data-baseweb="select"] > div {{
            background: {sidebar_input_bg} !important;
            border: 1px solid rgba(255,255,255,0.28) !important;
            border-radius: 10px !important;
        }}

        section[data-testid="stSidebar"] div[data-baseweb="select"] span,
        section[data-testid="stSidebar"] div[data-baseweb="select"] input {{
            color: {sidebar_input_text} !important;
            -webkit-text-fill-color: {sidebar_input_text} !important;
        }}

        section[data-testid="stSidebar"] div[data-baseweb="select"] svg {{
            fill: {sidebar_input_text} !important;
            color: {sidebar_input_text} !important;
        }}

        /* Header utama */
        .pertamina-hero {{
            position: relative;
            overflow: hidden;
            margin-bottom: 1.25rem;
            padding: 1.35rem 1.55rem 1.25rem;
            border-radius: 18px;
            color: #FFFFFF;
            background:
                radial-gradient(circle at 92% 20%, rgba(0,166,81,0.30), transparent 24%),
                radial-gradient(circle at 78% 80%, rgba(226,35,26,0.24), transparent 25%),
                linear-gradient(115deg, #073B73 0%, #0054A6 58%, #006B77 100%);
            box-shadow: 0 14px 32px rgba(0,84,166,0.22);
        }}

        .hero-kicker {{
            color: rgba(255,255,255,0.80);
            font-size: 0.77rem;
            font-weight: 800;
            letter-spacing: 0.12em;
            text-transform: uppercase;
        }}

        .hero-title {{
            color: #FFFFFF !important;
            font-size: clamp(1.65rem, 2.2vw, 2.35rem);
            font-weight: 800;
            line-height: 1.14;
            margin: 0.35rem 0 0.3rem;
            text-shadow: 0 2px 5px rgba(0, 0, 0, 0.22);
        }}

        .hero-subtitle {{
            color: #FFFFFF !important;
            font-size: 0.94rem;
            font-weight: 500;
            line-height: 1.6;
            max-width: 900px;
            margin: 0;
            opacity: 1;
            text-shadow: 0 1px 3px rgba(0, 0, 0, 0.20);
        }}

        .hero-stripe {{
            display: grid;
            grid-template-columns: 2.2fr 1fr 1fr 0.7fr;
            gap: 5px;
            margin-top: 1rem;
        }}

        .hero-stripe span {{
            height: 6px;
            border-radius: 999px;
        }}

        .hero-stripe .blue {{ background: #7DB8F0; }}
        .hero-stripe .red {{ background: {red}; }}
        .hero-stripe .green {{ background: {green}; }}
        .hero-stripe .yellow {{ background: {yellow}; }}

        /* Tipografi konten */
        [data-testid="stMain"] h2,
        [data-testid="stMain"] h3,
        [data-testid="stMain"] h4 {{
            color: {text_main} !important;
            font-weight: 750;
        }}

        [data-testid="stMain"] h2 {{
            margin-top: 0.4rem;
        }}

        [data-testid="stMain"] h3 {{
            border-left: 5px solid {red};
            padding-left: 0.65rem;
            margin-top: 0.8rem;
        }}

        [data-testid="stMain"] h4 {{
            color: {accent_blue} !important;
        }}

        [data-testid="stMain"] p,
        [data-testid="stMain"] label {{
            color: {text_main};
        }}

        /* Form dan card */
        div[data-testid="stForm"] {{
            background: {bg_card};
            border: 1px solid {border};
            border-top: 4px solid {blue};
            border-radius: 16px;
            padding: 1.15rem 1.15rem 1.5rem;
            box-shadow: 0 8px 24px rgba(15,35,60,0.07);
        }}

        div[data-testid="stForm"] label {{
            font-weight: 650;
        }}

        /* Input */
        .stTextInput input,
        .stTextArea textarea,
        .stNumberInput input,
        .stDateInput input,
        [data-testid="stMain"] .stSelectbox div[data-baseweb="select"] > div {{
            background: {input_bg} !important;
            color: {text_main} !important;
            border: 1px solid {border} !important;
            border-radius: 10px !important;
        }}

        .stTextArea textarea {{
            min-height: 96px;
        }}

        .stTextInput input:focus,
        .stTextArea textarea:focus,
        .stNumberInput input:focus,
        .stDateInput input:focus {{
            border-color: {blue} !important;
            box-shadow: 0 0 0 3px rgba(0,84,166,0.13) !important;
        }}

                /* =====================================
           NUMBER INPUT LIGHT DAN DARK MODE
           ===================================== */

        /* Kotak utama number input */
        [data-testid="stNumberInput"]
        div[data-baseweb="input"] {{
            background: {input_bg} !important;
            color: {text_main} !important;
            border: 1px solid {border} !important;
            border-radius: 10px !important;
            overflow: hidden !important;
            box-shadow: none !important;
        }}

        /* Kolom angka */
        [data-testid="stNumberInput"] input {{
            background: {input_bg} !important;
            color: {text_main} !important;
            -webkit-text-fill-color: {text_main} !important;

            border: none !important;
            border-radius: 0 !important;
            box-shadow: none !important;
        }}

        /* Tombol minus dan plus */
        [data-testid="stNumberInput"] button {{
            background: {input_bg} !important;
            color: {text_main} !important;
            -webkit-text-fill-color: {text_main} !important;

            border: none !important;
            border-left: 1px solid {border} !important;
            border-radius: 0 !important;
            box-shadow: none !important;
            opacity: 1 !important;
        }}

        /* Isi tombol minus dan plus */
        [data-testid="stNumberInput"] button p,
        [data-testid="stNumberInput"] button span,
        [data-testid="stNumberInput"] button div {{
            color: {text_main} !important;
            -webkit-text-fill-color: {text_main} !important;
            opacity: 1 !important;
        }}

        /* Ikon pada tombol */
        [data-testid="stNumberInput"] button svg {{
            color: {text_main} !important;
            fill: {text_main} !important;
            stroke: {text_main} !important;
        }}

        /* Efek ketika tombol disentuh mouse */
        [data-testid="stNumberInput"] button:hover {{
            background: {tab_bg} !important;
            color: {accent_blue} !important;
        }}

        [data-testid="stNumberInput"] button:hover p,
        [data-testid="stNumberInput"] button:hover span,
        [data-testid="stNumberInput"] button:hover div,
        [data-testid="stNumberInput"] button:hover svg {{
            color: {accent_blue} !important;
            -webkit-text-fill-color: {accent_blue} !important;
            fill: {accent_blue} !important;
            stroke: {accent_blue} !important;
        }}

        /* Kondisi tombol tidak aktif */
        [data-testid="stNumberInput"] button:disabled {{
            background: {input_bg} !important;
            color: {text_muted} !important;
            opacity: 0.55 !important;
        }}

        /* Tab */
        div[data-baseweb="tab-list"] {{
            gap: 10px;
            background: transparent;
            border-bottom: 1px solid {border};
            padding: 0 0 10px 0;
        }}

        button[data-baseweb="tab"] {{
            background: {bg_card} !important;
            color: {text_main} !important;
            border: 1px solid {border} !important;
            border-radius: 10px !important;
            margin: 0 !important;
            padding: 0.68rem 1rem !important;
            box-shadow: 0 3px 10px rgba(15, 35, 60, 0.06);
        }}

        button[data-baseweb="tab"] p {{
            color: {text_main} !important;
            font-weight: 650 !important;
        }}

        button[data-baseweb="tab"]:hover {{
            border-color: {blue} !important;
            background: {tab_bg} !important;
        }}

        button[data-baseweb="tab"][aria-selected="true"] {{
            background: {blue} !important;
            border-color: {blue} !important;
            box-shadow: 0 5px 14px rgba(0, 84, 166, 0.20);
        }}

        button[data-baseweb="tab"][aria-selected="true"] p {{
            color: #FFFFFF !important;
            font-weight: 750 !important;
        }}

        div[data-baseweb="tab-highlight"] {{
            display: none !important;
        }}

        /* =====================================
           TOMBOL UTAMA DAN TOMBOL SIMPAN DATA
           ===================================== */

        .stButton > button,
        .stDownloadButton > button,
        div[data-testid="stFormSubmitButton"] > button {{
            background: linear-gradient(
                90deg,
                {blue} 0%,
                #0072BC 100%
            ) !important;
            color: #FFFFFF !important;
            border: none !important;
            border-radius: 10px !important;
            padding: 0.68rem 1.35rem !important;
            min-height: 44px;
            font-weight: 750 !important;
            box-shadow: 0 6px 16px rgba(0, 84, 166, 0.25);
            transition:
                transform 0.15s ease,
                background 0.15s ease,
                box-shadow 0.15s ease;
        }}

        /* Memastikan teks tombol selalu putih */
        .stButton > button p,
        .stButton > button span,
        .stDownloadButton > button p,
        .stDownloadButton > button span,
        div[data-testid="stFormSubmitButton"] > button p,
        div[data-testid="stFormSubmitButton"] > button span {{
            color: #FFFFFF !important;
            -webkit-text-fill-color: #FFFFFF !important;
            font-weight: 750 !important;
        }}

        /* Tombol Simpan Data di sebelah kanan */
        div[data-testid="stFormSubmitButton"] {{
            display: flex;
            justify-content: flex-end;
            margin-top: 1.25rem;
        }}

        .stButton > button:hover,
        .stDownloadButton > button:hover,
        div[data-testid="stFormSubmitButton"] > button:hover {{
            background: linear-gradient(
                90deg,
                #003F7D 0%,
                #005FA3 100%
            ) !important;
            color: #FFFFFF !important;
            border: none !important;
            transform: translateY(-1px);
            box-shadow: 0 8px 18px rgba(0, 84, 166, 0.32);
        }}

        .stButton > button:hover p,
        .stButton > button:hover span,
        .stDownloadButton > button:hover p,
        .stDownloadButton > button:hover span,
        div[data-testid="stFormSubmitButton"] > button:hover p,
        div[data-testid="stFormSubmitButton"] > button:hover span {{
            color: #FFFFFF !important;
            -webkit-text-fill-color: #FFFFFF !important;
        }}

        .stButton > button:active,
        .stDownloadButton > button:active,
        div[data-testid="stFormSubmitButton"] > button:active {{
            transform: translateY(0);
            box-shadow: 0 4px 10px rgba(0, 84, 166, 0.22);
        }}

        /* KPI */
        div[data-testid="metric-container"] {{
            background: {bg_card};
            border: 1px solid {border};
            border-top: 4px solid {green};
            padding: 0.95rem;
            border-radius: 14px;
            box-shadow: 0 7px 18px rgba(15,35,60,0.06);
        }}

        div[data-testid="metric-container"] label {{
            color: {text_muted} !important;
        }}

        /* Tabel, alert, expander */
        div[data-testid="stDataFrame"] {{
            background: {bg_card};
            border: 1px solid {border};
            border-radius: 12px;
            padding: 6px;
            overflow: hidden;
        }}

        details {{
            background: {bg_card};
            border: 1px solid {border};
            border-radius: 10px;
            padding: 0.5rem;
        }}

        [data-testid="stAlert"] {{
            border-radius: 12px;
        }}

        /* Radio menu sidebar */
        section[data-testid="stSidebar"] .stRadio > div {{
            gap: 0.18rem;
        }}

        section[data-testid="stSidebar"] .stRadio label {{
            padding: 0.36rem 0.25rem;
            border-radius: 8px;
        }}

        /* Teks bantuan */
        .stCaptionContainer,
        [data-testid="stCaptionContainer"] {{
            color: {text_muted} !important;
        }}

        .teks-utama {{
            color: {text_main} !important;
        }}

        .teks-tambahan {{
            color: {text_muted} !important;
        }}

        .stTextInput input::placeholder,
        .stTextArea textarea::placeholder,
        .stNumberInput input::placeholder,
        .stDateInput input::placeholder {{
            color: {placeholder_text} !important;
            -webkit-text-fill-color: {placeholder_text} !important;
            opacity: 1 !important;
        }}

        /* Placeholder atau tulisan di selectbox */
        [data-testid="stMain"]
        div[data-baseweb="select"] span,
        [data-testid="stMain"]
        div[data-baseweb="select"] input {{
            color: {text_main} !important;
            -webkit-text-fill-color: {text_main} !important;
            opacity: 1 !important;
        }}

        /* Placeholder di dalam pop-up */
        [data-testid="stDialog"] input::placeholder,
        [data-testid="stDialog"] textarea::placeholder {{
            color: {placeholder_text} !important;
            -webkit-text-fill-color: {placeholder_text} !important;
            opacity: 1 !important;
        }}

        /* =====================================
           FILE UPLOADER LIGHT DAN DARK MODE
           ===================================== */

        /* Label Upload Dokumen Pendukung */
        [data-testid="stFileUploader"]
        [data-testid="stWidgetLabel"] p {{
            color: {text_main} !important;
            -webkit-text-fill-color: {text_main} !important;
            font-weight: 650 !important;
        }}

        /* Kotak dropzone */
        [data-testid="stFileUploaderDropzone"] {{
            background: {uploader_bg} !important;
            color: {uploader_text} !important;
            border: 1px dashed {border} !important;
            border-radius: 12px !important;
            box-shadow: none !important;
        }}

        [data-testid="stFileUploaderDropzone"]:hover {{
            background: {tab_bg} !important;
            border-color: {accent_blue} !important;
        }}

        /*
        Semua kemungkinan elemen teks di dropzone.
        Ini dibuat lebih luas supaya tetap bekerja
        walaupun struktur internal Streamlit berubah.
        */
        [data-testid="stFileUploaderDropzoneInstructions"],
        [data-testid="stFileUploaderDropzoneInstructions"] *,
        [data-testid="stFileUploaderDropzone"] p,
        [data-testid="stFileUploaderDropzone"] span,
        [data-testid="stFileUploaderDropzone"] small,
        [data-testid="stFileUploaderDropzone"] div {{
            color: {uploader_text} !important;
            -webkit-text-fill-color: {uploader_text} !important;
            opacity: 1 !important;
        }}

        /* Tulisan Limit 200MB */
        [data-testid="stFileUploaderDropzoneInstructions"] small,
        [data-testid="stFileUploaderDropzone"] small {{
            color: {uploader_muted} !important;
            -webkit-text-fill-color: {uploader_muted} !important;
            opacity: 1 !important;
        }}

        /* Ikon uploader: pertahankan bentuk asli Streamlit */
        [data-testid="stFileUploaderDropzone"] svg {{
            color: {accent_blue} !important;
        }}

        /* Tombol Browse files */
        [data-testid="stFileUploaderDropzone"] button {{
            background: {uploader_button_bg} !important;
            color: {uploader_text} !important;
            border: 1px solid {border} !important;
            border-radius: 9px !important;
            box-shadow: none !important;
            opacity: 1 !important;
        }}

        [data-testid="stFileUploaderDropzone"] button p,
        [data-testid="stFileUploaderDropzone"] button span,
        [data-testid="stFileUploaderDropzone"] button div {{
            color: {uploader_text} !important;
            -webkit-text-fill-color: {uploader_text} !important;
            opacity: 1 !important;
        }}

        [data-testid="stFileUploaderDropzone"] button:hover {{
            background: {tab_bg} !important;
            border-color: {accent_blue} !important;
        }}

        /* File yang sudah dipilih */
        [data-testid="stFileUploaderFile"],
        .stFileUploaderFile {{
            background: {uploader_bg} !important;
            color: {uploader_text} !important;
            border: 1px solid {border} !important;
            border-radius: 10px !important;
            padding: 0.5rem !important;
        }}

        [data-testid="stFileUploaderFile"] p,
        [data-testid="stFileUploaderFile"] span,
        [data-testid="stFileUploaderFile"] small,
        .stFileUploaderFile p,
        .stFileUploaderFile span,
        .stFileUploaderFile small {{
            color: {uploader_text} !important;
            -webkit-text-fill-color: {uploader_text} !important;
        }}

                /* =====================================
           CAMERA INPUT LIGHT DAN DARK MODE
           ===================================== */

        /* Label Ambil Foto 1, Ambil Foto 2, dst. */
        [data-testid="stCameraInput"]
        [data-testid="stWidgetLabel"] p,
        [data-testid="stCameraInput"] label,
        [data-testid="stCameraInput"] label p {{
            color: {text_main} !important;
            -webkit-text-fill-color: {text_main} !important;
            font-weight: 650 !important;
        }}

        /* Container kamera */
        [data-testid="stCameraInput"] {{
            background: transparent !important;
            color: {text_main} !important;
        }}

        /*
        Wrapper gambar/video dibuat gelap agar tidak
        menampilkan bidang putih di dark mode.
        */
        [data-testid="stCameraInput"] div:has(> video),
        [data-testid="stCameraInput"] div:has(> img),
        [data-testid="stCameraInput"] div:has(> canvas) {{
            background: {camera_bg} !important;
            border: 1px solid {camera_border} !important;
            border-radius: 12px !important;
            overflow: hidden !important;
        }}

        /* Tampilan kamera dan hasil foto */
        [data-testid="stCameraInput"] video,
        [data-testid="stCameraInput"] img,
        [data-testid="stCameraInput"] canvas {{
            display: block !important;
            width: 100% !important;
            height: 300px !important;
            object-fit: cover !important;
            background: {camera_bg} !important;
            border: none !important;
            border-radius: 12px !important;
        }}

        /* Tombol bawaan untuk mengambil foto */
        [data-testid="stCameraInputButton"] {{
            background: {accent_blue} !important;
            color: #FFFFFF !important;
            border: none !important;
            box-shadow: 0 5px 14px rgba(0, 84, 166, 0.25) !important;
        }}

        [data-testid="stCameraInputButton"] p,
        [data-testid="stCameraInputButton"] span,
        [data-testid="stCameraInputButton"] svg {{
            color: #FFFFFF !important;
            -webkit-text-fill-color: #FFFFFF !important;
            fill: #FFFFFF !important;
        }}

        [data-testid="stCameraInputButton"]:hover {{
            background: #005FA3 !important;
        }}

                /* =====================================
           POP-UP LIGHT DAN DARK MODE
           ===================================== */

        [data-testid="stDialog"] [role="dialog"] {{
            background: {bg_card} !important;
            color: {text_main} !important;
            border: 1px solid {border} !important;
            border-radius: 16px !important;
        }}

        [data-testid="stDialog"] h1,
        [data-testid="stDialog"] h2,
        [data-testid="stDialog"] h3,
        [data-testid="stDialog"] p,
        [data-testid="stDialog"] label {{
            color: {text_main} !important;
        }}

        [data-testid="stDialog"]
        [data-testid="stCaptionContainer"] p {{
            color: {text_muted} !important;
        }}

        [data-testid="stDialog"]
        [data-testid="stAlert"] {{
            background: {tab_bg} !important;
            border: 1px solid {border} !important;
        }}

                /* =====================================
           LOGO PERTAMINA RETAIL FOOTER SIDEBAR
           ===================================== */

        /* Menyediakan ruang agar menu tidak tertutup logo */
        section[data-testid="stSidebar"]
        [data-testid="stSidebarContent"] {{
            padding-bottom: 115px !important;
        }}

        .sidebar-footer-logo {{
            position: fixed;
            left: 18px;
            bottom: 16px;
            width: 214px;
            z-index: 999;
        }}

        .sidebar-footer-logo-card {{
            display: flex;
            align-items: center;
            justify-content: center;

            width: 100%;
            height: 72px;
            padding: 7px 10px;
            box-sizing: border-box;

            background: #FFFFFF;
            border: 1px solid rgba(255,255,255,0.22);
            border-radius: 12px;
            overflow: hidden;

            box-shadow:
                0 8px 22px rgba(0,0,0,0.18);
        }}

        .sidebar-footer-logo-card img {{
            display: block;
            width: 195px;
            height: auto;
            max-height: 58px;
            object-fit: contain;
        }}

        /* Pada layar laptop yang pendek, logo ikut alur sidebar */
        @media (max-height: 680px) {{
            .sidebar-footer-logo {{
                position: static;
                width: 214px;
                margin: 2rem auto 0;
            }}
        }}

        </style>
        """,
        unsafe_allow_html=True,
    )


def render_sidebar_brand():
    st.sidebar.markdown(
        """
        <div class="brand-lockup">
            <div class="brand-name">PERTAMINA RETAIL</div>
            <div class="brand-subtitle">SPBU KSO Monitoring & Recommendation</div>
            <div class="brand-stripe">
                <span class="blue"></span>
                <span class="red"></span>
                <span class="green"></span>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

# =========================================================
# LOGO PERTAMINA RETAIL DI FOOTER SIDEBAR
# =========================================================

BASE_DIR = Path(__file__).resolve().parent

LOGO_PERTAMINA_PATH = (
    BASE_DIR
    / "assets"
    / "pertare.png"
)


def render_sidebar_footer_logo():
    """Menampilkan logo Pertamina Retail di bagian bawah sidebar."""

    if not LOGO_PERTAMINA_PATH.is_file():
        st.sidebar.error(
            "Logo Pertamina Retail belum ditemukan.\n\n"
            f"Lokasi yang dicari:\n{LOGO_PERTAMINA_PATH}"
        )
        return

    logo_base64 = base64.b64encode(
        LOGO_PERTAMINA_PATH.read_bytes()
    ).decode("utf-8")

    logo_html = (
        '<div class="sidebar-footer-logo">'
        '<div class="sidebar-footer-logo-card">'
        f'<img src="data:image/png;base64,{logo_base64}" '
        'alt="Pertamina Retail">'
        '</div>'
        '</div>'
    )

    with st.sidebar:
        st.html(logo_html)

def render_hero():
    st.markdown(
        """
        <div class="pertamina-hero">
            <div class="hero-kicker">Pertamina Retail · Kerja Sama Operasional</div>
            <div class="hero-title">Dashboard Rekomendasi Pendampingan SPBU KSO</div>
            <p class="hero-subtitle">
                Satu pintu untuk mengisi evaluasi, memantau kinerja, dan rekomendasi
                pendampingan SPBU secara cepat dan terintegrasi.
            </p>
            <div class="hero-stripe">
                <span class="blue"></span>
                <span class="red"></span>
                <span class="green"></span>
                <span class="yellow"></span>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def style_plotly(fig, mode="light"):
    """Menyamakan tampilan grafik dengan tema aplikasi."""
    if mode == "light":
        card_bg = "#FFFFFF"
        text_color = "#182230"
        grid_color = "#E5EAF0"
    else:
        card_bg = "#111C2E"
        text_color = "#F7FAFC"
        grid_color = "#29394E"

    fig.update_layout(
        paper_bgcolor=card_bg,
        plot_bgcolor=card_bg,
        font=dict(color=text_color),
        title_font=dict(color=text_color, size=17),
        legend_title_font=dict(color=text_color),
        margin=dict(l=20, r=20, t=60, b=20),
    )
    fig.update_xaxes(gridcolor=grid_color, zerolinecolor=grid_color)
    fig.update_yaxes(gridcolor=grid_color, zerolinecolor=grid_color)
    return fig

DB_PATH = "database_spbu.db"

PRODUCTS = {
    "bio_solar": "Bio Solar",
    "pertalite": "Pertalite",
    "pertamax": "Pertamax",
    "pertamax_turbo": "Pertamax Turbo",
    "pertamax_green": "Pertamax Green",
    "pertamina_dex": "Pertamina Dex",
}

RATING_4 = [
    "Sangat Baik", 
    "Baik", 
    "Kurang", 
    "Sangat Kurang"
]

KEPUASAN = [
    "Sangat Puas", 
    "Puas", 
    "Tidak Puas", 
    "Sangat Tidak Puas"
]

def get_option_index(options, saved_value):
    """
    Mengambil posisi nilai lama dalam daftar pilihan.
    Dipakai agar penilaian yang sudah tersimpan
    muncul kembali ketika data dibuka.
    """

    if saved_value is None or pd.isna(saved_value):
        return 0

    saved_value = str(saved_value).strip()

    try:
        return options.index(saved_value)

    except ValueError:
        return 0
    
# =========================================================
# FUNGSI BANTUAN ANALISIS DATA
# =========================================================

BULAN_INDONESIA = {
    "januari": "january",
    "jan": "jan",

    "februari": "february",
    "feb": "feb",

    "maret": "march",
    "mar": "mar",

    "april": "april",
    "apr": "apr",

    "mei": "may",

    "juni": "june",
    "jun": "jun",

    "juli": "july",
    "jul": "jul",

    "agustus": "august",
    "agu": "aug",

    "september": "september",
    "sep": "sep",

    "oktober": "october",
    "okt": "oct",

    "november": "november",
    "nov": "nov",

    "desember": "december",
    "des": "dec",
}


def parse_periode(value):
    """
    Mengubah tulisan periode menjadi format tanggal.

    Contoh yang dapat dibaca:
    - 2026-06
    - 06/2026
    - 2026/06
    - Juni 2026
    - 30 Juni 2026
    - 30/06/2026
    """

    if value is None:
        return pd.NaT

    try:
        if pd.isna(value):
            return pd.NaT
    except (TypeError, ValueError):
        pass

    text = str(value).strip().lower()

    if not text:
        return pd.NaT

    # Mengubah nama bulan Indonesia
    # menjadi nama bulan Inggris
    for bulan_indonesia, bulan_inggris in sorted(
        BULAN_INDONESIA.items(),
        key=lambda item: len(item[0]),
        reverse=True
    ):
        text = text.replace(
            bulan_indonesia,
            bulan_inggris
        )

    possible_formats = [
        "%Y-%m",
        "%m/%Y",
        "%Y/%m",
        "%B %Y",
        "%b %Y",
        "%d %B %Y",
        "%d %b %Y",
        "%Y-%m-%d",
        "%d/%m/%Y",
        "%d-%m-%Y",
    ]

    for format_string in possible_formats:
        parsed_value = pd.to_datetime(
            text,
            format=format_string,
            errors="coerce"
        )

        if pd.notna(parsed_value):
            return parsed_value

    # Percobaan terakhir untuk format lain
    return pd.to_datetime(
        text,
        errors="coerce",
        dayfirst=True
    )


def calculate_iqr_bounds(series):
    """
    Menghitung batas bawah dan batas atas
    metode Interquartile Range atau IQR.
    """

    numeric_series = pd.to_numeric(
        series,
        errors="coerce"
    ).dropna()

    # Minimal empat observasi agar analisis
    # tidak terlalu dipaksakan
    if len(numeric_series) < 4:
        return None

    q1 = numeric_series.quantile(0.25)
    q3 = numeric_series.quantile(0.75)

    iqr = q3 - q1

    lower_bound = q1 - (1.5 * iqr)
    upper_bound = q3 + (1.5 * iqr)

    return {
        "q1": q1,
        "q3": q3,
        "iqr": iqr,
        "lower_bound": lower_bound,
        "upper_bound": upper_bound,
    }


def calculate_percent_change(
    current_value,
    previous_value
):
    """
    Menghitung persentase perubahan
    dibanding periode sebelumnya.
    """

    if (
        pd.isna(current_value)
        or pd.isna(previous_value)
        or previous_value == 0
    ):
        return None

    return (
        (
            current_value
            - previous_value
        )
        / previous_value
        * 100
    )

UPLOAD_FOLDER = Path("uploads")

UPLOAD_FOLDER.mkdir(
    parents=True, 
    exist_ok=True
    )

# =========================================================
# PENYIMPANAN FILE UPLOAD
# =========================================================

def save_uploaded_files(uploaded_files):
    """Menyimpan file unggahan dan mengembalikan daftar lokasi file."""
    saved_paths = []

    if not uploaded_files:
        return saved_paths

    for uploaded_file in uploaded_files:
        extension = Path(uploaded_file.name).suffix.lower()

        # Nama acak supaya file dengan nama sama tidak saling menimpa
        safe_filename = f"{uuid4().hex}{extension}"
        file_path = UPLOAD_FOLDER / safe_filename

        with open(file_path, "wb") as output_file:
            output_file.write(uploaded_file.getbuffer())

        saved_paths.append(
            {
                "nama_asli": uploaded_file.name,
                "lokasi": str(file_path),
                "tipe": uploaded_file.type,
            }
        )

    return saved_paths


# =========================================================
# DATABASE
# =========================================================

def init_db():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS submissions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            created_at TEXT,
            role_pengisi TEXT,
            nama_pengisi TEXT,

            no_spbu TEXT,
            alamat TEXT,
            periode TEXT,

            sales_all REAL,
            sales_bio_solar REAL,
            sales_pertalite REAL,
            sales_pertamax REAL,
            sales_pertamax_turbo REAL,
            sales_pertamax_green REAL,
            sales_pertamina_dex REAL,
            saran_sales TEXT,

            losses_total REAL,
            discharge_losses REAL,
            working_losses REAL,
            loss_bio_solar REAL,
            loss_pertalite REAL,
            loss_pertamax REAL,
            loss_pertamax_turbo REAL,
            loss_pertamax_green REAL,
            loss_pertamina_dex REAL,
            saran_losses TEXT,

            total_score TEXT,
            tipe_audit TEXT,
            hasil_audit TEXT,
            tanggal_audit TEXT,
            komentar_auditor TEXT,
            saran_pway TEXT,

            rating_sop TEXT,
            saran_sop TEXT,
            saran_sdm TEXT,
            saran_teknis TEXT,

            rating_oe TEXT,
            rating_se TEXT,
            rating_hsse TEXT,
            rating_kepuasan_spbu TEXT,
            saran_mitra_ke_spbu TEXT,

            rating_abh TEXT,
            rating_bur TEXT,
            rating_admin_tac TEXT,
            rating_kepuasan_mitra TEXT,
            saran_spbu_ke_mitra TEXT,

            lampiran TEXT
        )
        """
    )

    existing_columns = {
        row[1].lower()
        for row in cursor.execute(
            "PRAGMA table_info(submissions)"
        ).fetchall()
    }

    migration_columns = {
        # Kolom lama yang harus tetap tersedia
        "rating_sop": "TEXT",
        "saran_sop": "TEXT",
        "saran_sdm": "TEXT",
        "saran_teknis": "TEXT",

        # Penilaian Mitra kepada SPBU
        "rating_oe": "TEXT",
        "rating_se": "TEXT",
        "rating_hsse": "TEXT",
        "rating_kepuasan_spbu": "TEXT",
        "saran_mitra_ke_spbu": "TEXT",

        # Penilaian SPBU kepada Mitra
        "rating_abh": "TEXT",
        "rating_bur": "TEXT",
        "rating_admin_tac": "TEXT",
        "rating_kepuasan_mitra": "TEXT",
        "saran_spbu_ke_mitra": "TEXT",

        # Lampiran tetap dipertahankan
        "lampiran": "TEXT",
    }

    for column_name, column_type in migration_columns.items():
        if column_name.lower() not in existing_columns:
            cursor.execute(
                f"ALTER TABLE submissions "
                f"ADD COLUMN {column_name} {column_type}"
            )

    conn.commit()
    conn.close()

def insert_data(data):
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    columns = ", ".join(data.keys())
    placeholders = ", ".join(["?"] * len(data))
    values = list(data.values())

    cursor.execute(
        f"INSERT INTO submissions ({columns}) VALUES ({placeholders})",
        values
    )

    conn.commit()
    conn.close()

def update_penilaian_spbu(
    submission_id,
    rating_abh,
    rating_bur,
    rating_admin_tac,
    rating_kepuasan_mitra,
    saran_spbu_ke_mitra
):
    """
    Menambahkan penilaian dari SPBU
    ke data rekomendasi yang sudah tersimpan.
    """

    conn = sqlite3.connect(DB_PATH)

    try:
        cursor = conn.cursor()

        cursor.execute(
            """
            UPDATE submissions
            SET
                rating_abh = ?,
                rating_bur = ?,
                rating_admin_tac = ?,
                rating_kepuasan_mitra = ?,
                saran_spbu_ke_mitra = ?
            WHERE id = ?
            """,
            (
                rating_abh,
                rating_bur,
                rating_admin_tac,
                rating_kepuasan_mitra,
                saran_spbu_ke_mitra,
                submission_id
            )
        )

        if cursor.rowcount == 0:
            raise ValueError(
                "Data rekomendasi tidak ditemukan."
            )

        conn.commit()

    except Exception:
        conn.rollback()
        raise

    finally:
        conn.close()

def load_data():
    conn = sqlite3.connect(DB_PATH)
    df = pd.read_sql_query("SELECT * FROM submissions ORDER BY id DESC", conn)
    conn.close()
    return df

# =========================================================
# DATABASE DRAFT
# =========================================================

FORM_DEFAULTS = {
    "role_pengisi": "Pertare/Admin",
    "nama_pengisi": "",
    "no_spbu": "",
    "alamat": "",
    "periode": "",

    "sales_all": 0.0,
    "sales_bio_solar": 0.0,
    "sales_pertalite": 0.0,
    "sales_pertamax": 0.0,
    "sales_pertamax_turbo": 0.0,
    "sales_pertamax_green": 0.0,
    "sales_pertamina_dex": 0.0,
    "saran_sales": "",

    "losses_total": 0.0,
    "discharge_losses": 0.0,
    "working_losses": 0.0,
    "loss_bio_solar": 0.0,
    "loss_pertalite": 0.0,
    "loss_pertamax": 0.0,
    "loss_pertamax_turbo": 0.0,
    "loss_pertamax_green": 0.0,
    "loss_pertamina_dex": 0.0,
    "saran_losses": "",

    "total_score": "",
    "tipe_audit": "",
    "hasil_audit": "",
    "tanggal_audit": date.today(),
    "komentar_auditor": "",
    "saran_pway": "",

    "rating_sop" : "Sangat Baik",
    "saran_sop" : "",
    "saran_sdm" : "",
    "saran_teknis" : "",

    # Penilaian Mitra kepada SPBU
    "rating_oe" : "Sangat Baik",
    "rating_se" : "Sangat Baik",
    "rating_hsse" : "Sangat Baik",
    "rating_kepuasan_spbu" : "Sangat Puas",
    "saran_mitra_ke_spbu" : "",

    # Penilaian SPBU kepada Mitra
    "rating_abh": "",
    "rating_bur": "",
    "rating_admin_tac": "",
    "rating_kepuasan_mitra": "",
    "saran_spbu_ke_mitra": ""

}


def init_draft_db():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS drafts (
            draft_code TEXT PRIMARY KEY,
            saved_at TEXT,
            data_json TEXT
        )
        """
    )

    conn.commit()
    conn.close()


def generate_draft_code():
    return f"DRF-{uuid4().hex[:8].upper()}"


def save_draft(data, draft_code=None):
    if not draft_code:
        draft_code = generate_draft_code()

    # date tidak bisa langsung disimpan sebagai JSON
    data_to_save = dict(data)

    if isinstance(data_to_save.get("tanggal_audit"), date):
        data_to_save["tanggal_audit"] = (
            data_to_save["tanggal_audit"].isoformat()
        )

    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    cursor.execute(
        """
        INSERT INTO drafts (
            draft_code,
            saved_at,
            data_json
        )
        VALUES (?, ?, ?)

        ON CONFLICT(draft_code)
        DO UPDATE SET
            saved_at = excluded.saved_at,
            data_json = excluded.data_json
        """,
        (
            draft_code,
            datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            json.dumps(data_to_save)
        )
    )

    conn.commit()
    conn.close()

    return draft_code


def load_draft(draft_code):
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    cursor.execute(
        """
        SELECT data_json
        FROM drafts
        WHERE UPPER(draft_code) = UPPER(?)
        """,
        (draft_code.strip(),)
    )

    result = cursor.fetchone()
    conn.close()

    if not result:
        return None

    data = json.loads(result[0])

    if data.get("tanggal_audit"):
        try:
            data["tanggal_audit"] = datetime.strptime(
                data["tanggal_audit"],
                "%Y-%m-%d"
            ).date()
        except ValueError:
            data["tanggal_audit"] = date.today()

    return data


def delete_draft(draft_code):
    if not draft_code:
        return

    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    cursor.execute(
        "DELETE FROM drafts WHERE draft_code = ?",
        (draft_code,)
    )

    conn.commit()
    conn.close()


def count_drafts():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    cursor.execute("SELECT COUNT(*) FROM drafts")
    result = cursor.fetchone()[0]

    conn.close()
    return result


def ensure_form_state():
    for key, default_value in FORM_DEFAULTS.items():
        if key not in st.session_state:
            st.session_state[key] = default_value


def load_draft_to_form(data, draft_code):
    for key, default_value in FORM_DEFAULTS.items():
        st.session_state[key] = data.get(key, default_value)

    st.session_state["editing_draft_code"] = draft_code


def clear_form_state():
    for key in FORM_DEFAULTS:
        st.session_state.pop(key, None)

    # Menghapus seluruh foto kamera dari session
    for camera_id in st.session_state.get(
        "camera_ids",
        []
    ):
        st.session_state.pop(
            f"foto_camera_{camera_id}",
            None
        )

    # Menghapus file uploader
    st.session_state.pop("lampiran", None)

    # Mengembalikan kamera menjadi satu slot
    st.session_state["camera_ids"] = [0]
    st.session_state["next_camera_id"] = 1

    st.session_state.pop(
        "editing_draft_code",
        None
    )

def tambah_kamera():
    """Menambah satu slot kamera baru."""
    camera_ids = list(
        st.session_state.get("camera_ids", [0])
    )

    next_id = st.session_state.get(
        "next_camera_id",
        1
    )

    camera_ids.append(next_id)

    st.session_state["camera_ids"] = camera_ids
    st.session_state["next_camera_id"] = next_id + 1

def hapus_kamera(camera_id):
    """Menghapus satu slot kamera beserta fotonya."""
    camera_ids = list(
        st.session_state.get("camera_ids", [0])
    )

    if camera_id in camera_ids:
        camera_ids.remove(camera_id)

    # Hapus isi foto pada kamera tersebut
    st.session_state.pop(
        f"foto_camera_{camera_id}",
        None
    )

    # Minimal tetap menyediakan satu slot kamera
    if not camera_ids:
        next_id = st.session_state.get(
            "next_camera_id",
            1
        )

        camera_ids = [next_id]

        st.session_state["next_camera_id"] = (
            next_id + 1
        )

    st.session_state["camera_ids"] = camera_ids

def collect_form_data():
    return {
        "role_pengisi": st.session_state["role_pengisi"],
        "nama_pengisi": st.session_state["nama_pengisi"],
        "no_spbu": st.session_state["no_spbu"],
        "alamat": st.session_state["alamat"],
        "periode": st.session_state["periode"],

        "sales_all": st.session_state["sales_all"],
        "sales_bio_solar": st.session_state["sales_bio_solar"],
        "sales_pertalite": st.session_state["sales_pertalite"],
        "sales_pertamax": st.session_state["sales_pertamax"],
        "sales_pertamax_turbo":
            st.session_state["sales_pertamax_turbo"],
        "sales_pertamax_green":
            st.session_state["sales_pertamax_green"],
        "sales_pertamina_dex":
            st.session_state["sales_pertamina_dex"],
        "saran_sales": st.session_state["saran_sales"],

        "losses_total": st.session_state["losses_total"],
        "discharge_losses": st.session_state["discharge_losses"],
        "working_losses": st.session_state["working_losses"],
        "loss_bio_solar": st.session_state["loss_bio_solar"],
        "loss_pertalite": st.session_state["loss_pertalite"],
        "loss_pertamax": st.session_state["loss_pertamax"],
        "loss_pertamax_turbo":
            st.session_state["loss_pertamax_turbo"],
        "loss_pertamax_green":
            st.session_state["loss_pertamax_green"],
        "loss_pertamina_dex":
            st.session_state["loss_pertamina_dex"],
        "saran_losses": st.session_state["saran_losses"],

        "total_score": st.session_state["total_score"],
        "tipe_audit": st.session_state["tipe_audit"],
        "hasil_audit": st.session_state["hasil_audit"],
        "tanggal_audit": st.session_state["tanggal_audit"],
        "komentar_auditor":
            st.session_state["komentar_auditor"],
        "saran_pway": st.session_state["saran_pway"],

        "rating_sop": st.session_state["rating_sop"],
        "saran_sop": st.session_state["saran_sop"],
        "saran_sdm": st.session_state["saran_sdm"],
        "saran_teknis": st.session_state["saran_teknis"],

        # Penilaian Mitra kepada SPBU
        "rating_oe":
            st.session_state["rating_oe"],
        "rating_se":
            st.session_state["rating_se"],
        "rating_hsse":
            st.session_state["rating_hsse"],
        "rating_kepuasan_spbu":
            st.session_state["rating_kepuasan_spbu"],
        "saran_mitra_ke_spbu":
            st.session_state["saran_mitra_ke_spbu"],

        # Penilaian SPBU kepada Mitra
        "rating_abh": "",
        "rating_bur": "",
        "rating_admin_tac": "",
        "rating_kepuasan_mitra": "",
        "saran_spbu_ke_mitra": ""
    }

def reset_data():
    """
    Menghapus:
    1. Seluruh data final
    2. Seluruh draft
    3. Urutan ID submissions
    4. Seluruh file lampiran di folder uploads
    """

    conn = sqlite3.connect(DB_PATH)

    try:
        # Hapus seluruh data final
        conn.execute(
            "DELETE FROM submissions"
        )

        # Hapus seluruh draft
        conn.execute(
            "DELETE FROM drafts"
        )

        # Mengulang nomor ID submissions dari awal
        conn.execute(
            """
            DELETE FROM sqlite_sequence
            WHERE name = ?
            """,
            ("submissions",)
        )

        conn.commit()

    except Exception:
        conn.rollback()
        raise

    finally:
        conn.close()

    # Hapus seluruh file lampiran
    if UPLOAD_FOLDER.exists():
        for file_path in UPLOAD_FOLDER.iterdir():
            if file_path.is_file():
                try:
                    file_path.unlink()

                except FileNotFoundError:
                    pass

                except PermissionError as error:
                    raise RuntimeError(
                        f"File '{file_path.name}' tidak dapat "
                        "dihapus karena sedang digunakan."
                    ) from error


# =========================================================
# PDF HELPER
# =========================================================

def safe_text(value):
    if value is None:
        return ""
    if pd.isna(value):
        return ""
    return str(value)


def wrap_text(text, font_name, font_size, max_width):
    text = safe_text(text)
    paragraphs = text.split("\n")
    lines = []

    for paragraph in paragraphs:
        words = paragraph.split()
        if not words:
            lines.append("")
            continue

        line = ""
        for word in words:
            test_line = f"{line} {word}".strip()
            if stringWidth(test_line, font_name, font_size) <= max_width:
                line = test_line
            else:
                lines.append(line)
                line = word

        if line:
            lines.append(line)

    return lines


def draw_header(c, y, title, color="#F7C600"):
    width, _ = A4
    margin = 30
    c.setFillColor(colors.HexColor(color))
    c.rect(margin, y - 18, width - 2 * margin, 18, fill=1, stroke=0)
    c.setFillColor(colors.black)
    c.setFont("Helvetica-Bold", 10)
    c.drawCentredString(width / 2, y - 13, title)
    return y - 28


def draw_label_value(c, x, y, label, value, value_color=colors.black):
    c.setFont("Helvetica-Bold", 9)
    c.setFillColor(colors.black)
    c.drawString(x, y, label)

    c.setFont("Helvetica", 9)
    c.drawString(x + 130, y, ":")

    c.setFillColor(value_color)
    c.drawString(x + 140, y, safe_text(value))
    c.setFillColor(colors.black)


def draw_textbox(c, x, y_top, width, height, text, font_size=9):
    c.setStrokeColor(colors.black)
    c.rect(x, y_top - height, width, height, fill=0, stroke=1)

    c.setFont("Helvetica", font_size)
    c.setFillColor(colors.black)

    lines = wrap_text(text, "Helvetica", font_size, width - 10)
    line_height = font_size + 4
    max_lines = int((height - 10) / line_height)

    y = y_top - 15
    for i, line in enumerate(lines[:max_lines]):
        c.drawString(x + 5, y, line)
        y -= line_height

    if len(lines) > max_lines:
        c.drawString(x + 5, y + line_height, "...")


def draw_rating_row(c, x, y, label, options, selected, horizontal=False):
    c.setFont("Helvetica-Bold", 9)
    c.drawString(x, y, label)
    c.drawString(x + 150, y, ":")

    selected = safe_text(selected).lower()

    if horizontal:
        start_x = x + 165
        box_w = 70
        box_h = 25

        for i, opt in enumerate(options):
            bx = start_x + i * box_w
            c.rect(bx, y - 18, box_w, box_h, fill=0, stroke=1)
            c.setFont("Helvetica-Bold", 8)
            c.drawString(bx + 4, y - 2, opt)

            if opt.lower() == selected:
                c.setFillColor(colors.red)
                c.setFont("Helvetica-Bold", 12)
                c.drawCentredString(bx + box_w - 12, y - 5, "V")
                c.setFillColor(colors.black)
    else:
        start_x = x + 165
        box_w = 90
        box_h = 17

        for i, opt in enumerate(options):
            row = i % 2
            col = i // 2
            bx = start_x + col * 170
            by = y - row * box_h

            c.rect(bx, by - box_h + 3, box_w, box_h, fill=0, stroke=1)
            c.rect(bx + box_w, by - box_h + 3, 50, box_h, fill=0, stroke=1)

            c.setFont("Helvetica-Bold", 8)
            c.drawString(bx + 4, by - 9, opt)

            if opt.lower() == selected:
                c.setFillColor(colors.red)
                c.setFont("Helvetica-Bold", 12)
                c.drawCentredString(bx + box_w + 25, by - 10, "V")
                c.setFillColor(colors.black)

def parse_lampiran(value):
    """Mengubah data lampiran dari JSON menjadi list."""

    if value is None:
        return []

    try:
        if pd.isna(value):
            return []
    except (TypeError, ValueError):
        pass

    if isinstance(value, list):
        return value

    if isinstance(value, str):
        value = value.strip()

        if not value:
            return []

        try:
            result = json.loads(value)

            if isinstance(result, list):
                return result

        except (json.JSONDecodeError, TypeError):
            return []

    return []

def draw_attachment_pages(
    c,
    row,
    page_width,
    page_height,
    margin
):
    """
    Menampilkan maksimal 4 gambar dalam satu halaman
    dengan susunan 2 kolom x 2 baris.
    """

    attachments = parse_lampiran(
        row.get("lampiran", "")
    )

    if not attachments:
        return

    image_files = []
    non_image_files = []

    # =========================================
    # KELOMPOKKAN GAMBAR DAN DOKUMEN
    # =========================================
    for attachment in attachments:
        original_name = attachment.get(
            "nama_asli",
            "Lampiran"
        )

        location = attachment.get(
            "lokasi",
            ""
        )

        mime_type = attachment.get(
            "tipe",
            ""
        )

        if not location:
            non_image_files.append(
                {
                    "nama": original_name,
                    "status": "Lokasi file tidak tersedia"
                }
            )
            continue

        file_path = Path(location)

        # Mengarahkan path relatif dari folder script
        if not file_path.is_absolute():
            file_path = BASE_DIR / file_path

        extension = file_path.suffix.lower()

        is_image = (
            mime_type.startswith("image/")
            or extension in {".jpg", ".jpeg", ".png"}
        )

        if is_image and file_path.is_file():
            image_files.append(
                {
                    "nama": original_name,
                    "path": file_path
                }
            )
        else:
            status = (
                "File tersedia"
                if file_path.is_file()
                else "File tidak ditemukan"
            )

            non_image_files.append(
                {
                    "nama": original_name,
                    "status": status
                }
            )

    # =========================================
    # TAMPILKAN GAMBAR: 4 GAMBAR PER HALAMAN
    # =========================================
    images_per_page = 4

    for page_start in range(
        0,
        len(image_files),
        images_per_page
    ):
        c.showPage()

        y = page_height - 35

        y = draw_header(
            c,
            y,
            "LAMPIRAN DOKUMENTASI",
            color="#0054A6"
        )

        page_images = image_files[
            page_start:page_start + images_per_page
        ]

        # Pengaturan grid 2 kolom x 2 baris
        columns = 2
        rows = 2
        horizontal_gap = 16
        vertical_gap = 22

        available_width = (
            page_width
            - (2 * margin)
            - horizontal_gap
        )

        available_height = y - 35

        cell_width = available_width / columns

        cell_height = (
            available_height - vertical_gap
        ) / rows

        for index, attachment in enumerate(page_images):
            row_index = index // columns
            column_index = index % columns

            cell_x = (
                margin
                + column_index
                * (cell_width + horizontal_gap)
            )

            cell_top = (
                y
                - row_index
                * (cell_height + vertical_gap)
            )

            # Nomor dan nama file
            attachment_number = page_start + index + 1

            c.setFont("Helvetica-Bold", 8)

            file_label = (
                f"{attachment_number}. "
                f"{attachment['nama']}"
            )

            # Memotong nama yang terlalu panjang
            if len(file_label) > 40:
                file_label = file_label[:37] + "..."

            c.drawString(
                cell_x,
                cell_top,
                file_label
            )

            image_box_top = cell_top - 14
            image_box_height = cell_height - 20

            # Bingkai gambar
            c.setStrokeColor(
                colors.HexColor("#D9E2EC")
            )

            c.rect(
                cell_x,
                image_box_top - image_box_height,
                cell_width,
                image_box_height,
                fill=0,
                stroke=1
            )

            try:
                image = ImageReader(
                    str(attachment["path"])
                )

                image_width, image_height = (
                    image.getSize()
                )

                # Ruang kosong di dalam bingkai
                padding = 6

                maximum_width = (
                    cell_width - (2 * padding)
                )

                maximum_height = (
                    image_box_height - (2 * padding)
                )

                # Mempertahankan proporsi gambar
                scale = min(
                    maximum_width / image_width,
                    maximum_height / image_height
                )

                draw_width = image_width * scale
                draw_height = image_height * scale

                # Posisi gambar dibuat di tengah
                image_x = (
                    cell_x
                    + (cell_width - draw_width) / 2
                )

                image_y = (
                    image_box_top
                    - image_box_height
                    + (
                        image_box_height
                        - draw_height
                    ) / 2
                )

                c.drawImage(
                    image,
                    image_x,
                    image_y,
                    width=draw_width,
                    height=draw_height,
                    preserveAspectRatio=True,
                    mask="auto"
                )

            except Exception:
                c.setFont("Helvetica", 8)
                c.setFillColor(colors.red)

                c.drawCentredString(
                    cell_x + (cell_width / 2),
                    image_box_top
                    - (image_box_height / 2),
                    "Gambar tidak dapat ditampilkan"
                )

                c.setFillColor(colors.black)

    # =========================================
    # DAFTAR FILE SELAIN GAMBAR
    # =========================================
    if non_image_files:
        c.showPage()

        y = page_height - 35

        y = draw_header(
            c,
            y,
            "DAFTAR LAMPIRAN DOKUMEN",
            color="#0054A6"
        )

        c.setFont("Helvetica", 9)

        for number, attachment in enumerate(
            non_image_files,
            start=1
        ):
            if y < 60:
                c.showPage()

                y = page_height - 35

                y = draw_header(
                    c,
                    y,
                    "DAFTAR LAMPIRAN DOKUMEN",
                    color="#0054A6"
                )

                c.setFont("Helvetica", 9)

            c.drawString(
                margin,
                y,
                f"{number}. {attachment['nama']}"
            )

            c.drawString(
                margin + 330,
                y,
                attachment["status"]
            )

            y -= 18
            
def generate_pdf(row):
    buffer = BytesIO()
    c = canvas.Canvas(buffer, pagesize=A4)

    width, height = A4
    margin = 30

    # =====================================================
    # PAGE 1
    # =====================================================
    y = height - 35

    c.setFont("Helvetica-Bold", 11)
    c.drawCentredString(width / 2, y, "FORM REKOMENDASI SPBU KERJA SAMA OPERASIONAL (KSO)")
    y -= 14
    c.drawCentredString(width / 2, y, "PT PERTAMINA RETAIL")
    y -= 30

    draw_label_value(c, margin, y, "SPBU", row.get("no_spbu", ""))
    y -= 16
    draw_label_value(c, margin, y, "ALAMAT", row.get("alamat", ""))
    y -= 16
    draw_label_value(c, margin, y, "PERIODE", row.get("periode", ""))
    y -= 28

    y = draw_header(c, y, "SALES SPBU")

    draw_label_value(c, margin, y, "SALES PER DAY ALL PRODUCT", f"{row.get('sales_all', 0)} KL/DAY")
    y -= 22

    c.setFont("Helvetica-Bold", 9)
    c.drawString(margin, y, "SALES PER PRODUCT")
    y -= 15

    for key, label in PRODUCTS.items():
        value = row.get(f"sales_{key}", 0)
        draw_label_value(c, margin + 20, y, label.upper(), f"{value} KL/DAY")
        y -= 14

    y -= 5
    c.setFont("Helvetica-Bold", 9)
    c.drawString(margin, y, "SARAN PENDAMPINGAN")
    draw_textbox(c, margin + 165, y + 10, 370, 90, row.get("saran_sales", ""))
    y -= 110

    y = draw_header(c, y, "LOSSES SPBU")

    draw_label_value(c, margin, y, "LOSSES SPBU", f"{row.get('losses_total', 0)}%")
    y -= 16
    draw_label_value(c, margin, y, "DISCHARGE LOSSES", f"{row.get('discharge_losses', 0)}%")
    y -= 16
    draw_label_value(c, margin, y, "WORKING LOSSES", f"{row.get('working_losses', 0)}%")
    y -= 22

    c.setFont("Helvetica-Bold", 9)
    c.drawString(margin, y, "LOSSES PER PRODUCT")
    y -= 15

    for key, label in PRODUCTS.items():
        value = row.get(f"loss_{key}", 0)
        draw_label_value(c, margin + 20, y, label.upper(), f"{value}%")
        y -= 14

    y -= 5
    c.setFont("Helvetica-Bold", 9)
    c.drawString(margin, y, "SARAN PENDAMPINGAN")
    draw_textbox(c, margin + 165, y + 10, 370, 90, row.get("saran_losses", ""))

    c.showPage()

    # =====================================================
    # PAGE 2
    # =====================================================
    y = height - 35

    y = draw_header(c, y, "PERTAMINA WAY")

    draw_label_value(c, margin, y, "TOTAL SCORE (TS)", row.get("total_score", ""), colors.red)
    y -= 16
    draw_label_value(c, margin, y, "TIPE AUDIT", row.get("tipe_audit", ""), colors.red)
    y -= 16
    draw_label_value(c, margin, y, "HASIL AUDIT", row.get("hasil_audit", ""), colors.red)
    y -= 16
    draw_label_value(c, margin, y, "TANGGAL AUDIT", row.get("tanggal_audit", ""), colors.red)
    y -= 22

    c.setFont("Helvetica-Bold", 9)
    c.drawString(margin, y, "KOMENTAR AUDITOR")
    draw_textbox(c, margin + 165, y + 10, 370, 90, row.get("komentar_auditor", ""))
    y -= 110

    c.setFont("Helvetica-Bold", 9)
    c.drawString(margin, y, "SARAN PENDAMPINGAN")
    draw_textbox(c, margin + 165, y + 10, 370, 90, row.get("saran_pway", ""))
    y -= 115

    y = draw_header(c, y, "STANDAR PELAYANAN OPERATOR SPBU")

    draw_rating_row(
        c,
        margin,
        y,
        "STANDARISASI SOP PELAYANAN",
        RATING_4,
        row.get("rating_sop", "")
    )
    y -= 55

    c.setFont("Helvetica-Bold", 9)
    c.drawString(margin, y, "SARAN PENDAMPINGAN")
    draw_textbox(c, margin + 165, y + 10, 370, 95, row.get("saran_sop", ""))
    y -= 120

    y = draw_header(c, y, "EVALUASI ATAS SDM SPBU")

    c.setFont("Helvetica-Bold", 9)
    c.drawString(margin, y, "SARAN PENDAMPINGAN")
    draw_textbox(c, margin + 165, y + 10, 370, 110, row.get("saran_sdm", ""))
    y -= 135

    c.setFont("Helvetica-Bold", 9)
    c.drawCentredString(width - 130, y, "PARAF")
    c.rect(width - 210, y - 70, 180, 65, fill=0, stroke=1)
    c.line(width - 120, y - 70, width - 120, y - 5)
    c.drawCentredString(width - 165, y - 20, "SPBU")
    c.drawCentredString(width - 75, y - 20, "PERTARE")

    c.showPage()

    # =====================================================
    # PAGE 3
    # PENDAMPINGAN TEKNIS + MITRA MENILAI SPBU
    # =====================================================

    y = height - 35

    y = draw_header(
        c,
        y,
        "EVALUASI ATAS PENDAMPINGAN TEKNIS"
    )

    c.setFont("Helvetica-Bold", 9)
    c.drawString(
        margin,
        y,
        "SARAN PENDAMPINGAN"
    )

    draw_textbox(
        c,
        margin + 165,
        y + 10,
        370,
        130,
        row.get("saran_teknis", "")
    )

    y -= 160

    # -----------------------------------------
    # MITRA MENILAI SPBU
    # -----------------------------------------

    y = draw_header(
        c,
        y,
        "KOLOM DIISI OLEH MITRA",
        color="#00A651"
    )

    draw_rating_row(
        c,
        margin,
        y,
        "OPERATIONAL EXCELLENCE",
        RATING_4,
        row.get("rating_oe", "")
    )

    y -= 50

    draw_rating_row(
        c,
        margin,
        y,
        "SERVICE EXCELLENCE",
        RATING_4,
        row.get("rating_se", "")
    )

    y -= 50

    draw_rating_row(
        c,
        margin,
        y,
        "KEPATUHAN SOP & HSSE",
        RATING_4,
        row.get("rating_hsse", "")
    )

    y -= 55

    draw_rating_row(
        c,
        margin,
        y,
        "PENILAIAN KEPUASAN",
        KEPUASAN,
        row.get(
            "rating_kepuasan_spbu",
            ""
        ),
        horizontal=True
    )

    y -= 55

    c.setFont("Helvetica-Bold", 9)
    c.drawString(
        margin,
        y,
        "SARAN/MASUKAN DARI MITRA"
    )

    c.drawString(
        margin,
        y - 14,
        "UNTUK SPBU"
    )

    draw_textbox(
        c,
        margin + 165,
        y + 10,
        370,
        110,
        row.get(
            "saran_mitra_ke_spbu",
            ""
        )
    )

    # =====================================================
    # PAGE 4
    # SPBU MENILAI MITRA
    # =====================================================

    c.showPage()
    y = height - 35

    y = draw_header(
        c,
        y,
        "KOLOM DIISI OLEH PIHAK SPBU",
        color="#F36F21"
    )

    draw_rating_row(
        c,
        margin,
        y,
        "PENILAIAN KINERJA ABH",
        RATING_4,
        row.get("rating_abh", "")
    )

    y -= 50

    draw_rating_row(
        c,
        margin,
        y,
        "PENILAIAN KINERJA BUR",
        RATING_4,
        row.get("rating_bur", "")
    )

    y -= 50

    draw_rating_row(
        c,
        margin,
        y,
        "PENILAIAN KINERJA ADMIN TAC",
        RATING_4,
        row.get("rating_admin_tac", "")
    )

    y -= 55

    draw_rating_row(
        c,
        margin,
        y,
        "PENILAIAN KEPUASAN",
        KEPUASAN,
        row.get(
            "rating_kepuasan_mitra",
            ""
        ),
        horizontal=True
    )

    y -= 55

    c.setFont("Helvetica-Bold", 9)

    c.drawString(
        margin,
        y,
        "SARAN/MASUKAN DARI SPBU"
    )

    c.drawString(
        margin,
        y - 14,
        "UNTUK MITRA"
    )

    draw_textbox(
        c,
        margin + 165,
        y + 10,
        370,
        115,
        row.get(
            "saran_spbu_ke_mitra",
            ""
        )
    )

    y -= 160

    # -----------------------------------------
    # TANDA TANGAN
    # -----------------------------------------

    c.setFont("Helvetica", 9)

    c.drawString(
        margin + 80,
        y,
        "PERTAMINA RETAIL"
    )

    c.drawString(
        width - 190,
        y,
        f"SPBU {safe_text(row.get('no_spbu', ''))}"
    )

    y -= 100

    c.drawString(
        margin + 40,
        y,
        "(........................)"
    )

    c.drawString(
        margin + 250,
        y,
        "(........................)"
    )

    c.drawString(
        width - 110,
        y,
        "(NAMA)"
    )

    y -= 15

    c.drawString(
        margin + 35,
        y,
        "AREA BUSINESS HEAD"
    )

    c.drawString(
        margin + 225,
        y,
        "BUSINESS UNIT REPRESENTATIVE"
    )

    c.drawString(
        width - 110,
        y,
        "(JABATAN)"
    )

    # =====================================================
    # PAGE LAMPIRAN
    # =====================================================

    draw_attachment_pages(
        c,
        row,
        width,
        height,
        margin
    )

    c.save()
    buffer.seek(0)
    return buffer

# =========================================================
# POP-UP KONFIRMASI RESET DATA
# =========================================================

@st.dialog("Konfirmasi Reset Data")
def show_reset_dialog():
    st.warning(
        "Apakah Anda yakin ingin menghapus seluruh data?"
    )

    st.caption(
        "Seluruh data final, draft, dan file lampiran "
        "akan dihapus. Tindakan ini tidak dapat dibatalkan."
    )

    col_yes, col_no = st.columns(2)

    with col_yes:
        if st.button(
            "Ya, Hapus Semua",
            key="confirm_reset_yes",
            width="stretch"
        ):
            try:
                reset_data()

                st.session_state["reset_success"] = True
                st.rerun()

            except Exception as error:
                st.error(
                    f"Reset data gagal: {error}"
                )

    with col_no:
        if st.button(
            "Tidak",
            key="confirm_reset_no",
            width="stretch"
        ):
            st.rerun()

# =========================================================
# STREAMLIT APP
# =========================================================

st.set_page_config(
    page_title="Dashboard Rekomendasi SPBU KSO",
    page_icon="⛽",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Satu kontrol tema saja agar light/dark tidak saling menimpa.
brand_slot = st.sidebar.empty()
dark_mode = st.sidebar.toggle("Mode gelap", value=False)
mode = "dark" if dark_mode else "light"
apply_custom_theme(mode)

with brand_slot:
    render_sidebar_brand()

init_db()
init_draft_db()
render_hero()

menu = st.sidebar.radio(
    "Menu",
    [
        "Rekomendasi SPBU",
        "Dashboard Rekap",
        "Penilaian SPBU",
        "Generate PDF"
    ]
)

st.sidebar.caption(
    f"📄 Draft tersimpan: {count_drafts()}"
)

render_sidebar_footer_logo()

if st.session_state.pop("reset_success", False):
    st.success("Seluruh data, draft, dan file lampiran"
               " berhasil dihapus.")


# =========================================================
# MENU 1: FORM INPUT
# =========================================================

if st.session_state.pop("clear_form_after_submit", False):
    clear_form_state()

if menu == "Rekomendasi SPBU":
    st.subheader("Form Input Rekomendasi SPBU")

    # =============================================
    # BUKA DRAFT
    # =============================================

    with st.expander("📂 Lanjutkan Draft yang Sudah Disimpan"):
        st.caption(
            "Masukkan kode draft untuk melanjutkan pengisian."
        )

        col_code, col_open = st.columns([4, 1])

        with col_code:
            draft_code_input = st.text_input(
                "Kode Draft",
                placeholder="Contoh: DRF-12AB34CD",
                key="draft_code_input"
            )

        with col_open:
            st.write("")
            st.write("")

            buka_draft = st.button(
                "Buka Draft",
                width="stretch"
            )

        if buka_draft:
            draft_data = load_draft(draft_code_input)

            if draft_data:
                load_draft_to_form(
                    draft_data,
                    draft_code_input.upper()
                )

                st.success(
                    f"Draft {draft_code_input.upper()} "
                    "berhasil dibuka."
                )

                st.rerun()

            else:
                st.error(
                    "Kode draft tidak ditemukan."
                )

    editing_code = st.session_state.get(
        "editing_draft_code"
    )

    if editing_code:
        col_info, col_new = st.columns([4, 1])

        with col_info:
            st.info(
                f"Sedang mengedit draft: **{editing_code}**"
            )

        with col_new:
            if st.button(
                "Form Baru",
                width="stretch"
            ):
                clear_form_state()
                st.rerun()

    ensure_form_state()

    st.session_state.setdefault(
        "camera_ids",
        [0]
    )

    st.session_state.setdefault(
        "next_camera_id",
        1
    )

    # =============================================
    # FORM
    # =============================================

    with st.form("form_rekomendasi_spbu"):
        st.markdown("### A. Identitas Pengisi")

        col1, col2 = st.columns(2)

        with col1:
            st.selectbox(
                "Role Pengisi",
                ["Pertare/Admin", "Konsumen", "Lainnya"],
                key="role_pengisi"
            )

            st.text_input(
                "Nama Pengisi",
                key="nama_pengisi"
            )

        with col2:
            st.text_input(
                "Nomor SPBU",
                key="no_spbu"
            )

            st.text_input(
                "Periode",
                placeholder="Contoh: 23 Juni 2026",
                key="periode"
            )

        st.text_area(
            "Alamat SPBU",
            placeholder="Masukkan Alamat",
            key="alamat"
        )

        tab1, tab2, tab3, tab4, tab5, tab6 = st.tabs(
            [
                "Sales & Losses",
                "Pertamina Way",
                "SOP & SDM",
                "Pendampingan Teknis",
                "Penilaian Mitra",
                "Lampiran"
            ]
        )

        # =========================================
        # TAB 1
        # =========================================

        with tab1:
            st.markdown("### B. Sales SPBU")

            st.number_input(
                "Sales per Day All Product (KL/Day)",
                min_value=0.0,
                step=0.1,
                key="sales_all"
            )

            st.markdown("#### Sales per Product")

            cols = st.columns(3)

            for i, (product_key, label) in enumerate(
                PRODUCTS.items()
            ):
                with cols[i % 3]:
                    st.number_input(
                        f"Sales {label} (KL/Day)",
                        min_value=0.0,
                        step=0.1,
                        key=f"sales_{product_key}"
                    )

            st.text_area(
                "Saran Pendampingan Sales",
                placeholder=(
                    "Deskripsikan Evaluasi Sales, "
                    "Hal yang sudah dilakukan, "
                    "dan Saran Peningkatan Sales."
                ),
                key="saran_sales"
            )

            st.markdown("### C. Losses SPBU")

            col_l1, col_l2, col_l3 = st.columns(3)

            with col_l1:
                st.number_input(
                    "Losses SPBU (%)",
                    step=0.01,
                    key="losses_total"
                )

            with col_l2:
                st.number_input(
                    "Discharge Losses (%)",
                    step=0.01,
                    key="discharge_losses"
                )

            with col_l3:
                st.number_input(
                    "Working Losses (%)",
                    step=0.01,
                    key="working_losses"
                )

            st.markdown("#### Losses per Product")

            cols = st.columns(3)

            for i, (product_key, label) in enumerate(
                PRODUCTS.items()
            ):
                with cols[i % 3]:
                    st.number_input(
                        f"Losses {label} (%)",
                        step=0.01,
                        key=f"loss_{product_key}"
                    )

            st.text_area(
                "Saran Pendampingan Losses",
                placeholder=(
                    "Deskripsikan Evaluasi Losses, "
                    "Hal yang sudah dilakukan, "
                    "dan Saran Penekanan Losses."
                ),
                key="saran_losses"
            )

        # =========================================
        # TAB 2
        # =========================================

        with tab2:
            st.markdown("### D. Pertamina Way")

            colp1, colp2 = st.columns(2)

            with colp1:
                st.text_input(
                    "Total Score (TS)",
                    placeholder="Contoh: 89,80%",
                    key="total_score"
                )

                st.text_input(
                    "Tipe Audit",
                    placeholder="Contoh: DAE",
                    key="tipe_audit"
                )

            with colp2:
                st.text_input(
                    "Hasil Audit",
                    placeholder="Contoh: PASTI PAS GOOD",
                    key="hasil_audit"
                )

                st.date_input(
                    "Tanggal Audit",
                    key="tanggal_audit"
                )

            st.text_area(
                "Komentar Auditor",
                placeholder="Deskripsikan Komentar Auditor",
                key="komentar_auditor"
            )

            st.text_area(
                "Saran Pendampingan Pertamina Way",
                placeholder="Deskripsikan Evaluasi atas Hasil Audit, Hal yang sudah dilakukan, serta Saran Pendampingan untuk Pway",
                key="saran_pway"
            )

        # =========================================
        # TAB 3
        # =========================================

        with tab3:
            st.markdown(
                "### E. Standar Pelayanan Operator SPBU"
            )

            st.selectbox(
                "Standarisasi SOP Pelayanan",
                RATING_4,
                key="rating_sop"
            )

            st.text_area(
                "Saran Pendampingan SOP Pelayanan",
                placeholder="Deskripisikan Evaluasi atas Standar Pelayanan, Hal yang sudah dilakukan, serta Saran Pendampingan untuk SOP Pelayanan",
                key="saran_sop"
            )

            st.markdown(
                "### F. Evaluasi atas SDM SPBU"
            )

            st.text_area(
                "Saran Pendampingan SDM",
                placeholder="Deskripsikan Evaluasi atas SDM Baru, Hal yang sudah dilakukan, serta Evaluasi jika terdapat Performa SDM yang kurang baik",
                key="saran_sdm"
            )

        # =========================================
        # TAB 4
        # =========================================

        with tab4:
            st.markdown(
                "### G. Evaluasi atas Pendampingan Teknis"
            )

            st.text_area(
                "Saran Pendampingan Teknis",
                placeholder="Deskripsikan Kondisi Sarfas SPBU, Hal yang sudah dilakukan, serta Perbaikan untuk Performa/Grading SPBU",
                key="saran_teknis"
            )

        # =========================================
        # TAB 5: MITRA MENILAI SPBU
        # =========================================

        with tab5:
            st.markdown(
                "### H. Kolom ini diisi oleh Mitra"
            )

            col_m1, col_m2, col_m3 = st.columns(3)

            with col_m1:
                st.selectbox(
                    "Penilaian Kinerja Operational Excellence",
                    RATING_4,
                    key="rating_oe"
                )

            with col_m2:
                st.selectbox(
                    "Penilaian Kinerja Service Excellence",
                    RATING_4,
                    key="rating_se"
                )

            with col_m3:
                st.selectbox(
                    "Penilaian Kinerja SOP & HSSE",
                    RATING_4,
                    key="rating_hsse"
                )

            st.selectbox(
                "Penilaian Kepuasan terhadap Kinerja SPBU "
                "Periode Bulan Ini",
                KEPUASAN,
                key="rating_kepuasan_spbu"
            )

            st.text_area(
                "Saran/Masukan dari Mitra untuk SPBU",
                placeholder=(
                    "Tuliskan saran atau masukan dari Mitra "
                    "untuk peningkatan kinerja SPBU."
                ),
                key="saran_mitra_ke_spbu"
            )

        # =========================================
        # TAB 6: SPBU MENILAI MITRA
        # =========================================

        with tab6:
            st.markdown(
                "### I. Lampiran"
            )

            lampiran = st.file_uploader(
                "Upload Dokumen Pendukung",
                type=["jpg", "jpeg", "png", "pdf"],
                accept_multiple_files=True,
                key="lampiran"
            )
            
            if lampiran:
                for file in lampiran:
                    st.write(f"File: {file.name}")

                    if file.type.startswith("image/"):
                        st.image(
                            file,
                            caption=file.name,
                            width=300
                        )
            
            st.markdown("#### Ambil Foto Langsung")

            # Menampung semua foto yang akan disimpan
            foto_kamera_list = []

            for nomor, camera_id in enumerate(
                st.session_state["camera_ids"],
                start=1
            ):
                col_camera, col_delete, col_empty = st.columns(
                    [3, 1, 3]
                )

                with col_camera:
                    foto = st.camera_input(
                        f"Ambil Foto {nomor}",
                        key=f"foto_camera_{camera_id}",
                        width="stretch"
                    )

                    if foto is not None:
                        foto_kamera_list.append(foto)
                
                with col_delete:
                    st.write("")
                    st.write("")

                    st.form_submit_button(
                        f"🗑️ Hapus Foto {nomor}",
                        key=f"hapus_foto_{camera_id}",
                        on_click=hapus_kamera,
                        args=(camera_id,),
                        width="stretch"
                    )

            st.form_submit_button(
                "➕ Tambah Foto Lain",
                key="tambah_foto_lain",
                on_click=tambah_kamera,
                width="content"
            )

        # =========================================
        # TOMBOL
        # =========================================

        col_draft, col_final = st.columns(2)

        with col_draft:
            save_draft_button = st.form_submit_button(
                "💾 Simpan Draft",
                type="secondary",
                width="stretch"
            )

        with col_final:
            submit_final_button = st.form_submit_button(
                "✅ Kirim Final",
                type="primary",
                width="stretch"
            )

        # =========================================
        # SIMPAN DRAFT
        # =========================================

        if save_draft_button:
            data = collect_form_data()

            existing_code = st.session_state.get(
                "editing_draft_code"
            )

            draft_code = save_draft(
                data,
                draft_code=existing_code
            )

            st.session_state[
                "editing_draft_code"
            ] = draft_code

            st.success("Draft berhasil disimpan.")

            st.markdown(
                "**Simpan kode ini untuk melanjutkan nanti:**"
            )

            st.code(draft_code)

        # =========================================
        # KIRIM FINAL
        # =========================================

        if submit_final_button:
            data = collect_form_data()

            required_fields = {
                "Nama Pengisi": data["nama_pengisi"],
                "Nomor SPBU": data["no_spbu"],
                "Periode": data["periode"],
            }

            missing_fields = [
                label
                for label, value in required_fields.items()
                if not str(value).strip()
            ]

            if missing_fields:
                st.error(
                    "Lengkapi terlebih dahulu: "
                    + ", ".join(missing_fields)
                )

            else:
                # Lampiran baru disimpan setelah
                # seluruh kolom wajib terisi
                files_to_save = []

                if lampiran:
                    files_to_save.extend(lampiran)

                files_to_save.extend(
                    foto_kamera_list
                )

                saved_attachments = (
                    save_uploaded_files(
                        files_to_save
                    )
                )

                data["lampiran"] = json.dumps(
                    saved_attachments,
                    ensure_ascii=False
                )

                tanggal_audit = data[
                    "tanggal_audit"
                ]

                if isinstance(
                    tanggal_audit,
                    date
                ):
                    tanggal_audit = (
                        tanggal_audit.strftime(
                            "%d %B %Y"
                        )
                    )

                final_data = dict(data)

                final_data[
                    "tanggal_audit"
                ] = tanggal_audit

                final_data["created_at"] = (
                    datetime.now().strftime(
                        "%Y-%m-%d %H:%M:%S"
                    )
                )

                insert_data(final_data)

                existing_code = (
                    st.session_state.get(
                        "editing_draft_code"
                    )
                )

                if existing_code:
                    delete_draft(
                        existing_code
                    )

                st.session_state[
                    "clear_form_after_submit"
                ] = True

                st.success(
                    "Data final berhasil dikirim."
                )

                st.rerun()


# =========================================================
# MENU 2: DASHBOARD REKAP
# =========================================================

elif menu == "Dashboard Rekap":
    col_title, col_reset = st.columns([5, 1])

    with col_title:
        st.subheader("Dashboard Rekap dan Analisis Data")
        st.caption(
            "Ringkasan deskriptif sales, losses, serta penilaian "
            "Mitra dan pihak SPBU."
        )

    with col_reset:
        st.write("")
        if st.button(
            "🗑️ Reset Data",
            key="open_reset_dialog",
            width="stretch"
        ):
            show_reset_dialog()

    df = load_data()

    if df.empty:
        st.info("Belum ada data yang masuk.")

    else:
        # -------------------------------------------------
        # PERSIAPAN DATA
        # -------------------------------------------------
        numeric_columns = [
            "sales_all",
            "sales_bio_solar",
            "sales_pertalite",
            "sales_pertamax",
            "sales_pertamax_turbo",
            "sales_pertamax_green",
            "sales_pertamina_dex",
            "losses_total",
            "discharge_losses",
            "working_losses",
            "loss_bio_solar",
            "loss_pertalite",
            "loss_pertamax",
            "loss_pertamax_turbo",
            "loss_pertamax_green",
            "loss_pertamina_dex",
        ]

        for column_name in numeric_columns:
            if column_name in df.columns:
                df[column_name] = pd.to_numeric(
                    df[column_name],
                    errors="coerce"
                )

        assessment_columns = [
            "rating_abh",
            "rating_bur",
            "rating_admin_tac",
            "rating_kepuasan_mitra",
        ]

        for column_name in assessment_columns:
            if column_name not in df.columns:
                df[column_name] = ""

        def is_filled(value):
            return (
                pd.notna(value)
                and str(value).strip() != ""
            )

        def assessment_status(row):
            filled_count = sum(
                is_filled(row[column_name])
                for column_name in assessment_columns
            )

            if filled_count == len(assessment_columns):
                return "Sudah Dinilai"

            if filled_count > 0:
                return "Belum Lengkap"

            return "Belum Dinilai"

        df["status_penilaian_spbu"] = df.apply(
            assessment_status,
            axis=1
        )

        # -------------------------------------------------
        # FILTER
        # -------------------------------------------------
        st.markdown("### Filter Data")

        col_filter1, col_filter2, col_filter3 = st.columns(3)

        spbu_options = sorted(
            value
            for value in (
                df["no_spbu"]
                .fillna("")
                .astype(str)
                .str.strip()
                .unique()
            )
            if value
        )

        periode_options = sorted(
            value
            for value in (
                df["periode"]
                .fillna("")
                .astype(str)
                .str.strip()
                .unique()
            )
            if value
        )

        with col_filter1:
            selected_spbu = st.multiselect(
                "Nomor SPBU",
                options=spbu_options,
                placeholder="Semua SPBU",
                key="filter_dashboard_spbu"
            )

        with col_filter2:
            selected_periode = st.multiselect(
                "Periode",
                options=periode_options,
                placeholder="Semua periode",
                key="filter_dashboard_periode"
            )

        with col_filter3:
            selected_status = st.multiselect(
                "Status Penilaian SPBU",
                options=[
                    "Sudah Dinilai",
                    "Belum Lengkap",
                    "Belum Dinilai",
                ],
                placeholder="Semua status",
                key="filter_dashboard_status"
            )

        filtered_df = df.copy()

        if selected_spbu:
            filtered_df = filtered_df[
                filtered_df["no_spbu"]
                .fillna("")
                .astype(str)
                .isin(selected_spbu)
            ]

        if selected_periode:
            filtered_df = filtered_df[
                filtered_df["periode"]
                .fillna("")
                .astype(str)
                .isin(selected_periode)
            ]

        if selected_status:
            filtered_df = filtered_df[
                filtered_df["status_penilaian_spbu"]
                .isin(selected_status)
            ]

        if filtered_df.empty:
            st.warning(
                "Tidak ada data yang sesuai dengan filter."
            )

        else:
            # -------------------------------------------------
            # KPI
            # -------------------------------------------------
            st.markdown("### Ringkasan Utama")

            total_data = len(filtered_df)
            jumlah_spbu = (
                filtered_df["no_spbu"]
                .fillna("")
                .astype(str)
                .loc[lambda series: series.str.strip() != ""]
                .nunique()
            )

            rata_sales = filtered_df["sales_all"].mean()
            rata_losses = filtered_df["losses_total"].mean()

            if pd.isna(rata_sales):
                rata_sales = 0

            if pd.isna(rata_losses):
                rata_losses = 0

            jumlah_dinilai = (
                filtered_df["status_penilaian_spbu"]
                .eq("Sudah Dinilai")
                .sum()
            )

            persentase_dinilai = (
                (jumlah_dinilai / total_data) * 100
                if total_data
                else 0
            )

            (
                col_kpi1,
                col_kpi2,
                col_kpi3,
                col_kpi4,
                col_kpi5,
            ) = st.columns(5)

            with col_kpi1:
                st.metric("Total Data", total_data)

            with col_kpi2:
                st.metric("Jumlah SPBU", jumlah_spbu)

            with col_kpi3:
                st.metric(
                    "Rata-rata Sales",
                    f"{rata_sales:.2f} KL/Day"
                )

            with col_kpi4:
                st.metric(
                    "Rata-rata Losses",
                    f"{rata_losses:.2f}%"
                )

            with col_kpi5:
                st.metric(
                    "Sudah Dinilai SPBU",
                    f"{persentase_dinilai:.1f}%"
                )

            # -------------------------------------------------
            # STATISTIK DESKRIPTIF
            # -------------------------------------------------
            st.markdown("### Statistik Deskriptif")

            descriptive_specs = [
                ("Sales seluruh produk", "sales_all", "KL/Day"),
                ("Losses SPBU", "losses_total", "%"),
                ("Discharge Losses", "discharge_losses", "%"),
                ("Working Losses", "working_losses", "%"),
            ]

            descriptive_rows = []

            for label, column_name, unit in descriptive_specs:
                if column_name not in filtered_df.columns:
                    continue

                series = pd.to_numeric(
                    filtered_df[column_name],
                    errors="coerce"
                ).dropna()

                descriptive_rows.append(
                    {
                        "Variabel": label,
                        "Jumlah Data": int(series.count()),
                        "Rata-rata": (
                            round(series.mean(), 2)
                            if not series.empty
                            else None
                        ),
                        "Median": (
                            round(series.median(), 2)
                            if not series.empty
                            else None
                        ),
                        "Minimum": (
                            round(series.min(), 2)
                            if not series.empty
                            else None
                        ),
                        "Maksimum": (
                            round(series.max(), 2)
                            if not series.empty
                            else None
                        ),
                        "Satuan": unit,
                    }
                )

            st.dataframe(
                pd.DataFrame(descriptive_rows),
                width="stretch",
                hide_index=True
            )

            # -------------------------------------------------
            # RATA-RATA PER PRODUK
            # -------------------------------------------------
            st.markdown(
                "### Rata-rata Sales dan Losses per Produk"
            )

            sales_rows = []
            losses_rows = []

            for product_key, product_label in PRODUCTS.items():
                sales_column = f"sales_{product_key}"
                loss_column = f"loss_{product_key}"

                if sales_column in filtered_df.columns:
                    sales_value = pd.to_numeric(
                        filtered_df[sales_column],
                        errors="coerce"
                    ).mean()

                    if pd.notna(sales_value):
                        sales_rows.append(
                            {
                                "Produk": product_label,
                                "Rata-rata": round(
                                    sales_value,
                                    2
                                ),
                            }
                        )

                if loss_column in filtered_df.columns:
                    loss_value = pd.to_numeric(
                        filtered_df[loss_column],
                        errors="coerce"
                    ).mean()

                    if pd.notna(loss_value):
                        losses_rows.append(
                            {
                                "Produk": product_label,
                                "Rata-rata": round(
                                    loss_value,
                                    2
                                ),
                            }
                        )

            col_chart1, col_chart2 = st.columns(2)

            with col_chart1:
                if sales_rows:
                    fig_sales = px.bar(
                        pd.DataFrame(sales_rows),
                        x="Produk",
                        y="Rata-rata",
                        title="Rata-rata Sales per Produk",
                        labels={
                            "Rata-rata": "Sales (KL/Day)"
                        },
                        text_auto=".2f",
                    )
                    fig_sales.update_traces(
                        textposition="outside"
                    )
                    st.plotly_chart(
                        style_plotly(fig_sales, mode),
                        width="stretch"
                    )
                else:
                    st.info(
                        "Belum ada data sales per produk."
                    )

            with col_chart2:
                if losses_rows:
                    fig_losses = px.bar(
                        pd.DataFrame(losses_rows),
                        x="Produk",
                        y="Rata-rata",
                        title="Rata-rata Losses per Produk",
                        labels={
                            "Rata-rata": "Losses (%)"
                        },
                        text_auto=".2f",
                    )
                    fig_losses.update_traces(
                        textposition="outside"
                    )
                    st.plotly_chart(
                        style_plotly(fig_losses, mode),
                        width="stretch"
                    )
                else:
                    st.info(
                        "Belum ada data losses per produk."
                    )

            # -------------------------------------------------
            # DISTRIBUSI PENILAIAN
            # -------------------------------------------------
            def make_rating_count(data, mapping):
                available_columns = {
                    key: label
                    for key, label in mapping.items()
                    if key in data.columns
                }

                if not available_columns:
                    return pd.DataFrame()

                long_df = (
                    data[list(available_columns)]
                    .rename(columns=available_columns)
                    .melt(
                        var_name="Aspek",
                        value_name="Penilaian"
                    )
                    .dropna(subset=["Penilaian"])
                )

                long_df = long_df[
                    long_df["Penilaian"]
                    .astype(str)
                    .str.strip() != ""
                ]

                if long_df.empty:
                    return pd.DataFrame()

                return (
                    long_df
                    .groupby(
                        ["Aspek", "Penilaian"],
                        as_index=False
                    )
                    .size()
                    .rename(columns={"size": "Jumlah"})
                )

            st.markdown(
                "### Distribusi Penilaian"
            )

            col_rating1, col_rating2 = st.columns(2)

            with col_rating1:
                mitra_count = make_rating_count(
                    filtered_df,
                    {
                        "rating_oe":
                            "Operational Excellence",
                        "rating_se":
                            "Service Excellence",
                        "rating_hsse":
                            "SOP & HSSE",
                    }
                )

                if mitra_count.empty:
                    st.info(
                        "Belum ada penilaian Mitra "
                        "kepada SPBU."
                    )
                else:
                    fig_mitra = px.bar(
                        mitra_count,
                        x="Penilaian",
                        y="Jumlah",
                        color="Aspek",
                        barmode="group",
                        title="Mitra kepada SPBU",
                        category_orders={
                            "Penilaian": RATING_4
                        },
                        text_auto=True,
                    )
                    st.plotly_chart(
                        style_plotly(fig_mitra, mode),
                        width="stretch"
                    )

            with col_rating2:
                spbu_count = make_rating_count(
                    filtered_df,
                    {
                        "rating_abh": "ABH",
                        "rating_bur": "BUR",
                        "rating_admin_tac": "Admin TAC",
                    }
                )

                if spbu_count.empty:
                    st.info(
                        "Belum ada penilaian SPBU "
                        "kepada Mitra."
                    )
                else:
                    fig_spbu = px.bar(
                        spbu_count,
                        x="Penilaian",
                        y="Jumlah",
                        color="Aspek",
                        barmode="group",
                        title="SPBU kepada Mitra",
                        category_orders={
                            "Penilaian": RATING_4
                        },
                        text_auto=True,
                    )
                    st.plotly_chart(
                        style_plotly(fig_spbu, mode),
                        width="stretch"
                    )

            # -------------------------------------------------
            # STATUS PENILAIAN
            # -------------------------------------------------
            st.markdown(
                "### Status Penilaian dari Pihak SPBU"
            )

            status_count = (
                filtered_df["status_penilaian_spbu"]
                .value_counts()
                .rename_axis("Status")
                .reset_index(name="Jumlah")
            )

            fig_status = px.bar(
                status_count,
                x="Status",
                y="Jumlah",
                color="Status",
                text_auto=True,
                title="Status Penilaian SPBU",
            )

            st.plotly_chart(
                style_plotly(fig_status, mode),
                width="stretch"
            )

            # -------------------------------------------------
            # TABEL REKAP
            # -------------------------------------------------
            st.markdown("### Data Input Terbaru")

            display_columns = [
                "id",
                "created_at",
                "no_spbu",
                "periode",
                "nama_pengisi",
                "sales_all",
                "losses_total",
                "rating_kepuasan_spbu",
                "status_penilaian_spbu",
            ]

            display_columns = [
                column_name
                for column_name in display_columns
                if column_name in filtered_df.columns
            ]

            display_df = (
                filtered_df[display_columns]
                .copy()
                .rename(
                    columns={
                        "id": "ID",
                        "created_at": "Waktu Input",
                        "no_spbu": "Nomor SPBU",
                        "periode": "Periode",
                        "nama_pengisi": "Nama Pengisi",
                        "sales_all": "Sales All Product",
                        "losses_total": "Losses SPBU",
                        "rating_kepuasan_spbu":
                            "Kepuasan Mitra",
                        "status_penilaian_spbu":
                            "Status Penilaian SPBU",
                    }
                )
            )

            st.dataframe(
                display_df,
                width="stretch",
                hide_index=True
            )

            csv_data = filtered_df.to_csv(
                index=False
            ).encode("utf-8")

            st.download_button(
                "⬇️ Download Data Terfilter",
                data=csv_data,
                file_name="rekap_analisis_spbu.csv",
                mime="text/csv",
                width="content"
            )

# =========================================================
# MENU: PENILAIAN DARI SPBU
# =========================================================

elif menu == "Penilaian SPBU":
    st.subheader("Penilaian dari SPBU kepada Mitra")

    df_penilaian = load_data()

    if df_penilaian.empty:
        st.info(
            "Belum ada data rekomendasi yang dapat dinilai."
        )

    else:
        st.caption(
            "Pilih data rekomendasi berdasarkan nomor SPBU "
            "dan periode, kemudian isi penilaiannya."
        )

        # Membuat label pilihan yang mudah dibaca
        df_penilaian["pilihan_penilaian"] = (
            "ID "
            + df_penilaian["id"].astype(str)
            + " — SPBU "
            + df_penilaian["no_spbu"].fillna("-").astype(str)
            + " — "
            + df_penilaian["periode"].fillna("-").astype(str)
        )

        pilihan = st.selectbox(
            "Pilih Data yang Akan Dinilai",
            options=df_penilaian["pilihan_penilaian"].tolist(),
            index=None,
            placeholder="Pilih nomor SPBU dan periode"
        )

        if pilihan:
            selected_row = df_penilaian.loc[
                df_penilaian["pilihan_penilaian"]
                == pilihan
            ].iloc[0]

            submission_id = int(selected_row["id"])

            st.markdown("### Data Rekomendasi Terpilih")

            col_info1, col_info2, col_info3 = st.columns(3)

            with col_info1:
                st.info(
                    f"**Nomor SPBU**\n\n"
                    f"{selected_row.get('no_spbu', '-')}"
                )

            with col_info2:
                st.info(
                    f"**Periode**\n\n"
                    f"{selected_row.get('periode', '-')}"
                )

            with col_info3:
                st.info(
                    f"**Nama Pengisi**\n\n"
                    f"{selected_row.get('nama_pengisi', '-')}"
                )

            with st.form(
                f"form_penilaian_spbu_{submission_id}"
            ):
                st.markdown(
                    "### Penilaian Kinerja Mitra"
                )

                col_p1, col_p2, col_p3 = st.columns(3)

                with col_p1:
                    rating_abh = st.selectbox(
                        "Penilaian Kinerja ABH",
                        RATING_4,
                        index=get_option_index(
                            RATING_4,
                            selected_row.get("rating_abh", "")
                        ),
                        key=f"nilai_abh_{submission_id}"
                    )

                with col_p2:
                    rating_bur = st.selectbox(
                        "Penilaian Kinerja BUR",
                        RATING_4,
                        index=get_option_index(
                            RATING_4,
                            selected_row.get("rating_bur", "")
                        ),
                        key=f"nilai_bur_{submission_id}"
                    )

                with col_p3:
                    rating_admin_tac = st.selectbox(
                        "Penilaian Kinerja Admin TAC",
                        RATING_4,
                        index=get_option_index(
                            RATING_4,
                            selected_row.get("rating_admin_tac", "")
                        ),
                        key=f"nilai_admin_{submission_id}"
                    )

                rating_kepuasan_mitra = st.selectbox(
                    "Penilaian Kepuasan terhadap Kinerja Mitra",
                    KEPUASAN,
                    index=get_option_index(
                        KEPUASAN,
                        selected_row.get(
                            "rating_kepuasan_mitra",
                            ""
                        )
                    ),
                    key=f"kepuasan_mitra_{submission_id}"
                )

                saran_spbu_ke_mitra = st.text_area(
                    "Saran/Masukan dari SPBU untuk Mitra",
                    value=(
                        ""
                        if pd.isna(
                            selected_row.get(
                                "saran_spbu_ke_mitra",
                                ""
                            )
                        )
                        else str(
                            selected_row.get(
                                "saran_spbu_ke_mitra",
                                ""
                            )
                        )
                    ),
                    placeholder=(
                        "Tuliskan saran atau masukan dari "
                        "pihak SPBU untuk peningkatan kinerja Mitra."
                    ),
                    key=f"saran_mitra_{submission_id}"
                )

                simpan_penilaian = st.form_submit_button(
                    "✅ Simpan Penilaian SPBU",
                    type="primary",
                    width="stretch"
                )

            if simpan_penilaian:
                try:
                    update_penilaian_spbu(
                        submission_id=submission_id,
                        rating_abh=rating_abh,
                        rating_bur=rating_bur,
                        rating_admin_tac=rating_admin_tac,
                        rating_kepuasan_mitra=(
                            rating_kepuasan_mitra
                        ),
                        saran_spbu_ke_mitra=(
                            saran_spbu_ke_mitra
                        )
                    )

                    st.success(
                        "Penilaian dari SPBU berhasil disimpan."
                    )

                    st.rerun()

                except Exception as error:
                    st.error(
                        f"Penilaian gagal disimpan: {error}"
                    )

# =========================================================
# MENU 3: GENERATE PDF
# =========================================================

elif menu == "Generate PDF":
    st.subheader("Generate PDF Rekomendasi SPBU")

    df = load_data()

    if df.empty:
        st.info("Belum ada data yang bisa dibuat PDF.")
    else:
        df["label"] = (
            "ID " + df["id"].astype(str)
            + " | SPBU " + df["no_spbu"].astype(str)
            + " | " + df["periode"].astype(str)
            + " | " + df["created_at"].astype(str)
        )

        selected_label = st.selectbox(
            "Pilih data yang akan dibuat PDF",
            df["label"].tolist()
        )

        selected_row = df[df["label"] == selected_label].iloc[0].to_dict()

        st.markdown("### Preview Data")
        st.json(selected_row)

        pdf_buffer = generate_pdf(selected_row)

        file_name = f"Form_Rekomendasi_SPBU_{selected_row.get('no_spbu', 'SPBU')}.pdf"

        st.download_button(
            label="Download PDF",
            data=pdf_buffer,
            file_name=file_name,
            mime="application/pdf"
        )