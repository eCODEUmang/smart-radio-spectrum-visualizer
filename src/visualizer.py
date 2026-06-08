"""
visualizer.py
-------------
Plotly figure factory functions for the Radio Spectrum Visualizer.

All figures use a consistent futuristic dark theme (DARK_THEME dict).
Each function accepts pre-computed NumPy arrays and returns a go.Figure
ready to pass to st.plotly_chart().

Functions
---------
apply_dark_theme        – Apply colour scheme + layout to any figure
plot_am_analysis        – 2×2 subplot: message / carrier / AM signal / FFT
plot_fm_analysis        – 1×3 subplot: message / FM signal / spectrum
plot_spectrum_dashboard – Multi-channel spectrum with vrect channel markers
plot_noise_comparison   – 2×2 subplot: clean vs noisy waveforms and spectra
plot_real_time_spectrum – Single-panel live spectrum with noise floor
"""

import numpy as np
import plotly.graph_objects as go
from plotly.subplots import make_subplots
from typing import List, Optional


# ─── Colour palette ───────────────────────────────────────────────────────────
DARK_THEME = {
    "bg":        "#0a0e1a",
    "paper_bg":  "#0d1117",
    "grid":      "#1a2035",
    "text":      "#d0daf0",
    "axis_line": "#1e3a5f",
    "green":     "#00ff88",
    "blue":      "#0088ff",
    "orange":    "#ff6600",
    "red":       "#ff3366",
    "yellow":    "#ffdd00",
    "cyan":      "#00e5ff",
    "purple":    "#cc44ff",
    "font":      "Courier New, monospace",
}

# Cycle for multi-station colouring
STATION_COLORS = [
    DARK_THEME["blue"],
    DARK_THEME["orange"],
    DARK_THEME["cyan"],
    DARK_THEME["yellow"],
    DARK_THEME["purple"],
    DARK_THEME["green"],
]


# ─── Theme helper ─────────────────────────────────────────────────────────────

def apply_dark_theme(fig: go.Figure, title: str = "") -> go.Figure:
    """
    Apply the futuristic dark theme to *fig* in-place and return it.

    Parameters
    ----------
    fig   : Plotly Figure to style
    title : Optional chart title
    """
    axis_style = dict(
        gridcolor=DARK_THEME["grid"],
        linecolor=DARK_THEME["axis_line"],
        tickcolor=DARK_THEME["text"],
        tickfont=dict(color=DARK_THEME["text"], family=DARK_THEME["font"], size=10),
        zerolinecolor=DARK_THEME["grid"],
        showgrid=True,
    )
    fig.update_layout(
        title=dict(
            text=title,
            font=dict(color=DARK_THEME["green"], family=DARK_THEME["font"], size=15),
            x=0.5,
            xanchor="center",
        ),
        paper_bgcolor=DARK_THEME["paper_bg"],
        plot_bgcolor=DARK_THEME["bg"],
        font=dict(color=DARK_THEME["text"], family=DARK_THEME["font"]),
        margin=dict(l=60, r=20, t=55, b=50),
        legend=dict(
            bgcolor="rgba(13,17,35,0.7)",
            bordercolor=DARK_THEME["axis_line"],
            borderwidth=1,
            font=dict(color=DARK_THEME["text"], size=10),
        ),
    )
    # Apply axis style to all subplots
    fig.update_xaxes(**axis_style)
    fig.update_yaxes(**axis_style)
    # Subplot titles colour
    for annotation in fig.layout.annotations:
        annotation.font.color = DARK_THEME["text"]
        annotation.font.size = 11
    return fig


# ─── AM analysis ──────────────────────────────────────────────────────────────

def plot_am_analysis(
    t: np.ndarray,
    message: np.ndarray,
    carrier: np.ndarray,
    am_signal: np.ndarray,
    fft_freq: np.ndarray,
    fft_mag: np.ndarray,
) -> go.Figure:
    """
    2×2 subplot figure showing AM signal components.

    Panels: message waveform | carrier waveform | AM waveform | FFT spectrum
    """
    fig = make_subplots(
        rows=2, cols=2,
        subplot_titles=[
            "Message Signal", "Carrier Signal",
            "AM Modulated Signal", "FFT Spectrum",
        ],
        vertical_spacing=0.16,
        horizontal_spacing=0.10,
    )

    t_ms = t * 1000  # convert to milliseconds for readability

    # Panel 1 – message
    fig.add_trace(
        go.Scatter(x=t_ms, y=message, name="Message",
                   line=dict(color=DARK_THEME["green"], width=1.5)),
        row=1, col=1,
    )
    # Panel 2 – carrier
    fig.add_trace(
        go.Scatter(x=t_ms, y=carrier, name="Carrier",
                   line=dict(color=DARK_THEME["blue"], width=1.0)),
        row=1, col=2,
    )
    # Panel 3 – AM signal
    fig.add_trace(
        go.Scatter(x=t_ms, y=am_signal, name="AM Signal",
                   line=dict(color=DARK_THEME["orange"], width=1.5)),
        row=2, col=1,
    )
    # Panel 4 – FFT
    fig.add_trace(
        go.Scatter(
            x=fft_freq, y=fft_mag, name="FFT",
            line=dict(color=DARK_THEME["red"], width=2.0),
            fill="tozeroy", fillcolor="rgba(255,51,102,0.12)",
        ),
        row=2, col=2,
    )

    # Axis labels
    for row, col, xlabel in [
        (1, 1, "Time (ms)"), (1, 2, "Time (ms)"),
        (2, 1, "Time (ms)"), (2, 2, "Frequency (Hz)"),
    ]:
        fig.update_xaxes(title_text=xlabel, row=row, col=col,
                         title_font=dict(size=10))
    for row, col in [(1, 1), (1, 2), (2, 1)]:
        fig.update_yaxes(title_text="Amplitude", row=row, col=col,
                         title_font=dict(size=10))
    fig.update_yaxes(title_text="Magnitude", row=2, col=2, title_font=dict(size=10))

    apply_dark_theme(fig, "AM Signal Analysis")
    fig.update_layout(height=580, showlegend=False)
    return fig


# ─── FM analysis ──────────────────────────────────────────────────────────────

def plot_fm_analysis(
    t: np.ndarray,
    message: np.ndarray,
    fm_signal: np.ndarray,
    fft_freq: np.ndarray,
    fft_mag: np.ndarray,
    bandwidth: float,
) -> go.Figure:
    """
    1×3 subplot: message | FM waveform | spectrum with Carson's BW marker.
    """
    fig = make_subplots(
        rows=1, cols=3,
        subplot_titles=["Message Signal", "FM Modulated Signal", "FM Spectrum"],
        horizontal_spacing=0.08,
    )

    t_ms = t * 1000

    fig.add_trace(
        go.Scatter(x=t_ms, y=message, name="Message",
                   line=dict(color=DARK_THEME["green"], width=1.5)),
        row=1, col=1,
    )
    fig.add_trace(
        go.Scatter(x=t_ms, y=fm_signal, name="FM Signal",
                   line=dict(color=DARK_THEME["blue"], width=1.0)),
        row=1, col=2,
    )
    fig.add_trace(
        go.Scatter(
            x=fft_freq, y=fft_mag, name="Spectrum",
            line=dict(color=DARK_THEME["orange"], width=2.0),
            fill="tozeroy", fillcolor="rgba(255,102,0,0.12)",
        ),
        row=1, col=3,
    )

    # Bandwidth marker — find dominant frequency bin
    if len(fft_mag) > 0:
        peak_idx = int(np.argmax(fft_mag))
        fc_est = fft_freq[peak_idx]
        fig.add_vrect(
            x0=fc_est - bandwidth / 2,
            x1=fc_est + bandwidth / 2,
            fillcolor="rgba(0,136,255,0.08)",
            line_color=DARK_THEME["blue"],
            line_dash="dash",
            line_width=1.5,
            annotation_text=f"BW={bandwidth:.0f} Hz",
            annotation_position="top right",
            annotation=dict(font=dict(color=DARK_THEME["blue"], size=10)),
            row=1, col=3,
        )

    for col, xlabel in [(1, "Time (ms)"), (2, "Time (ms)"), (3, "Frequency (Hz)")]:
        fig.update_xaxes(title_text=xlabel, row=1, col=col, title_font=dict(size=10))
    fig.update_yaxes(title_text="Amplitude", row=1, col=1, title_font=dict(size=10))
    fig.update_yaxes(title_text="Magnitude", row=1, col=3, title_font=dict(size=10))

    apply_dark_theme(fig, "FM Signal Analysis — Carson's Rule")
    fig.update_layout(height=420, showlegend=False)
    return fig


# ─── Multi-channel spectrum dashboard ─────────────────────────────────────────

def plot_spectrum_dashboard(
    freqs: np.ndarray,
    spectrum: np.ndarray,
    stations=None,
    collisions=None,
) -> go.Figure:
    """
    Full-width spectrum panel with per-station channel markers.

    Parameters
    ----------
    freqs      : Frequency axis (Hz)
    spectrum   : Combined power spectrum (linear)
    stations   : List of RadioStation objects (optional)
    collisions : List of collision dicts from InterferenceDetector (optional)
    """
    fig = go.Figure()

    # Convert linear spectrum to dBm (avoid log of zero)
    spectrum_db = 20.0 * np.log10(np.maximum(spectrum, 1e-10))

    # Add light noise floor variation for realism
    noise_floor = -115 + 3 * np.random.randn(len(freqs))
    combined = np.maximum(spectrum_db, noise_floor)

    fig.add_trace(
        go.Scatter(
            x=freqs, y=combined,
            line=dict(color=DARK_THEME["green"], width=1.8),
            fill="tozeroy",
            fillcolor="rgba(0,255,136,0.04)",
            name="Spectrum",
        )
    )

    colliding_names = set()
    if collisions:
        for c in collisions:
            colliding_names.add(c["station1"])
            colliding_names.add(c["station2"])

    if stations:
        for i, station in enumerate(stations):
            color = STATION_COLORS[i % len(STATION_COLORS)]
            is_colliding = station.name in colliding_names

            r, g, b = (
                int(color[1:3], 16),
                int(color[3:5], 16),
                int(color[5:7], 16),
            )
            fill_alpha = 0.14 if is_colliding else 0.07
            border_color = DARK_THEME["red"] if is_colliding else color

            fig.add_vrect(
                x0=station.lower_freq,
                x1=station.upper_freq,
                fillcolor=f"rgba(255,51,102,{fill_alpha})"
                if is_colliding
                else f"rgba({r},{g},{b},{fill_alpha})",
                line_color=border_color,
                line_width=1.8,
                line_dash="dot" if is_colliding else "solid",
                annotation_text=station.name,
                annotation_position="top",
                annotation=dict(
                    font=dict(color=border_color, size=10, family=DARK_THEME["font"])
                ),
            )

    fig.update_xaxes(title_text="Frequency (Hz)")
    fig.update_yaxes(title_text="Power (dBm)", range=[-130, 10])
    apply_dark_theme(fig, "Multi-Channel Spectrum Analyzer")
    fig.update_layout(height=480, showlegend=False)
    return fig


# ─── Noise comparison ─────────────────────────────────────────────────────────

def plot_noise_comparison(
    t: np.ndarray,
    clean_signal: np.ndarray,
    noisy_signal: np.ndarray,
    fft_freq: np.ndarray,
    clean_fft: np.ndarray,
    noisy_fft: np.ndarray,
) -> go.Figure:
    """
    2×2 subplot: clean waveform | noisy waveform | clean FFT | noisy FFT.
    """
    fig = make_subplots(
        rows=2, cols=2,
        subplot_titles=[
            "Clean Signal", "Noisy Signal",
            "Clean Spectrum", "Noisy Spectrum",
        ],
        vertical_spacing=0.16,
        horizontal_spacing=0.10,
    )

    t_ms = t * 1000

    fig.add_trace(
        go.Scatter(x=t_ms, y=clean_signal, name="Clean",
                   line=dict(color=DARK_THEME["green"], width=1.5)),
        row=1, col=1,
    )
    fig.add_trace(
        go.Scatter(x=t_ms, y=noisy_signal, name="Noisy",
                   line=dict(color=DARK_THEME["red"], width=1.0)),
        row=1, col=2,
    )
    fig.add_trace(
        go.Scatter(
            x=fft_freq, y=clean_fft, name="Clean FFT",
            line=dict(color=DARK_THEME["green"], width=2.0),
            fill="tozeroy", fillcolor="rgba(0,255,136,0.15)",
        ),
        row=2, col=1,
    )
    fig.add_trace(
        go.Scatter(
            x=fft_freq, y=noisy_fft, name="Noisy FFT",
            line=dict(color=DARK_THEME["red"], width=2.0),
            fill="tozeroy", fillcolor="rgba(255,51,102,0.15)",
        ),
        row=2, col=2,
    )

    for row, col, xlabel in [
        (1, 1, "Time (ms)"), (1, 2, "Time (ms)"),
        (2, 1, "Frequency (Hz)"), (2, 2, "Frequency (Hz)"),
    ]:
        fig.update_xaxes(title_text=xlabel, row=row, col=col, title_font=dict(size=10))
    for row, col in [(1, 1), (1, 2)]:
        fig.update_yaxes(title_text="Amplitude", row=row, col=col, title_font=dict(size=10))
    for row, col in [(2, 1), (2, 2)]:
        fig.update_yaxes(title_text="Magnitude", row=row, col=col, title_font=dict(size=10))

    apply_dark_theme(fig, "Signal vs AWGN Noise Analysis")
    fig.update_layout(height=560, showlegend=False)
    return fig


# ─── Real-time spectrum (live dashboard) ─────────────────────────────────────

def plot_real_time_spectrum(
    freqs: np.ndarray,
    spectrum_db: np.ndarray,
    noise_floor_db: float = -115.0,
    title: str = "Live Spectrum Analyzer",
) -> go.Figure:
    """
    Single-panel spectrum with noise floor reference line.

    Parameters
    ----------
    freqs          : Frequency axis (Hz)
    spectrum_db    : Power in dBm at each frequency bin
    noise_floor_db : Noise floor level for reference line (dBm)
    title          : Figure title string
    """
    fig = go.Figure()

    fig.add_trace(
        go.Scatter(
            x=freqs, y=spectrum_db,
            mode="lines",
            line=dict(color=DARK_THEME["green"], width=1.8),
            fill="tozeroy",
            fillcolor="rgba(0,255,136,0.05)",
            name="Spectrum",
        )
    )

    # Noise floor reference line
    fig.add_hline(
        y=noise_floor_db,
        line=dict(color=DARK_THEME["blue"], width=1, dash="dash"),
        annotation_text=f"Noise Floor {noise_floor_db} dBm",
        annotation_position="right",
        annotation=dict(font=dict(color=DARK_THEME["blue"], size=10)),
    )

    fig.update_xaxes(title_text="Frequency (Hz)")
    fig.update_yaxes(title_text="Power (dBm)", range=[-130, 10])
    apply_dark_theme(fig, title)
    fig.update_layout(height=440, showlegend=False)
    return fig
