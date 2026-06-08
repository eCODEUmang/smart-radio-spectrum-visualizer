"""
noise.py
--------
AWGN and noise floor simulation utilities.

Functions / Classes
-------------------
NoiseSimulator  – Static helpers for adding noise, measuring SNR,
                  and generating a synthetic noise floor spectrum.
"""

import numpy as np
from scipy.ndimage import gaussian_filter1d


class NoiseSimulator:
    """
    Collection of static methods for noise simulation and SNR analysis.

    All methods operate on NumPy arrays and are stateless — no instantiation
    is required (use the class directly as a namespace).
    """

    # ── AWGN ─────────────────────────────────────────────────────────────────

    @staticmethod
    def add_awgn(signal: np.ndarray, snr_db: float):
        """
        Add Additive White Gaussian Noise (AWGN) to a signal.

        The noise power is calculated relative to the signal power so that
        the resulting SNR matches the requested value.

        Parameters
        ----------
        signal : ndarray  Clean input signal
        snr_db : float    Target signal-to-noise ratio in dB

        Returns
        -------
        noisy_signal : ndarray  Signal + noise
        noise        : ndarray  The noise component alone
        """
        snr_linear = 10.0 ** (snr_db / 10.0)
        signal_power = float(np.mean(signal ** 2))

        # Avoid division by zero for silent signals
        if signal_power == 0:
            noise = np.zeros_like(signal)
            return signal.copy(), noise

        noise_power = signal_power / snr_linear
        noise = np.random.normal(0.0, np.sqrt(noise_power), size=signal.shape)
        return signal + noise, noise

    @staticmethod
    def calculate_snr(
        clean_signal: np.ndarray, noisy_signal: np.ndarray
    ) -> float:
        """
        Measure SNR in dB from a known clean reference.

        Parameters
        ----------
        clean_signal : ndarray  The original noise-free signal
        noisy_signal : ndarray  The degraded (noisy) version

        Returns
        -------
        SNR in dB (inf if no noise present)
        """
        noise = noisy_signal - clean_signal
        signal_power = float(np.mean(clean_signal ** 2))
        noise_power = float(np.mean(noise ** 2))

        if noise_power == 0:
            return float("inf")
        if signal_power == 0:
            return float("-inf")

        return 10.0 * np.log10(signal_power / noise_power)

    # ── Noise floor ───────────────────────────────────────────────────────────

    @staticmethod
    def generate_noise_floor(
        freq_range: tuple = (0, 5000),
        noise_floor_dbm: float = -120.0,
        num_points: int = 1000,
        smoothing_sigma: float = 3.0,
    ):
        """
        Generate a realistic noise floor spectrum (dBm).

        The floor has small random fluctuations typical of a spectrum analyser
        display, smoothed with a Gaussian kernel.

        Parameters
        ----------
        freq_range      : (f_min, f_max) in Hz
        noise_floor_dbm : Mean noise floor power in dBm
        num_points      : Number of frequency bins
        smoothing_sigma : Gaussian smoothing σ (bins)

        Returns
        -------
        freqs : ndarray  Frequency axis (Hz)
        floor : ndarray  Noise power (dBm)
        """
        freqs = np.linspace(freq_range[0], freq_range[1], num_points)
        raw = noise_floor_dbm + 4.0 * np.random.randn(num_points)
        floor = gaussian_filter1d(raw, sigma=smoothing_sigma)
        return freqs, floor

    # ── Quality label ─────────────────────────────────────────────────────────

    @staticmethod
    def quality_label(snr_db: float) -> str:
        """Return a human-readable quality string for a given SNR."""
        if snr_db > 30:
            return "Excellent"
        if snr_db > 20:
            return "Good"
        if snr_db > 10:
            return "Fair"
        if snr_db > 0:
            return "Poor"
        return "Very Poor"
