"""
PDF Report Generator
Creates printable PDF reports from questionnaire results using matplotlib.
"""

import os
import re
import uuid
import textwrap
from datetime import datetime
from typing import Dict, List

import matplotlib
matplotlib.use('Agg')  # Non-interactive backend
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from matplotlib.backends.backend_pdf import PdfPages
import numpy as np

# Match the web chart threshold colors
COLORS = {
    'green': '#4CAF50',
    'amber': '#FF9800',
    'red': '#F44336',
}

RESULTS_DIR = os.path.join(os.path.dirname(__file__), '..', 'results')


def _ensure_results_dir():
    os.makedirs(RESULTS_DIR, exist_ok=True)


def _get_bar_color(score: int) -> str:
    if score <= 13:
        return COLORS['green']
    if score <= 24:
        return COLORS['amber']
    return COLORS['red']


def generate_pdf(results: Dict) -> str:
    """
    Generate a PDF report from questionnaire results.

    Returns:
        The filename (not full path) of the generated PDF.
    """
    _ensure_results_dir()

    patient = results.get('patient_info', {})
    first = patient.get('first_name', '')
    last = patient.get('last_name', '')
    patient_name = f"{first} {last}".strip() or "Patient"
    safe_name = re.sub(r'[^\w\s-]', '', patient_name).strip().replace(' ', '_')
    filename = f"{safe_name}_Graph.pdf"
    filepath = os.path.join(RESULTS_DIR, filename)

    chart_data = results.get('chart_data', [])
    gender = results.get('gender', 'unknown')

    section_names = [d['name'] for d in chart_data]
    scores = [d['score'] for d in chart_data]
    bar_colors = [_get_bar_color(s) for s in scores]

    n_sections = len(section_names)

    with PdfPages(filepath) as pdf:
        # --- Page 1: Patient Details (A4 portrait) ---
        # 2-column layout matching HTML design exactly:
        # - Short fields: 2-column grid, label ABOVE value
        # - Long fields: full-width, label ABOVE value, preserve newlines
        fig, ax = plt.subplots(figsize=(8.27, 11.69))
        ax.set_xlim(0, 1)
        ax.set_ylim(0, 1)
        ax.axis('off')

        # --- Title ---
        fig.text(0.5, 0.97, f"{patient_name} — Patient Details",
                 ha='center', va='top', fontsize=16, fontweight='bold',
                 color='#333')
        fig.text(0.5, 0.945, f"Date: {datetime.now().strftime('%d/%m/%Y')}",
                 ha='center', va='top', fontsize=9, color='#999')

        # --- Define fields ---
        short_fields = [
            ("First Name", patient.get('first_name', '')),
            ("Last Name", patient.get('last_name', '')),
            ("Email Address", patient.get('email', '')),
            ("Address", patient.get('address', '')),
            ("Contact Number", patient.get('mobile_phone', '')),
            ("Contact Person", patient.get('contact_person', '')),
        ]
        long_fields = [
            ("Reason for Consult", patient.get('reason_for_consult', '')),
            ("Medical History", patient.get('medical_history', '')),
            ("Medications or Supplements", patient.get('medications', '')),
            ("Family History", patient.get('family_history', '')),
        ]
        short_fields = [(l, v) for l, v in short_fields if v]
        long_fields = [(l, v) for l, v in long_fields if v]

        # --- Layout constants ---
        _MARGIN = 0.08
        _COL_GAP = 0.04
        _CONTENT_W = 1.0 - 2 * _MARGIN
        _COL_W = (_CONTENT_W - _COL_GAP) / 2

        # --- Draw short fields in 2-column grid ---
        # Each tile: label on top line, value on line below
        cur_y = 0.86
        _ROW_H = 0.055  # height per row (label + value + gap)
        for i in range(0, len(short_fields), 2):
            row = short_fields[i:i+2]
            for j, (label, value) in enumerate(row):
                x = _MARGIN if j == 0 else _MARGIN + _COL_W + _COL_GAP
                # Label (bold, gray, uppercase style)
                fig.text(x, cur_y, label,
                         fontsize=8.5, fontweight='bold', color='#666',
                         va='top', ha='left')
                # Value below label
                fig.text(x, cur_y - 0.018, value,
                         fontsize=9, color='#333',
                         va='top', ha='left')
            cur_y -= _ROW_H

        cur_y -= 0.015  # extra gap before long fields

        # --- Draw long fields as full-width ---
        # Each: label on top line, value below (preserving original newlines)
        for label, value in long_fields:
            # Label (bold, gray)
            fig.text(_MARGIN, cur_y, label,
                     fontsize=8.5, fontweight='bold', color='#666',
                     va='top', ha='left')
            # Value below label - preserve original newlines, wrap only individual long lines
            original_lines = value.split('\n')
            wrapped_lines = []
            for line in original_lines:
                line = line.strip()
                if not line:
                    wrapped_lines.append('')
                elif len(line) > 95:
                    # Only wrap this individual line if it's too long
                    wrapped_lines.append(textwrap.fill(line, width=95))
                else:
                    wrapped_lines.append(line)
            wrapped = '\n'.join(wrapped_lines)
            num_lines = max(1, len(wrapped.split('\n')))
            fig.text(_MARGIN, cur_y - 0.018, wrapped,
                     fontsize=9, color='#333',
                     va='top', ha='left')
            cur_y -= 0.025 + num_lines * 0.016

        # --- Overall score at bottom ---
        total = results.get('total_all_sections', 0)
        max_possible = results.get('max_possible', 0)
        pct = patient.get('percentage', '')
        score_line = f"Overall Score: {total} / {max_possible}"
        if pct:
            score_line += f" ({pct}%)"
        fig.text(0.5, 0.06, score_line,
                 ha='center', va='top', fontsize=12, fontweight='bold',
                 color='#2148b2')

        pdf.savefig(fig, dpi=150)
        plt.close(fig)

        # --- Page 2: Horizontal bar chart (A4 portrait) ---
        fig, ax = plt.subplots(figsize=(8.27, 11.69))

        # Reserve top area for header — fill the page
        fig.subplots_adjust(top=0.91, bottom=0.05, left=0.22, right=0.96)

        y_pos = np.arange(n_sections)
        bars = ax.barh(y_pos, scores, color=bar_colors, height=0.6, edgecolor='#ddd', linewidth=0.5)

        # Score labels on bars
        for bar, score in zip(bars, scores):
            x = bar.get_width()
            ax.text(x + 0.8, bar.get_y() + bar.get_height() / 2,
                    str(score), va='center', ha='left', fontsize=8, fontweight='bold',
                    color=_get_bar_color(score))

        ax.set_yticks(y_pos)
        ax.set_yticklabels(section_names, fontsize=8)
        ax.invert_yaxis()
        ax.set_xlim(0, 55)
        ax.set_xlabel('Score (out of 50)', fontsize=10)

        # Threshold lines
        ax.axvline(x=13, color=COLORS['green'], linestyle='--', linewidth=1, alpha=0.7)
        ax.axvline(x=24, color=COLORS['amber'], linestyle='--', linewidth=1, alpha=0.7)

        # Threshold shading
        ax.axvspan(0, 13, alpha=0.04, color=COLORS['green'])
        ax.axvspan(13, 24, alpha=0.04, color=COLORS['amber'])
        ax.axvspan(24, 50, alpha=0.04, color=COLORS['red'])

        ax.set_axisbelow(True)
        ax.grid(axis='x', alpha=0.3, linestyle='-')
        ax.spines['top'].set_visible(False)
        ax.spines['right'].set_visible(False)

        # Header — patient name
        total = results.get('total_all_sections', 0)
        max_possible = results.get('max_possible', 0)
        pct = patient.get('percentage', '')

        fig.text(0.5, 0.97, f"{patient_name} — Questionnaire Results",
                 ha='center', va='top', fontsize=14, fontweight='bold')

        # Subtitle — gender, total, date (spaced below title)
        subtitle = f"Gender: {gender.capitalize()}  |  Total: {total} / {max_possible}"
        if pct:
            subtitle += f" ({pct}%)"
        subtitle += f"  |  Date: {datetime.now().strftime('%d/%m/%Y')}"
        fig.text(0.5, 0.945, subtitle, ha='center', va='top', fontsize=9, color='#666')

        # Legend
        legend_patches = [
            mpatches.Patch(color=COLORS['green'], label='0–13 (Low)'),
            mpatches.Patch(color=COLORS['amber'], label='14–24 (Moderate)'),
            mpatches.Patch(color=COLORS['red'], label='25–50 (High)'),
        ]
        ax.legend(handles=legend_patches, loc='lower right', fontsize=8,
                  framealpha=0.9, edgecolor='#ccc')

        pdf.savefig(fig, dpi=150)
        plt.close(fig)

    return filename
