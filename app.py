"""
app.py — Smart Radio Spectrum Visualizer
========================================
Main Streamlit entry point.  Run with:
    streamlit run app.py

Navigation (sidebar):
  📊 Spectrum Analyzer  — live spectrum dashboard
  📻 AM Simulation      — amplitude modulation
  🎵 FM Simulation      — frequency modulation + Carson's Rule
  📡 Multi-Channel      — station allocation + spectrum display
  ⚡ Interference       — collision detection + warnings
  🔊 Noise Simulation   — AWGN noise addition and SNR measurement
  📚 Education          — theory reference with maths
  📄 Report Generator   — PDF / CSV / PNG export
"""

import base64

import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from src.education import FREQ_TABLE, TOPICS
from src.interference import InterferenceDetector, RadioStation
from src.noise import NoiseSimulator
from src.report_generator import ReportGenerator
from src.signal_generator import AMSignalGenerator, FMSignalGenerator
from src.visualizer import (
    apply_dark_theme,
    plot_am_analysis,
    plot_fm_analysis,
    plot_noise_comparison,
    plot_real_time_spectrum,
    plot_spectrum_dashboard,
)

# ─── Page configuration ───────────────────────────────────────────────────────
st.set_page_config(
    page_title="Smart Radio Spectrum Visualizer",
    page_icon="📡",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ─── Global CSS — futuristic dark theme ───────────────────────────────────────
st.markdown(
    """
<style>
/* ── Base ── */
.stApp {
    background: linear-gradient(135deg, #060a14 0%, #0a0e1a 60%, #060d1a 100%);
    color: #d0daf0;
}
* { box-sizing: border-box; }

/* ── Sidebar ── */
[data-testid="stSidebar"] {
    background: rgba(8,12,28,0.97);
    border-right: 1px solid rgba(0,136,255,0.18);
}
[data-testid="stSidebar"] label,
[data-testid="stSidebar"] .stSelectbox label {
    color: #8090b8 !important;
    font-family: 'Courier New', monospace;
    font-size: 0.82rem;
    letter-spacing: 0.04em;
}

/* ── Glassmorphism card ── */
.glass-card {
    background: rgba(10, 18, 40, 0.75);
    backdrop-filter: blur(14px);
    -webkit-backdrop-filter: blur(14px);
    border: 1px solid rgba(0,136,255,0.18);
    border-radius: 12px;
    padding: 18px 20px;
    margin: 8px 0;
    box-shadow: 0 8px 32px rgba(0,0,0,0.5), inset 0 1px 0 rgba(255,255,255,0.04);
}

/* ── Metric card ── */
.metric-card {
    background: rgba(0,136,255,0.06);
    border: 1px solid rgba(0,136,255,0.25);
    border-radius: 10px;
    padding: 14px 10px;
    text-align: center;
    font-family: 'Courier New', monospace;
    transition: border-color 0.2s;
}
.metric-card:hover { border-color: rgba(0,255,136,0.35); }
.metric-value {
    font-size: 1.75rem;
    font-weight: bold;
    color: #00ff88;
    line-height: 1.1;
    text-shadow: 0 0 12px rgba(0,255,136,0.35);
}
.metric-label {
    font-size: 0.68rem;
    color: #60708a;
    text-transform: uppercase;
    letter-spacing: 0.1em;
    margin-top: 4px;
}

/* ── Section header ── */
.section-header {
    font-family: 'Courier New', monospace;
    font-size: 1.35rem;
    color: #00ff88;
    border-bottom: 1px solid rgba(0,255,136,0.25);
    padding-bottom: 8px;
    margin: 4px 0 18px 0;
    text-shadow: 0 0 10px rgba(0,255,136,0.2);
}

/* ── Alert boxes ── */
.warning-box {
    background: rgba(255,51,102,0.08);
    border: 1px solid rgba(255,51,102,0.45);
    border-radius: 8px;
    padding: 10px 14px;
    color: #ff7090;
    font-family: 'Courier New', monospace;
    font-size: 0.88rem;
    margin: 6px 0;
}
.info-box {
    background: rgba(0,136,255,0.07);
    border: 1px solid rgba(0,136,255,0.35);
    border-radius: 8px;
    padding: 10px 14px;
    color: #60aaff;
    font-family: 'Courier New', monospace;
    font-size: 0.88rem;
    margin: 6px 0;
}
.ok-box {
    background: rgba(0,255,136,0.06);
    border: 1px solid rgba(0,255,136,0.35);
    border-radius: 8px;
    padding: 10px 14px;
    color: #00ff88;
    font-family: 'Courier New', monospace;
    font-size: 0.88rem;
    margin: 6px 0;
}

/* ── Header banner ── */
.header-banner {
    background: linear-gradient(
        90deg,
        rgba(0,136,255,0.08) 0%,
        rgba(0,255,136,0.04) 50%,
        rgba(0,136,255,0.08) 100%
    );
    border: 1px solid rgba(0,136,255,0.22);
    border-radius: 14px;
    padding: 18px 28px;
    margin-bottom: 18px;
    text-align: center;
    box-shadow: 0 0 40px rgba(0,136,255,0.05);
}
.header-title {
    font-size: 1.9rem;
    font-weight: bold;
    color: #00ff88;
    font-family: 'Courier New', monospace;
    letter-spacing: 0.04em;
    text-shadow: 0 0 24px rgba(0,255,136,0.3);
}
.header-subtitle {
    color: #6070a0;
    font-family: 'Courier New', monospace;
    font-size: 0.82rem;
    margin-top: 5px;
    letter-spacing: 0.06em;
}

/* ── Buttons ── */
.stButton > button {
    background: linear-gradient(90deg,rgba(0,100,220,0.18),rgba(0,200,120,0.12));
    border: 1px solid rgba(0,136,255,0.35);
    color: #c0d4f0;
    border-radius: 8px;
    font-family: 'Courier New', monospace;
    font-size: 0.85rem;
    transition: all 0.18s ease;
}
.stButton > button:hover {
    background: linear-gradient(90deg,rgba(0,136,255,0.32),rgba(0,255,136,0.22));
    border-color: #00ff88;
    color: #00ff88;
    transform: translateY(-1px);
    box-shadow: 0 4px 18px rgba(0,255,136,0.18);
}

/* ── Tabs ── */
.stTabs [data-baseweb="tab-list"] {
    background: rgba(8,14,30,0.9);
    border-radius: 8px;
    border: 1px solid rgba(0,136,255,0.18);
    gap: 1px;
    padding: 3px;
}
.stTabs [data-baseweb="tab"] {
    color: #60708a;
    font-family: 'Courier New', monospace;
    font-size: 0.82rem;
    border-radius: 6px;
}
.stTabs [aria-selected="true"] {
    background: rgba(0,136,255,0.18) !important;
    color: #00ff88 !important;
}

/* ── Plotly borders ── */
.js-plotly-plot .plotly {
    border: 1px solid rgba(0,136,255,0.12);
    border-radius: 10px;
}

/* ── Streamlit dataframes ── */
[data-testid="stDataFrame"] {
    border: 1px solid rgba(0,136,255,0.18);
    border-radius: 8px;
}

/* ── Radio buttons ── */
.stRadio [data-testid="stMarkdownContainer"] p { color: #8090b8; }

/* ── Input/slider labels ── */
.stSlider label, .stNumberInput label, .stTextInput label,
.stSelectbox label, .stColorPicker label {
    color: #8090b8 !important;
    font-family: 'Courier New', monospace !important;
    font-size: 0.82rem !important;
}

/* ── Station channel badge ── */
.channel-badge {
    padding: 5px 10px;
    margin: 3px 0;
    border-radius: 5px;
    font-family: 'Courier New', monospace;
    font-size: 0.78rem;
    color: #c0d0e8;
    border-left: 3px solid;
    background: rgba(0,0,0,0.25);
}
</style>
""",
    unsafe_allow_html=True,
)


# ─── Session state initialisation ────────────────────────────────────────────
def _init_session():
    """Initialise session-level state objects once per browser session."""
    if "detector" not in st.session_state:
        det = InterferenceDetector()
        # Default stations — slightly spaced so they do not collide initially
        for name, fc, bw, pwr, col in [
            ("FM 95.5", 955, 180, 1.0, "#00ff88"),
            ("FM 98.0", 980, 180, 0.9, "#0088ff"),
            ("FM 102.3", 1023, 200, 1.1, "#ff6600"),
        ]:
            det.add_station(RadioStation(name, fc, bw, pwr, col))
        st.session_state.detector = det

    if "am_fig" not in st.session_state:
        st.session_state.am_fig = None
    if "fm_fig" not in st.session_state:
        st.session_state.fm_fig = None
    if "am_params" not in st.session_state:
        st.session_state.am_params = None
    if "fm_params" not in st.session_state:
        st.session_state.fm_params = None


_init_session()

# ─── Sidebar navigation ───────────────────────────────────────────────────────
with st.sidebar:
    st.markdown(
        """
        <div style="text-align:center;padding:10px 0 14px;
                    border-bottom:1px solid rgba(0,136,255,0.18);margin-bottom:14px;">
            <span style="font-size:2.2rem;">📡</span><br>
            <span style="color:#00ff88;font-family:'Courier New';
                         font-weight:bold;font-size:0.92rem;letter-spacing:0.06em;">
                SPECTRUM VISUALIZER
            </span><br>
            <span style="color:#404870;font-size:0.68rem;letter-spacing:0.08em;">
                v1.0 · Engineering Mode
            </span>
        </div>
        """,
        unsafe_allow_html=True,
    )

    page = st.selectbox(
        "Navigation",
        [
            "📊 Spectrum Analyzer",
            "📻 AM Simulation",
            "🎵 FM Simulation",
            "📡 Multi-Channel",
            "⚡ Interference",
            "🔊 Noise Simulation",
            "📚 Education",
            "📄 Report Generator",
        ],
        label_visibility="collapsed",
    )

    st.markdown("---")
    st.markdown(
        """
        <div style="color:#404870;font-size:0.72rem;font-family:'Courier New';
                    line-height:1.6;">
        <b style="color:#6070a0;">QUICK START</b><br><br>
        1. Adjust parameters below each chart.<br>
        2. Click <span style="color:#00ff88;">Generate</span> to update.<br>
        3. Add / remove stations in <b>Multi-Channel</b>.<br>
        4. Export results via <b>Report Generator</b>.
        </div>
        """,
        unsafe_allow_html=True,
    )

# ─── Page header ─────────────────────────────────────────────────────────────
st.markdown(
    """
    <div class="header-banner">
        <div class="header-title">📡 SMART RADIO SPECTRUM VISUALIZER</div>
        <div class="header-subtitle">
            Advanced Analog Communication Systems Analysis &amp; Simulation Platform
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)


# ══════════════════════════════════════════════════════════════════════════════
# Helper utilities
# ══════════════════════════════════════════════════════════════════════════════

def _download_link(data: bytes, filename: str, label: str, mime: str) -> str:
    """Return an HTML <a> download link for binary data."""
    b64 = base64.b64encode(data).decode()
    return (
        f'<a href="data:{mime};base64,{b64}" download="{filename}" '
        f'style="color:#00ff88;font-family:\'Courier New\';font-size:0.9rem;">'
        f"⬇️ {label}</a>"
    )


def _fft_pair(signal: np.ndarray, sample_rate: int):
    """Compute single-sided FFT magnitude for a signal."""
    N = len(signal)
    vals = np.fft.fft(signal)
    freq = np.fft.fftfreq(N, d=1.0 / sample_rate)
    pos = freq >= 0
    mag = np.abs(vals[pos]) * 2.0 / N
    return freq[pos], mag


# ══════════════════════════════════════════════════════════════════════════════
# PAGE: SPECTRUM ANALYZER
# ══════════════════════════════════════════════════════════════════════════════
if page == "📊 Spectrum Analyzer":
    st.markdown(
        '<div class="section-header">📊 Real-Time Spectrum Analyzer Dashboard</div>',
        unsafe_allow_html=True,
    )

    detector = st.session_state.detector
    n_stations = len(detector.stations)
    collisions = detector.detect_collisions()

    # ── KPI row ──────────────────────────────────────────────────────────────
    k1, k2, k3, k4 = st.columns(4)
    with k1:
        st.markdown(
            '<div class="metric-card">'
            '<div class="metric-value">44.1 kHz</div>'
            '<div class="metric-label">Sample Rate</div></div>',
            unsafe_allow_html=True,
        )
    with k2:
        st.markdown(
            '<div class="metric-card">'
            f'<div class="metric-value">{n_stations}</div>'
            '<div class="metric-label">Active Channels</div></div>',
            unsafe_allow_html=True,
        )
    with k3:
        col_val = f'<span style="color:#ff3366">{len(collisions)}</span>' if collisions else "0"
        st.markdown(
            '<div class="metric-card">'
            f'<div class="metric-value">{col_val}</div>'
            '<div class="metric-label">Collisions</div></div>',
            unsafe_allow_html=True,
        )
    with k4:
        if n_stations > 0:
            fspan = detector.frequency_span()
            total_bw = fspan[1] - fspan[0]
            eff = detector.get_spectrum_efficiency(total_bw)
        else:
            eff = 0.0
        st.markdown(
            '<div class="metric-card">'
            f'<div class="metric-value">{eff:.0f}%</div>'
            '<div class="metric-label">Spectrum Utilisation</div></div>',
            unsafe_allow_html=True,
        )

    st.markdown("<br>", unsafe_allow_html=True)

    # ── Controls ─────────────────────────────────────────────────────────────
    ca, cb, cc = st.columns([1, 1, 2])
    with ca:
        freq_min = st.number_input("Min Frequency (Hz)", value=600, step=50)
    with cb:
        freq_max = st.number_input("Max Frequency (Hz)", value=1200, step=50)
    with cc:
        noise_floor_dbm = st.slider("Noise Floor (dBm)", -150, -60, -115)

    # ── Build spectrum ────────────────────────────────────────────────────────
    freq_range = (float(freq_min), float(freq_max))
    if detector.stations:
        freqs, spectrum = detector.generate_spectrum(freq_range, num_points=3000)
    else:
        freqs = np.linspace(freq_range[0], freq_range[1], 3000)
        spectrum = np.zeros(3000)

    spec_db = 20.0 * np.log10(np.maximum(spectrum, 1e-10))
    noise = np.random.normal(noise_floor_dbm, 2.5, len(freqs))
    combined_db = np.maximum(spec_db, noise)

    # Build figure manually to overlay channel markers
    fig = plot_real_time_spectrum(freqs, combined_db, noise_floor_dbm)

    coloring = ["#0088ff", "#ff6600", "#00e5ff", "#ffdd00", "#cc44ff", "#00ff88"]
    colliding_names = {c["station1"] for c in collisions} | {c["station2"] for c in collisions}

    for i, s in enumerate(detector.stations):
        color = coloring[i % len(coloring)]
        is_c = s.name in colliding_names
        r, g, b = int(color[1:3], 16), int(color[3:5], 16), int(color[5:7], 16)
        fig.add_vrect(
            x0=s.lower_freq, x1=s.upper_freq,
            fillcolor=f"rgba(255,51,102,0.10)" if is_c else f"rgba({r},{g},{b},0.07)",
            line_color="#ff3366" if is_c else color,
            line_width=1.6,
            line_dash="dot" if is_c else "solid",
            annotation_text=s.name,
            annotation_position="top",
            annotation=dict(font=dict(
                color="#ff3366" if is_c else color, size=10,
                family="Courier New"
            )),
        )

    st.plotly_chart(fig, use_container_width=True)

    if collisions:
        lines = " &nbsp;|&nbsp; ".join(
            f"<b>{c['station1']}</b> ↔ <b>{c['station2']}</b> ({c['overlap_hz']:.0f} Hz)"
            for c in collisions
        )
        st.markdown(
            f'<div class="warning-box">⚠️ INTERFERENCE: {lines}</div>',
            unsafe_allow_html=True,
        )


# ══════════════════════════════════════════════════════════════════════════════
# PAGE: AM SIMULATION
# ══════════════════════════════════════════════════════════════════════════════
elif page == "📻 AM Simulation":
    st.markdown(
        '<div class="section-header">📻 Amplitude Modulation Simulator</div>',
        unsafe_allow_html=True,
    )

    ctrl, plot_col = st.columns([1, 3])

    with ctrl:
        st.markdown('<div class="glass-card">', unsafe_allow_html=True)
        carrier_freq = st.slider("Carrier Frequency (Hz)", 200, 5000, 1000, 50)
        message_freq = st.slider("Message Frequency (Hz)", 10, 500, 100, 10)
        mod_index = st.slider("Modulation Index mₐ", 0.0, 1.0, 0.5, 0.05)
        duration_ms = st.slider("Duration (ms)", 10, 100, 50, 5)
        gen_am = st.button("⚡ Generate AM Signal", use_container_width=True)
        st.markdown("</div>", unsafe_allow_html=True)

        bw = 2 * message_freq
        usb = carrier_freq + message_freq
        lsb = carrier_freq - message_freq
        st.markdown(
            f"""
            <div class="glass-card">
                <div class="metric-label">Bandwidth = 2·fm</div>
                <div class="metric-value">{bw} Hz</div>
                <hr style="border:none;border-top:1px solid rgba(0,136,255,0.18);margin:10px 0;">
                <div class="metric-label">Upper Sideband</div>
                <div style="color:#00ff88;font-family:'Courier New';font-size:1.1rem;">{usb} Hz</div>
                <div class="metric-label">Lower Sideband</div>
                <div style="color:#00ff88;font-family:'Courier New';font-size:1.1rem;">{lsb} Hz</div>
                <div class="metric-label">Carrier</div>
                <div style="color:#0088ff;font-family:'Courier New';font-size:1.1rem;">{carrier_freq} Hz</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    with plot_col:
        if gen_am or st.session_state.am_fig is None:
            gen = AMSignalGenerator(
                carrier_freq=carrier_freq,
                message_freq=message_freq,
                modulation_index=mod_index,
                sample_rate=44100,
                duration=duration_ms / 1000.0,
            )
            t, message, carrier, am_signal = gen.generate()
            fft_freq, fft_mag = gen.compute_fft(am_signal)

            st.session_state.am_fig = plot_am_analysis(
                t, message, carrier, am_signal, fft_freq, fft_mag
            )
            st.session_state.am_params = {
                "carrier_freq": carrier_freq,
                "message_freq": message_freq,
                "modulation_index": mod_index,
                "bandwidth": bw,
            }

        st.plotly_chart(st.session_state.am_fig, use_container_width=True)

    over = " ⚠️ Over-modulated — distortion!" if mod_index >= 1.0 else "✓ Linear modulation"
    st.markdown(
        f'<div class="info-box">'
        f"📐 <b>s(t) = Aᶜ·[1 + mₐ·cos(2π·fm·t)]·cos(2π·fc·t)</b> &nbsp;|&nbsp; "
        f"BW = 2·fm = <b>{bw} Hz</b> &nbsp;|&nbsp; mₐ = {mod_index} — {over}"
        f"</div>",
        unsafe_allow_html=True,
    )


# ══════════════════════════════════════════════════════════════════════════════
# PAGE: FM SIMULATION
# ══════════════════════════════════════════════════════════════════════════════
elif page == "🎵 FM Simulation":
    st.markdown(
        '<div class="section-header">🎵 Frequency Modulation Simulator</div>',
        unsafe_allow_html=True,
    )

    ctrl, plot_col = st.columns([1, 3])

    with ctrl:
        st.markdown('<div class="glass-card">', unsafe_allow_html=True)
        fc = st.slider("Carrier Frequency (Hz)", 200, 5000, 1000, 50)
        fm = st.slider("Message Frequency (Hz)", 10, 500, 50, 5)
        fd = st.slider("Freq. Deviation Δf (Hz)", 10, 2000, 200, 10)
        gen_fm = st.button("⚡ Generate FM Signal", use_container_width=True)
        st.markdown("</div>", unsafe_allow_html=True)

        beta = fd / fm if fm > 0 else 0.0
        carsons_bw = 2 * (fd + fm)
        nb_label = "Narrowband FM" if beta < 0.5 else "Wideband FM"
        st.markdown(
            f"""
            <div class="glass-card">
                <div class="metric-label">Modulation Index β = Δf/fm</div>
                <div class="metric-value">{beta:.2f}</div>
                <hr style="border:none;border-top:1px solid rgba(0,136,255,0.18);margin:10px 0;">
                <div class="metric-label">Carson's BW = 2(Δf+fm)</div>
                <div style="color:#ff6600;font-family:'Courier New';font-size:1.3rem;">{carsons_bw} Hz</div>
                <div class="metric-label">Classification</div>
                <div style="color:#00ff88;font-family:'Courier New';">{nb_label}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    with plot_col:
        if gen_fm or st.session_state.fm_fig is None:
            gen = FMSignalGenerator(
                carrier_freq=fc,
                message_freq=fm,
                freq_deviation=fd,
                sample_rate=44100,
                duration=0.05,
            )
            t, message, fm_signal = gen.generate()
            fft_freq, fft_mag = gen.compute_fft(fm_signal)

            st.session_state.fm_fig = plot_fm_analysis(
                t, message, fm_signal, fft_freq, fft_mag, carsons_bw
            )
            st.session_state.fm_params = {
                "carrier_freq": fc,
                "message_freq": fm,
                "freq_deviation": fd,
                "modulation_index": beta,
                "carsons_bw": carsons_bw,
            }

        st.plotly_chart(st.session_state.fm_fig, use_container_width=True)

    st.markdown(
        f'<div class="info-box">'
        f"📐 <b>Carson's Rule:</b> BW = 2(Δf + fm) = 2({fd} + {fm}) = <b>{carsons_bw} Hz</b>"
        f" &nbsp;|&nbsp; β = {beta:.2f} &nbsp;|&nbsp; {nb_label}"
        f"</div>",
        unsafe_allow_html=True,
    )


# ══════════════════════════════════════════════════════════════════════════════
# PAGE: MULTI-CHANNEL
# ══════════════════════════════════════════════════════════════════════════════
elif page == "📡 Multi-Channel":
    st.markdown(
        '<div class="section-header">📡 Multi-Channel Spectrum Allocation</div>',
        unsafe_allow_html=True,
    )

    detector = st.session_state.detector

    add_col, info_col = st.columns([1, 1])

    with add_col:
        st.markdown('<div class="glass-card">', unsafe_allow_html=True)
        st.markdown("**➕ Add New Station**")
        new_name = st.text_input("Station Name", value="New Station", key="new_name")
        new_fc = st.number_input(
            "Center Frequency (Hz)", value=800, min_value=50, max_value=10000, step=10
        )
        new_bw = st.number_input(
            "Bandwidth (Hz)", value=150, min_value=5, max_value=2000, step=5
        )
        new_power = st.slider("Relative Power", 0.1, 3.0, 1.0, 0.1)
        new_color = st.color_picker("Display Colour", "#00e5ff")

        if st.button("➕ Add Station", use_container_width=True):
            if not new_name.strip():
                st.error("Station name cannot be empty.")
            elif any(s.name == new_name for s in detector.stations):
                st.error(f"'{new_name}' already exists.")
            else:
                try:
                    detector.add_station(
                        RadioStation(new_name.strip(), float(new_fc), float(new_bw),
                                     new_power, new_color)
                    )
                    st.success(f"Added: {new_name}")
                    st.rerun()
                except Exception as e:
                    st.error(str(e))
        st.markdown("</div>", unsafe_allow_html=True)

    with info_col:
        st.markdown('<div class="glass-card">', unsafe_allow_html=True)
        st.markdown("**🗑️ Remove Station**")

        if detector.stations:
            names = [s.name for s in detector.stations]
            to_remove = st.selectbox("Select to remove", names, key="rem_select")

            if st.button("🗑️ Remove", use_container_width=True):
                detector.remove_station(to_remove)
                st.success(f"Removed: {to_remove}")
                st.rerun()

            st.markdown("<br>**Current Channels:**")
            colliding = detector.colliding_station_names()
            for s in detector.stations:
                is_c = s.name in colliding
                border = "#ff3366" if is_c else s.color
                icon = "🔴" if is_c else "🟢"
                st.markdown(
                    f'<div class="channel-badge" style="border-color:{border};">'
                    f"{icon} <b>{s.name}</b> &nbsp; fc={s.center_freq} Hz &nbsp; BW={s.bandwidth} Hz"
                    f"</div>",
                    unsafe_allow_html=True,
                )
        else:
            st.info("No stations yet — add one on the left.")
        st.markdown("</div>", unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)

    if detector.stations:
        fspan = detector.frequency_span()
        padding = 150
        freqs, spectrum = detector.generate_spectrum(
            (fspan[0] - padding, fspan[1] + padding), num_points=3000
        )
        collisions = detector.detect_collisions()
        fig = plot_spectrum_dashboard(freqs, spectrum, detector.stations, collisions)
        st.plotly_chart(fig, use_container_width=True)

        m1, m2, m3 = st.columns(3)
        total_bw = fspan[1] - fspan[0]
        m1.metric("Active Stations", n := len(detector.stations))
        m2.metric("Frequency Span", f"{total_bw:.0f} Hz")
        m3.metric("Utilisation", f"{detector.get_spectrum_efficiency(total_bw):.1f}%")
    else:
        st.info("Add stations above to populate the spectrum view.")


# ══════════════════════════════════════════════════════════════════════════════
# PAGE: INTERFERENCE
# ══════════════════════════════════════════════════════════════════════════════
elif page == "⚡ Interference":
    st.markdown(
        '<div class="section-header">⚡ Interference Detection System</div>',
        unsafe_allow_html=True,
    )

    detector = st.session_state.detector
    collisions = detector.detect_collisions()
    colliding = detector.colliding_station_names()

    spec_col, side_col = st.columns([3, 1])

    with spec_col:
        if detector.stations:
            fspan = detector.frequency_span()
            pad = 200
            freqs, spectrum = detector.generate_spectrum(
                (fspan[0] - pad, fspan[1] + pad), num_points=3000
            )
            fig = plot_spectrum_dashboard(freqs, spectrum, detector.stations, collisions)
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("Add stations in **Multi-Channel** first.")

    with side_col:
        st.markdown('<div class="glass-card">', unsafe_allow_html=True)
        st.markdown("**🔍 Collision Report**")

        if collisions:
            st.markdown(
                f'<div class="warning-box">⚠️ {len(collisions)} collision(s) found</div>',
                unsafe_allow_html=True,
            )
            for c in collisions:
                st.markdown(
                    f"""
                    <div style="margin:8px 0;padding:10px;
                                background:rgba(255,51,102,0.07);
                                border:1px solid rgba(255,51,102,0.3);
                                border-radius:6px;font-family:'Courier New';
                                font-size:0.8rem;">
                        🔴 <b>{c['station1']}</b><br>
                        &nbsp;&nbsp;&nbsp;↔ <b>{c['station2']}</b><br>
                        <span style="color:#ff7090;">Overlap: {c['overlap_hz']:.1f} Hz</span>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )
        else:
            st.markdown(
                '<div class="ok-box">✅ No collisions — all channels clear.</div>',
                unsafe_allow_html=True,
            )

        st.markdown("<br>**Channel Status**")
        for s in detector.stations:
            is_c = s.name in colliding
            icon, col = ("🔴", "#ff3366") if is_c else ("🟢", "#00ff88")
            st.markdown(
                f'<div class="channel-badge" style="border-color:{col};">'
                f"{icon} {s.name}<br>"
                f"<span style='color:#60708a;'>{s.lower_freq:.0f}–{s.upper_freq:.0f} Hz</span>"
                f"</div>",
                unsafe_allow_html=True,
            )
        st.markdown("</div>", unsafe_allow_html=True)


# ══════════════════════════════════════════════════════════════════════════════
# PAGE: NOISE SIMULATION
# ══════════════════════════════════════════════════════════════════════════════
elif page == "🔊 Noise Simulation":
    st.markdown(
        '<div class="section-header">🔊 AWGN Noise Simulation</div>',
        unsafe_allow_html=True,
    )

    ctrl, plot_col = st.columns([1, 3])

    SAMPLE_RATE = 44100
    DURATION = 0.05  # seconds

    with ctrl:
        st.markdown('<div class="glass-card">', unsafe_allow_html=True)
        sig_type = st.selectbox("Signal Type", ["Sine Wave", "AM Signal", "FM Signal"])
        sig_freq = st.slider("Signal Frequency (Hz)", 50, 2000, 500, 50)
        snr_db = st.slider("Target SNR (dB)", -10, 40, 20, 1)
        gen_noise = st.button("⚡ Simulate", use_container_width=True)
        st.markdown("</div>", unsafe_allow_html=True)

        quality = NoiseSimulator.quality_label(snr_db)
        q_color = (
            "#00ff88" if snr_db > 20
            else "#ffdd00" if snr_db > 10
            else "#ff6600" if snr_db > 0
            else "#ff3366"
        )
        st.markdown(
            f"""
            <div class="glass-card">
                <div class="metric-label">Signal Quality</div>
                <div style="font-size:1.05rem;color:{q_color};
                             font-family:'Courier New';">{quality}</div>
                <div class="metric-label" style="margin-top:10px;">Target SNR</div>
                <div class="metric-value">{snr_db} dB</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    with plot_col:
        t = np.linspace(0, DURATION, int(SAMPLE_RATE * DURATION), endpoint=False)

        # Build clean signal
        if sig_type == "Sine Wave":
            clean = np.sin(2 * np.pi * sig_freq * t)
        elif sig_type == "AM Signal":
            msg = np.cos(2 * np.pi * 100 * t)
            clean = (1 + 0.5 * msg) * np.cos(2 * np.pi * sig_freq * t)
        else:
            msg = np.cos(2 * np.pi * 50 * t)
            phase = 2 * np.pi * 200 * np.cumsum(msg) / SAMPLE_RATE
            clean = np.cos(2 * np.pi * sig_freq * t + phase)

        noisy, _ = NoiseSimulator.add_awgn(clean, snr_db)
        measured_snr = NoiseSimulator.calculate_snr(clean, noisy)

        fft_f, clean_fft = _fft_pair(clean, SAMPLE_RATE)
        _, noisy_fft = _fft_pair(noisy, SAMPLE_RATE)

        fig = plot_noise_comparison(t, clean, noisy, fft_f, clean_fft, noisy_fft)
        st.plotly_chart(fig, use_container_width=True)

    st.markdown(
        f'<div class="info-box">'
        f"📐 <b>AWGN</b>: Noise Power = Signal Power / 10^(SNR/10) "
        f"&nbsp;|&nbsp; Target SNR: {snr_db} dB "
        f"&nbsp;|&nbsp; Measured SNR: <b>{measured_snr:.1f} dB</b>"
        f"</div>",
        unsafe_allow_html=True,
    )


# ══════════════════════════════════════════════════════════════════════════════
# PAGE: EDUCATION
# ══════════════════════════════════════════════════════════════════════════════
elif page == "📚 Education":
    st.markdown(
        '<div class="section-header">📚 Radio Communication Theory</div>',
        unsafe_allow_html=True,
    )

    topic_name = st.radio(
        "Topic",
        list(TOPICS.keys()),
        horizontal=True,
        label_visibility="collapsed",
    )
    topic = TOPICS[topic_name]

    st.markdown(
        f'<div class="glass-card">'
        f'<span style="font-size:1.5rem;">{topic["icon"]}</span>&nbsp;'
        f'<span style="color:#00ff88;font-family:\'Courier New\';'
        f'font-size:1.15rem;font-weight:bold;">{topic_name}</span>'
        f"</div>",
        unsafe_allow_html=True,
    )

    t_overview, t_math, t_procon = st.tabs(["📖 Overview", "➗ Mathematics", "⚖️ Trade-offs"])

    with t_overview:
        st.markdown(topic["intro"])
        st.markdown("**Key Properties:**")
        for prop in topic["properties"]:
            st.markdown(f"- {prop}")

    with t_math:
        st.markdown(topic["math"])

    with t_procon:
        pa, pb = st.columns(2)
        with pa:
            st.markdown(
                f'<div style="background:rgba(0,255,136,0.06);border:1px solid '
                f'rgba(0,255,136,0.3);border-radius:8px;padding:14px;">'
                f'<b style="color:#00ff88;">✅ Advantages</b><br><br>'
                f'{topic["advantages"]}</div>',
                unsafe_allow_html=True,
            )
        with pb:
            st.markdown(
                f'<div style="background:rgba(255,51,102,0.06);border:1px solid '
                f'rgba(255,51,102,0.3);border-radius:8px;padding:14px;">'
                f'<b style="color:#ff3366;">❌ Disadvantages</b><br><br>'
                f'{topic["disadvantages"]}</div>',
                unsafe_allow_html=True,
            )

    # ── Frequency band table ──────────────────────────────────────────────────
    st.markdown("<br>", unsafe_allow_html=True)
    st.markdown(
        '<div class="section-header" style="font-size:1rem;">📋 RF Frequency Band Reference</div>',
        unsafe_allow_html=True,
    )
    df_freq = pd.DataFrame(
        FREQ_TABLE,
        columns=["Band", "Frequency Range", "Primary Use", "Typical Range"],
    )
    st.dataframe(df_freq, use_container_width=True, hide_index=True)


# ══════════════════════════════════════════════════════════════════════════════
# PAGE: REPORT GENERATOR
# ══════════════════════════════════════════════════════════════════════════════
elif page == "📄 Report Generator":
    st.markdown(
        '<div class="section-header">📄 Report &amp; Export Generator</div>',
        unsafe_allow_html=True,
    )

    rg = ReportGenerator()
    detector = st.session_state.detector
    am_params = st.session_state.am_params
    fm_params = st.session_state.fm_params

    csv_col, pdf_col, png_col = st.columns(3)

    # ── CSV ───────────────────────────────────────────────────────────────────
    with csv_col:
        st.markdown('<div class="glass-card">', unsafe_allow_html=True)
        st.markdown("**📋 Station CSV Export**")
        st.markdown(
            "Download a spreadsheet of all allocated channel parameters.",
            unsafe_allow_html=True,
        )
        if st.button("📥 Generate CSV", use_container_width=True):
            if detector.stations:
                df = rg.generate_csv(detector.stations)
                csv_bytes = df.to_csv(index=False).encode()
                st.markdown(
                    _download_link(
                        csv_bytes, "spectrum_stations.csv",
                        "Download CSV", "text/csv"
                    ),
                    unsafe_allow_html=True,
                )
            else:
                st.warning("No stations to export — add some in Multi-Channel.")
        st.markdown("</div>", unsafe_allow_html=True)

    # ── PDF ───────────────────────────────────────────────────────────────────
    with pdf_col:
        st.markdown('<div class="glass-card">', unsafe_allow_html=True)
        st.markdown("**📄 Full PDF Report**")
        st.markdown("Comprehensive analysis report with tables and interference summary.")
        if st.button("📥 Generate PDF", use_container_width=True):
            collisions = detector.detect_collisions()
            pdf_bytes, err = rg.generate_pdf_report(
                am_params=am_params,
                fm_params=fm_params,
                stations=detector.stations,
                collisions=collisions,
            )
            if err:
                st.error(err)
            elif pdf_bytes:
                st.markdown(
                    _download_link(
                        pdf_bytes, "spectrum_report.pdf",
                        "Download PDF", "application/pdf"
                    ),
                    unsafe_allow_html=True,
                )
                st.success("PDF ready!")
        st.markdown("</div>", unsafe_allow_html=True)

    # ── PNG ───────────────────────────────────────────────────────────────────
    with png_col:
        st.markdown('<div class="glass-card">', unsafe_allow_html=True)
        st.markdown("**🖼️ Graph PNG Export**")
        st.markdown("Save the AM or FM analysis graph as a high-resolution PNG image.")
        which = st.selectbox("Figure", ["AM Analysis", "FM Analysis"], key="png_sel")
        if st.button("📥 Export PNG", use_container_width=True):
            fig_to_save = (
                st.session_state.am_fig if which == "AM Analysis"
                else st.session_state.fm_fig
            )
            if fig_to_save is None:
                st.warning(f"Generate the {which} first.")
            else:
                img_bytes = rg.fig_to_png_bytes(fig_to_save)
                if img_bytes:
                    st.markdown(
                        _download_link(
                            img_bytes, "spectrum_graph.png",
                            "Download PNG", "image/png"
                        ),
                        unsafe_allow_html=True,
                    )
                else:
                    st.warning(
                        "PNG export requires kaleido.\n"
                        "Run:  pip install kaleido"
                    )
        st.markdown("</div>", unsafe_allow_html=True)

    # ── Session summary ───────────────────────────────────────────────────────
    st.markdown("<br>", unsafe_allow_html=True)
    st.markdown('<div class="glass-card">', unsafe_allow_html=True)
    st.markdown("**📊 Current Session Summary**")

    s1, s2, s3, s4 = st.columns(4)
    s1.metric("Active Stations", len(detector.stations))
    s2.metric("Collisions", len(detector.detect_collisions()))
    s3.metric(
        "AM Bandwidth",
        f"{am_params['bandwidth']} Hz" if am_params else "N/A",
    )
    s4.metric(
        "FM Carson BW",
        f"{fm_params['carsons_bw']} Hz" if fm_params else "N/A",
    )

    if detector.stations:
        st.markdown("<br>")
        st.dataframe(
            rg.generate_csv(detector.stations), use_container_width=True, hide_index=True
        )
    st.markdown("</div>", unsafe_allow_html=True)
