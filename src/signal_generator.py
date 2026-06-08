"""
signal_generator.py
-------------------
AM and FM signal generation with FFT analysis.

Classes
-------
SignalGenerator   – Base class: time vector, FFT helper
AMSignalGenerator – Amplitude Modulation signal + sideband info
FMSignalGenerator – Frequency Modulation signal + Carson's Rule bandwidth
"""

import numpy as np
from scipy.special import jn  # Bessel functions for exact FM bandwidth


class SignalGenerator:
    """Base signal generator — manages time axis and FFT computation."""

    def __init__(self, sample_rate: int = 44100, duration: float = 0.05):
        """
        Parameters
        ----------
        sample_rate : int   Samples per second (Hz)
        duration    : float Signal duration in seconds
        """
        self.sample_rate = sample_rate
        self.duration = duration
        self.t = np.linspace(
            0, duration, int(sample_rate * duration), endpoint=False
        )

    def compute_fft(self, signal: np.ndarray):
        """
        Compute single-sided FFT magnitude spectrum.

        Returns
        -------
        fft_freq : ndarray  Positive frequencies (Hz)
        fft_mag  : ndarray  Normalised magnitude
        """
        N = len(signal)
        fft_vals = np.fft.fft(signal)
        fft_freq = np.fft.fftfreq(N, d=1.0 / self.sample_rate)
        pos_mask = fft_freq >= 0
        # Two-sided → one-sided correction (×2 for non-DC bins)
        mag = np.abs(fft_vals[pos_mask]) * 2.0 / N
        return fft_freq[pos_mask], mag


# ─── Amplitude Modulation ─────────────────────────────────────────────────────

class AMSignalGenerator(SignalGenerator):
    """
    Generates a conventional DSB-LC (double-sideband large-carrier) AM signal.

    s(t) = Ac · [1 + ma · cos(2π·fm·t)] · cos(2π·fc·t)
    """

    def __init__(
        self,
        carrier_freq: float = 1000,
        message_freq: float = 100,
        modulation_index: float = 0.5,
        **kwargs,
    ):
        """
        Parameters
        ----------
        carrier_freq     : Carrier frequency fc (Hz)
        message_freq     : Message (audio) frequency fm (Hz)
        modulation_index : AM modulation index ma  (0 < ma ≤ 1 for no distortion)
        **kwargs         : Forwarded to SignalGenerator (sample_rate, duration)
        """
        super().__init__(**kwargs)
        self.carrier_freq = carrier_freq
        self.message_freq = message_freq
        self.modulation_index = modulation_index

    def generate(self):
        """
        Generate AM signal components.

        Returns
        -------
        t        : ndarray  Time axis (s)
        message  : ndarray  Baseband message signal
        carrier  : ndarray  Unmodulated carrier
        am_signal: ndarray  AM modulated signal
        """
        message = np.cos(2 * np.pi * self.message_freq * self.t)
        carrier = np.cos(2 * np.pi * self.carrier_freq * self.t)
        am_signal = (1.0 + self.modulation_index * message) * carrier
        return self.t, message, carrier, am_signal

    def get_bandwidth(self) -> float:
        """AM bandwidth = 2 × fm (Hz)."""
        return 2.0 * self.message_freq

    def get_sidebands(self) -> dict:
        """Return sideband and carrier frequencies."""
        return {
            "carrier": self.carrier_freq,
            "upper_sideband": self.carrier_freq + self.message_freq,
            "lower_sideband": self.carrier_freq - self.message_freq,
        }

    def power_efficiency(self) -> float:
        """
        Carrier power fraction carrying useful information.
        η = ma² / (2 + ma²)
        """
        ma = self.modulation_index
        return (ma ** 2) / (2.0 + ma ** 2)


# ─── Frequency Modulation ─────────────────────────────────────────────────────

class FMSignalGenerator(SignalGenerator):
    """
    Generates an FM signal using instantaneous phase integration.

    s(t) = Ac · cos(2π·fc·t + 2π·kf · ∫m(τ)dτ)
    """

    def __init__(
        self,
        carrier_freq: float = 1000,
        message_freq: float = 50,
        freq_deviation: float = 200,
        **kwargs,
    ):
        """
        Parameters
        ----------
        carrier_freq   : Carrier frequency fc (Hz)
        message_freq   : Message frequency fm (Hz)
        freq_deviation : Peak frequency deviation Δf (Hz)
        **kwargs       : Forwarded to SignalGenerator
        """
        super().__init__(**kwargs)
        self.carrier_freq = carrier_freq
        self.message_freq = message_freq
        self.freq_deviation = freq_deviation

    @property
    def modulation_index(self) -> float:
        """FM modulation index β = Δf / fm."""
        return self.freq_deviation / self.message_freq

    def generate(self):
        """
        Generate FM signal.

        Returns
        -------
        t        : ndarray  Time axis (s)
        message  : ndarray  Baseband message
        fm_signal: ndarray  FM modulated signal
        """
        message = np.cos(2 * np.pi * self.message_freq * self.t)
        # Integrate message for phase — use cumulative sum (Euler approximation)
        phase = (
            2 * np.pi * self.freq_deviation
            * np.cumsum(message) / self.sample_rate
        )
        fm_signal = np.cos(2 * np.pi * self.carrier_freq * self.t + phase)
        return self.t, message, fm_signal

    def get_bandwidth_carsons(self) -> float:
        """
        Carson's Rule approximation.
        BW ≈ 2 · (Δf + fm)
        """
        return 2.0 * (self.freq_deviation + self.message_freq)

    def get_bandwidth_bessel(self, threshold: float = 0.01) -> float:
        """
        Exact bandwidth via Bessel function coefficients.
        Include sidebands whose Jn(β) ≥ threshold.

        Parameters
        ----------
        threshold : Minimum significant Bessel coefficient (default 1 %)
        """
        beta = self.modulation_index
        max_n = 0
        for n in range(1, 50):
            if abs(jn(n, beta)) >= threshold:
                max_n = n
        return 2.0 * max_n * self.message_freq

    def instantaneous_frequency(self) -> np.ndarray:
        """Return instantaneous frequency deviation as array (Hz)."""
        message = np.cos(2 * np.pi * self.message_freq * self.t)
        return self.carrier_freq + self.freq_deviation * message
