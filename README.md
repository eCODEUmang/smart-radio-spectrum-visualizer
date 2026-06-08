# 📡 Smart Radio Spectrum Visualizer

[![Open in Streamlit](https://static.streamlit.io/badges/streamlit_badge_black_white.svg)](https://smart-radio-spectrum-visualizer-njnp7qg4ccrildjayimh74.streamlit.app)
[![Python](https://img.shields.io/badge/Python-3.9%2B-blue?logo=python)](https://python.org)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)

An interactive engineering dashboard for simulating, analysing, and visualising radio spectrum allocation and analog communication systems — built with Python, Streamlit, NumPy, SciPy, and Plotly.

> 🚀 **Live App: [https://smart-radio-spectrum-visualizer-njnp7qg4ccrildjayimh74.streamlit.app](https://smart-radio-spectrum-visualizer-njnp7qg4ccrildjayimh74.streamlit.app)**

---

## Features

| Module | Description |
|--------|-------------|
| **Spectrum Analyzer** | Live frequency spectrum dashboard with KPIs and noise floor |
| **AM Simulation** | DSB-LC amplitude modulation — waveform, FFT, sideband calculator |
| **FM Simulation** | Frequency modulation with Carson's Rule bandwidth and Bessel analysis |
| **Multi-Channel** | Add / remove radio stations; visualise combined spectrum |
| **Interference Detection** | Automatic collision detection with overlap measurement |
| **Noise Simulation** | AWGN noise addition with SNR control and waveform comparison |
| **Education** | Inline theory cards — AM, FM, sidebands, interference, spectrum efficiency |
| **Report Generator** | Export PDF report, CSV station table, PNG graph |

---

## Project Structure

```
SMART RADIO SPECTRUM VISUALIZER/
├── app.py                    # Streamlit entry point — all 8 pages
├── requirements.txt          # Python dependencies
├── README.md                 # This file
└── src/
    ├── __init__.py
    ├── signal_generator.py   # AMSignalGenerator, FMSignalGenerator
    ├── interference.py       # RadioStation, InterferenceDetector
    ├── noise.py              # NoiseSimulator (AWGN, SNR measurement)
    ├── visualizer.py         # Plotly chart factory functions
    ├── education.py          # TOPICS dict, FREQ_TABLE constant
    └── report_generator.py   # PDF (reportlab), CSV (pandas), PNG (kaleido)
```

---

## Quick Start

### 1. Clone / copy the project

```bash
cd "SMART RADIO SPECTRUM VISUALIZER"
```

### 2. Create a virtual environment (recommended)

```bash
python -m venv venv
# Windows
venv\Scripts\activate
# macOS / Linux
source venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

> **Note on kaleido** (PNG export): on some systems you may need to install it separately:
> ```bash
> pip install kaleido
> ```

### 4. Run the app

```bash
streamlit run app.py
```

The app opens at `http://localhost:8501` in your browser.

---

## Module Reference

### `src/signal_generator.py`

```python
from src.signal_generator import AMSignalGenerator, FMSignalGenerator

# AM
gen = AMSignalGenerator(carrier_freq=1000, message_freq=100, modulation_index=0.5)
t, message, carrier, am_signal = gen.generate()
bw = gen.get_bandwidth()          # 200 Hz
sidebands = gen.get_sidebands()   # {carrier, upper_sideband, lower_sideband}

# FM
gen = FMSignalGenerator(carrier_freq=1000, message_freq=50, freq_deviation=200)
t, message, fm_signal = gen.generate()
bw_carsons = gen.get_bandwidth_carsons()   # Carson's Rule: 500 Hz
bw_bessel  = gen.get_bandwidth_bessel()    # Exact Bessel-function result
beta = gen.modulation_index                 # 4.0 (wideband)
```

### `src/interference.py`

```python
from src.interference import RadioStation, InterferenceDetector

det = InterferenceDetector()
det.add_station(RadioStation("FM 95.5", center_freq=955, bandwidth=200))
det.add_station(RadioStation("FM 96.0", center_freq=960, bandwidth=200))

collisions = det.detect_collisions()
# [{'station1': 'FM 95.5', 'station2': 'FM 96.0', 'overlap_hz': 95.0, 'midpoint': 957.5}]

freqs, spectrum = det.generate_spectrum((800, 1100))
```

### `src/noise.py`

```python
from src.noise import NoiseSimulator

noisy, noise = NoiseSimulator.add_awgn(clean_signal, snr_db=20)
measured_snr = NoiseSimulator.calculate_snr(clean_signal, noisy)
```

### `src/report_generator.py`

```python
from src.report_generator import ReportGenerator

rg = ReportGenerator()
df = rg.generate_csv(stations)                       # pandas DataFrame
pdf_bytes, err = rg.generate_pdf_report(am_params, fm_params, stations, collisions)
png_bytes = rg.fig_to_png_bytes(plotly_figure)       # requires kaleido
```

---

## Theory Reference

### Amplitude Modulation (AM)
```
s(t) = Ac · [1 + ma · m(t)] · cos(2π·fc·t)
Bandwidth = 2·fm
Power efficiency η = ma² / (2 + ma²)
```

### Frequency Modulation (FM)
```
s(t) = Ac · cos(2π·fc·t + 2π·kf · ∫m(τ)dτ)
Carson's Rule: BW ≈ 2·(Δf + fm)
Modulation index β = Δf / fm
```

### Shannon Capacity
```
C = B · log₂(1 + SNR)   [bits/second]
```

---

## Dependencies

| Package | Purpose |
|---------|---------|
| `streamlit` | Web UI framework |
| `numpy` | Signal array operations |
| `scipy` | Bessel functions, Gaussian smoothing |
| `plotly` | Interactive charts |
| `pandas` | Data frames, CSV export |
| `reportlab` | PDF report generation |
| `kaleido` | Static PNG export from Plotly |

---

## License

This project is provided for educational and engineering simulation purposes.
