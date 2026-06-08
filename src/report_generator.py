"""
report_generator.py
-------------------
Export utilities: PDF report, CSV station table, PNG graph export.

Class
-----
ReportGenerator
    generate_csv()        – pandas DataFrame → CSV bytes
    generate_pdf_report() – reportlab PDF → bytes
    fig_to_png_bytes()    – plotly Figure → PNG bytes (requires kaleido)
"""

import io
import base64
from datetime import datetime
from typing import List, Optional, Tuple

import pandas as pd


class ReportGenerator:
    """
    Generates analysis reports in multiple formats.

    Attributes
    ----------
    timestamp : str  Formatted timestamp used in filenames / report headers
    """

    def __init__(self):
        self.timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    # ── CSV export ────────────────────────────────────────────────────────────

    def generate_csv(self, stations) -> pd.DataFrame:
        """
        Build a DataFrame of station parameters ready for CSV download.

        Parameters
        ----------
        stations : list of RadioStation

        Returns
        -------
        pd.DataFrame with columns:
            Station Name, Center Frequency (Hz), Bandwidth (Hz),
            Lower Frequency (Hz), Upper Frequency (Hz), Power (relative)
        """
        if not stations:
            return pd.DataFrame(
                columns=[
                    "Station Name", "Center Frequency (Hz)", "Bandwidth (Hz)",
                    "Lower Frequency (Hz)", "Upper Frequency (Hz)", "Power",
                ]
            )

        rows = []
        for s in stations:
            rows.append(
                {
                    "Station Name": s.name,
                    "Center Frequency (Hz)": s.center_freq,
                    "Bandwidth (Hz)": s.bandwidth,
                    "Lower Frequency (Hz)": s.lower_freq,
                    "Upper Frequency (Hz)": s.upper_freq,
                    "Power": s.power,
                }
            )
        return pd.DataFrame(rows)

    # ── PNG export ────────────────────────────────────────────────────────────

    def fig_to_png_bytes(self, fig) -> bytes:
        """
        Render a Plotly figure to PNG bytes.

        Requires the ``kaleido`` package (pip install kaleido).

        Parameters
        ----------
        fig : plotly.graph_objects.Figure

        Returns
        -------
        PNG bytes, or b"" if kaleido is not installed.
        """
        try:
            import plotly.io as pio
            return pio.to_image(fig, format="png", width=1400, height=700, scale=2)
        except Exception:
            return b""

    # ── PDF export ────────────────────────────────────────────────────────────

    def generate_pdf_report(
        self,
        am_params: Optional[dict] = None,
        fm_params: Optional[dict] = None,
        stations=None,
        collisions: Optional[list] = None,
    ) -> Tuple[Optional[bytes], Optional[str]]:
        """
        Generate a PDF analysis report using reportlab.

        Parameters
        ----------
        am_params  : dict with keys carrier_freq, message_freq, modulation_index, bandwidth
        fm_params  : dict with keys carrier_freq, message_freq, freq_deviation,
                     modulation_index, carsons_bw
        stations   : list of RadioStation
        collisions : list of collision dicts from InterferenceDetector

        Returns
        -------
        (pdf_bytes, None)          on success
        (None, error_message_str)  on failure
        """
        try:
            from reportlab.lib.pagesizes import A4
            from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
            from reportlab.lib import colors
            from reportlab.platypus import (
                SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, HRFlowable,
            )
            from reportlab.lib.units import cm
        except ImportError:
            return None, (
                "reportlab is not installed.\n"
                "Run:  pip install reportlab"
            )

        buffer = io.BytesIO()
        doc = SimpleDocTemplate(
            buffer,
            pagesize=A4,
            rightMargin=2 * cm,
            leftMargin=2 * cm,
            topMargin=2 * cm,
            bottomMargin=2 * cm,
        )

        styles = getSampleStyleSheet()
        BLUE = colors.HexColor("#0088ff")
        GREEN = colors.HexColor("#00cc66")
        ORANGE = colors.HexColor("#ff6600")
        RED = colors.HexColor("#cc2244")
        LIGHT_BG = colors.HexColor("#f0f4ff")

        title_style = ParagraphStyle(
            "ReportTitle",
            parent=styles["Title"],
            textColor=BLUE,
            fontSize=22,
            spaceAfter=4,
            fontName="Helvetica-Bold",
        )
        h2_style = ParagraphStyle(
            "H2",
            parent=styles["Heading2"],
            textColor=BLUE,
            fontSize=13,
            spaceAfter=6,
            spaceBefore=12,
        )
        body_style = styles["Normal"]

        def _table(data, col_widths, header_color):
            t = Table(data, colWidths=col_widths, repeatRows=1)
            t.setStyle(
                TableStyle(
                    [
                        ("BACKGROUND", (0, 0), (-1, 0), header_color),
                        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                        ("FONTSIZE", (0, 0), (-1, -1), 9),
                        ("PADDING", (0, 0), (-1, -1), 5),
                        ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#cccccc")),
                        (
                            "ROWBACKGROUNDS",
                            (0, 1),
                            (-1, -1),
                            [colors.white, LIGHT_BG],
                        ),
                        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                    ]
                )
            )
            return t

        story = []

        # ── Title ──────────────────────────────────────────────────────────────
        story.append(Paragraph("Smart Radio Spectrum Visualizer", title_style))
        story.append(
            Paragraph(
                f"Analysis Report &mdash; Generated {self.timestamp}",
                body_style,
            )
        )
        story.append(HRFlowable(width="100%", thickness=1, color=BLUE, spaceAfter=8))
        story.append(Spacer(1, 0.3 * cm))

        # ── AM Parameters ──────────────────────────────────────────────────────
        if am_params:
            story.append(Paragraph("1. AM Signal Parameters", h2_style))
            data = [
                ["Parameter", "Value"],
                ["Carrier Frequency", f"{am_params.get('carrier_freq', 'N/A')} Hz"],
                ["Message Frequency", f"{am_params.get('message_freq', 'N/A')} Hz"],
                ["Modulation Index (mₐ)", f"{am_params.get('modulation_index', 'N/A')}"],
                ["Bandwidth (= 2·fm)", f"{am_params.get('bandwidth', 'N/A')} Hz"],
            ]
            story.append(_table(data, [9 * cm, 7 * cm], BLUE))
            story.append(Spacer(1, 0.4 * cm))

        # ── FM Parameters ──────────────────────────────────────────────────────
        if fm_params:
            story.append(Paragraph("2. FM Signal Parameters", h2_style))
            beta = fm_params.get("modulation_index", "N/A")
            beta_str = f"{beta:.3f}" if isinstance(beta, float) else str(beta)
            data = [
                ["Parameter", "Value"],
                ["Carrier Frequency", f"{fm_params.get('carrier_freq', 'N/A')} Hz"],
                ["Message Frequency", f"{fm_params.get('message_freq', 'N/A')} Hz"],
                ["Frequency Deviation (Δf)", f"{fm_params.get('freq_deviation', 'N/A')} Hz"],
                ["Modulation Index (β)", beta_str],
                ["Carson's Rule Bandwidth", f"{fm_params.get('carsons_bw', 'N/A')} Hz"],
                [
                    "Classification",
                    "Narrowband FM (β < 0.5)" if isinstance(beta, float) and beta < 0.5
                    else "Wideband FM (β ≥ 0.5)",
                ],
            ]
            story.append(_table(data, [9 * cm, 7 * cm], ORANGE))
            story.append(Spacer(1, 0.4 * cm))

        # ── Station Table ──────────────────────────────────────────────────────
        if stations:
            story.append(Paragraph("3. Allocated Radio Channels", h2_style))
            data = [
                ["Station", "Centre (Hz)", "BW (Hz)", "Lower (Hz)", "Upper (Hz)", "Power"],
            ]
            for s in stations:
                data.append(
                    [
                        s.name,
                        f"{s.center_freq:.1f}",
                        f"{s.bandwidth:.1f}",
                        f"{s.lower_freq:.1f}",
                        f"{s.upper_freq:.1f}",
                        f"{s.power:.2f}",
                    ]
                )
            story.append(
                _table(
                    data,
                    [4 * cm, 3 * cm, 2.5 * cm, 3 * cm, 3 * cm, 2.5 * cm],
                    GREEN,
                )
            )
            story.append(Spacer(1, 0.4 * cm))

        # ── Interference Warnings ──────────────────────────────────────────────
        if collisions:
            story.append(Paragraph("4. Interference Warnings", h2_style))
            for c in collisions:
                story.append(
                    Paragraph(
                        f"&#9888; <b>{c['station1']}</b> overlaps with "
                        f"<b>{c['station2']}</b> — "
                        f"{c['overlap_hz']:.1f} Hz overlap at {c['midpoint']:.1f} Hz",
                        ParagraphStyle(
                            "warn",
                            parent=body_style,
                            textColor=RED,
                            spaceBefore=4,
                        ),
                    )
                )
            story.append(Spacer(1, 0.3 * cm))
        else:
            story.append(Paragraph("4. Interference Status", h2_style))
            story.append(
                Paragraph(
                    "✓ No channel collisions detected — all allocations are clear.",
                    ParagraphStyle(
                        "ok", parent=body_style, textColor=GREEN, spaceBefore=4
                    ),
                )
            )

        # ── Footer note ────────────────────────────────────────────────────────
        story.append(Spacer(1, 0.5 * cm))
        story.append(HRFlowable(width="100%", thickness=0.5, color=colors.grey))
        story.append(
            Paragraph(
                "Generated by Smart Radio Spectrum Visualizer · "
                "For educational and engineering simulation purposes only.",
                ParagraphStyle(
                    "footer",
                    parent=body_style,
                    fontSize=8,
                    textColor=colors.grey,
                    spaceBefore=4,
                ),
            )
        )

        try:
            doc.build(story)
        except Exception as e:
            return None, f"PDF build error: {e}"

        buffer.seek(0)
        return buffer.read(), None
