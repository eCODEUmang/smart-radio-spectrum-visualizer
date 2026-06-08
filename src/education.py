"""
education.py
------------
Static educational content for the Radio Spectrum Visualizer.

TOPICS  : dict mapping topic name → content dict
FREQ_TABLE : list of tuples for frequency band quick-reference
"""

# ── Topic definitions ──────────────────────────────────────────────────────────
TOPICS = {
    "Amplitude Modulation (AM)": {
        "icon": "📻",
        "intro": (
            "Amplitude Modulation (AM) is one of the oldest and simplest forms of "
            "radio modulation. The **amplitude** of the carrier wave is varied in "
            "proportion to the instantaneous value of the message signal while the "
            "carrier frequency remains constant."
        ),
        "math": (
            "**Signal equation:**\n\n"
            "$$s_{AM}(t) = A_c\\,[1 + m_a \\cdot m(t)]\\,\\cos(2\\pi f_c t)$$\n\n"
            "| Symbol | Meaning |\n"
            "|--------|---------|\n"
            "| $A_c$  | Carrier amplitude |\n"
            "| $f_c$  | Carrier frequency (Hz) |\n"
            "| $m(t)$ | Normalised message signal |\n"
            "| $m_a$  | Modulation index (0 ≤ mₐ ≤ 1) |\n\n"
            "**Bandwidth:** $BW = 2 f_m$"
        ),
        "properties": [
            "Bandwidth = 2 × message frequency",
            "Simple envelope-detector demodulation",
            "Susceptible to amplitude-based noise and fading",
            "Used in AM broadcasting (535–1705 kHz) and aviation VHF comms",
        ],
        "advantages": "Very simple receiver design; low-cost hardware; wide geographic coverage.",
        "disadvantages": "Poor noise immunity; power wasted in carrier (efficiency ≤ 33 %); bandwidth-inefficient vs digital modes.",
    },
    "Frequency Modulation (FM)": {
        "icon": "🎵",
        "intro": (
            "Frequency Modulation (FM) varies the **instantaneous frequency** of "
            "the carrier in proportion to the message amplitude.  The carrier "
            "amplitude stays constant, making FM inherently more resistant to "
            "amplitude noise than AM."
        ),
        "math": (
            "**Signal equation:**\n\n"
            "$$s_{FM}(t) = A_c\\,\\cos\\!\\left(2\\pi f_c t "
            "+ 2\\pi k_f \\int_0^t m(\\tau)\\,d\\tau\\right)$$\n\n"
            "| Symbol | Meaning |\n"
            "|--------|---------|\n"
            "| $k_f$    | Frequency sensitivity (Hz/V) |\n"
            "| $\\Delta f$ | Peak frequency deviation (Hz) |\n"
            "| $\\beta = \\Delta f / f_m$ | Modulation index |\n\n"
            "**Carson's Rule:** $BW \\approx 2(\\Delta f + f_m)$"
        ),
        "properties": [
            "Carson's Rule: BW = 2(Δf + fm)",
            "Constant envelope → efficient power amplifiers",
            "Narrowband FM (β < 0.5): BW ≈ 2fm",
            "Wideband FM (β > 0.5): multiple significant Bessel sidebands",
            "Used in FM broadcasting (87.5–108 MHz) and TV audio",
        ],
        "advantages": "Superior noise immunity; better audio fidelity; constant power envelope.",
        "disadvantages": "Wider bandwidth than AM; more complex receiver circuitry needed.",
    },
    "Sidebands": {
        "icon": "〰️",
        "intro": (
            "When a carrier is modulated, new frequency components called **sidebands** "
            "appear on either side of the carrier.  The sidebands carry the actual "
            "information content—the carrier itself carries no information in AM."
        ),
        "math": (
            "**AM single-tone expansion:**\n\n"
            "$$s_{AM}(t) = A_c\\cos(2\\pi f_c t)"
            "+ \\tfrac{A_c m_a}{2}\\cos(2\\pi(f_c+f_m)t)"
            "+ \\tfrac{A_c m_a}{2}\\cos(2\\pi(f_c-f_m)t)$$\n\n"
            "| Component | Frequency |\n"
            "|-----------|----------|\n"
            "| Carrier   | $f_c$        |\n"
            "| Upper Sideband (USB) | $f_c + f_m$ |\n"
            "| Lower Sideband (LSB) | $f_c - f_m$ |\n\n"
            "**SSB efficiency:** Transmitting one sideband halves the required bandwidth."
        ),
        "properties": [
            "DSB-LC: both sidebands + carrier (standard AM broadcast)",
            "DSB-SC: both sidebands, suppressed carrier (3 dB power saving)",
            "SSB: single sideband — 50 % bandwidth reduction",
            "VSB: vestigial sideband — used in analogue TV",
        ],
        "advantages": "SSB reduces bandwidth by 50 % and improves power efficiency dramatically.",
        "disadvantages": "SSB/DSB-SC require synchronous (coherent) demodulation — more complex receivers.",
    },
    "Interference": {
        "icon": "⚡",
        "intro": (
            "Radio Frequency Interference (RFI) occurs when two or more signals "
            "occupy the same or overlapping frequency bands simultaneously, "
            "degrading the quality of one or both transmissions."
        ),
        "math": (
            "**Carrier-to-Interference Ratio:**\n\n"
            "$$CIR = 10\\log_{10}\\!\\left(\\frac{P_c}{P_i}\\right) \\text{ dB}$$\n\n"
            "| Service | Min CIR for acceptable quality |\n"
            "|---------|-------------------------------|\n"
            "| FM Radio | ≥ 30 dB |\n"
            "| AM Radio | ≥ 20 dB |\n"
            "| DVB-T (TV) | ≥ 15–35 dB (depends on modulation) |\n\n"
            "**Guard Band:** Frequency gap left between channels to reduce adjacent-channel interference."
        ),
        "properties": [
            "Co-channel: same frequency reused too close in space",
            "Adjacent-channel: energy from wide-deviation FM leaks into neighbour",
            "Intermodulation: non-linear mixing creates spurious products",
            "Guard bands are intentionally wasted spectrum to prevent overlap",
        ],
        "advantages": "N/A — interference is always undesirable and must be mitigated.",
        "disadvantages": "Reduces usable capacity; degrades audio/data quality; can prevent reception entirely.",
    },
    "Spectrum Efficiency": {
        "icon": "📊",
        "intro": (
            "**Spectral efficiency** quantifies how much information (or how many users) "
            "a given amount of radio spectrum can support.  Maximising it is central "
            "to modern wireless engineering as spectrum is a finite, licensed resource."
        ),
        "math": (
            "**Spectral efficiency:**\n\n"
            "$$\\eta = \\frac{R_b}{B} \\text{ (bits/s/Hz)}$$\n\n"
            "**Shannon's Channel Capacity:**\n\n"
            "$$C = B \\log_2(1 + \\text{SNR})$$\n\n"
            "| Modulation | Typical η |\n"
            "|------------|-----------|\n"
            "| Analogue AM | ~0.5 b/s/Hz |\n"
            "| Analogue FM | ~1 b/s/Hz |\n"
            "| QPSK        | 2 b/s/Hz |\n"
            "| 16-QAM      | 4 b/s/Hz |\n"
            "| 64-QAM      | 6 b/s/Hz |\n"
            "| 5G NR (256-QAM MIMO) | >10 b/s/Hz |"
        ),
        "properties": [
            "Higher-order QAM packs more bits per symbol — requires better SNR",
            "OFDM divides wideband channel into narrow orthogonal sub-carriers",
            "MIMO uses multiple antennas to multiply capacity (spatial multiplexing)",
            "Cognitive radio dynamically reuses unused ('white space') spectrum",
        ],
        "advantages": "Higher efficiency allows more users, higher data rates, or narrower allocations.",
        "disadvantages": "High-efficiency schemes are fragile at low SNR; require sophisticated hardware.",
    },
}


# ── Frequency band reference table ────────────────────────────────────────────
FREQ_TABLE = [
    ("ELF",  "3–30 Hz",        "Submarine comms",              "Thousands of km"),
    ("SLF",  "30–300 Hz",      "Submarine comms",              "Thousands of km"),
    ("ULF",  "300 Hz–3 kHz",   "Mine comms, seismology",       "~1000 km"),
    ("VLF",  "3–30 kHz",       "Naval navigation, time signals","~1000 km"),
    ("LF",   "30–300 kHz",     "AM longwave, LORAN",           "~2000 km"),
    ("MF",   "300 kHz–3 MHz",  "AM broadcast, maritime",       "~500 km"),
    ("HF",   "3–30 MHz",       "Shortwave, amateur, CB",       "Global (ionosphere)"),
    ("VHF",  "30–300 MHz",     "FM radio, TV, aviation",       "~100 km (line-of-sight)"),
    ("UHF",  "300 MHz–3 GHz",  "TV, cellular, WiFi, GPS",      "~50 km"),
    ("SHF",  "3–30 GHz",       "Satellite, radar, 5G mm-wave", "~10 km"),
    ("EHF",  "30–300 GHz",     "Millimetre-wave, 6G research", "~1 km"),
]
