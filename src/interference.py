"""
interference.py
---------------
Multi-channel radio spectrum management and interference detection.

Classes
-------
RadioStation        – Represents a single radio channel (name, frequency, bandwidth)
InterferenceDetector– Manages a collection of stations, detects collisions,
                      generates combined spectrum, and computes utilisation.
"""

import numpy as np
from dataclasses import dataclass, field
from typing import List, Dict, Optional


@dataclass
class RadioStation:
    """
    A single radio station / allocated channel.

    Attributes
    ----------
    name        : Human-readable identifier  (e.g. "FM 95.5")
    center_freq : Centre frequency in Hz
    bandwidth   : Channel bandwidth in Hz
    power       : Relative transmit power (linear, 1.0 = reference)
    color       : Hex colour for visualisation  (e.g. "#00ff88")
    """

    name: str
    center_freq: float
    bandwidth: float
    power: float = 1.0
    color: str = "#00ff88"

    # ── Derived frequency edges ──────────────────────────────────────────────
    @property
    def lower_freq(self) -> float:
        """Lower edge of channel (Hz)."""
        return self.center_freq - self.bandwidth / 2.0

    @property
    def upper_freq(self) -> float:
        """Upper edge of channel (Hz)."""
        return self.center_freq + self.bandwidth / 2.0

    # ── Overlap helpers ──────────────────────────────────────────────────────
    def overlaps_with(self, other: "RadioStation") -> bool:
        """Return True if this station overlaps with *other*."""
        return not (
            self.upper_freq <= other.lower_freq
            or self.lower_freq >= other.upper_freq
        )

    def overlap_hz(self, other: "RadioStation") -> float:
        """Return the overlap in Hz (0 if no overlap)."""
        if not self.overlaps_with(other):
            return 0.0
        return min(self.upper_freq, other.upper_freq) - max(
            self.lower_freq, other.lower_freq
        )

    def __str__(self) -> str:
        return (
            f"{self.name}  fc={self.center_freq:.1f} Hz  "
            f"BW={self.bandwidth:.1f} Hz  "
            f"[{self.lower_freq:.1f}–{self.upper_freq:.1f} Hz]"
        )


# ─────────────────────────────────────────────────────────────────────────────

class InterferenceDetector:
    """
    Manages a collection of RadioStation objects and provides:
      - Collision detection (pairwise overlap search)
      - Combined Gaussian spectrum generation
      - Spectrum utilisation metric
    """

    def __init__(self):
        self.stations: List[RadioStation] = []

    # ── Station management ───────────────────────────────────────────────────

    def add_station(self, station: RadioStation) -> None:
        """Add a station.  Raises ValueError on duplicate name."""
        if any(s.name == station.name for s in self.stations):
            raise ValueError(f"Station '{station.name}' already exists.")
        self.stations.append(station)

    def remove_station(self, name: str) -> bool:
        """Remove station by name.  Returns True if found and removed."""
        before = len(self.stations)
        self.stations = [s for s in self.stations if s.name != name]
        return len(self.stations) < before

    def clear(self) -> None:
        """Remove all stations."""
        self.stations.clear()

    def get_station(self, name: str) -> Optional[RadioStation]:
        """Return the station with given name, or None."""
        for s in self.stations:
            if s.name == name:
                return s
        return None

    # ── Interference analysis ────────────────────────────────────────────────

    def detect_collisions(self) -> List[Dict]:
        """
        Find all pairs of overlapping stations.

        Returns
        -------
        List of dicts with keys:
          station1   – name of first station
          station2   – name of second station
          overlap_hz – overlap width in Hz
          midpoint   – midpoint frequency of overlap region
        """
        collisions = []
        for i, s1 in enumerate(self.stations):
            for s2 in self.stations[i + 1 :]:
                overlap = s1.overlap_hz(s2)
                if overlap > 0:
                    mid = (
                        max(s1.lower_freq, s2.lower_freq)
                        + min(s1.upper_freq, s2.upper_freq)
                    ) / 2.0
                    collisions.append(
                        {
                            "station1": s1.name,
                            "station2": s2.name,
                            "overlap_hz": round(overlap, 2),
                            "midpoint": round(mid, 2),
                        }
                    )
        return collisions

    def colliding_station_names(self) -> set:
        """Return a set of station names involved in any collision."""
        names = set()
        for c in self.detect_collisions():
            names.add(c["station1"])
            names.add(c["station2"])
        return names

    # ── Spectrum generation ──────────────────────────────────────────────────

    def generate_spectrum(
        self,
        freq_range: tuple = (0, 5000),
        num_points: int = 2000,
    ):
        """
        Build a combined power spectrum from all stations using Gaussian envelopes.

        Parameters
        ----------
        freq_range : (f_min, f_max) in Hz
        num_points : Number of frequency bins

        Returns
        -------
        freqs    : ndarray  Frequency axis (Hz)
        spectrum : ndarray  Combined power (linear)
        """
        freqs = np.linspace(freq_range[0], freq_range[1], num_points)
        spectrum = np.zeros(num_points)

        for station in self.stations:
            # σ chosen so that ±3σ spans the full channel bandwidth
            sigma = station.bandwidth / 6.0
            if sigma <= 0:
                continue
            envelope = station.power * np.exp(
                -0.5 * ((freqs - station.center_freq) / sigma) ** 2
            )
            spectrum += envelope

        return freqs, spectrum

    # ── Utilisation metric ───────────────────────────────────────────────────

    def get_spectrum_efficiency(self, total_bandwidth: float) -> float:
        """
        Estimate spectrum utilisation as a percentage.

        Parameters
        ----------
        total_bandwidth : Total available bandwidth in Hz

        Returns
        -------
        Percentage (0–100)
        """
        if not self.stations or total_bandwidth <= 0:
            return 0.0
        used = sum(s.bandwidth for s in self.stations)
        return min(100.0, (used / total_bandwidth) * 100.0)

    def frequency_span(self) -> tuple:
        """Return (min_edge, max_edge) across all stations, or (0, 1000) if empty."""
        if not self.stations:
            return (0, 1000)
        return (
            min(s.lower_freq for s in self.stations),
            max(s.upper_freq for s in self.stations),
        )
