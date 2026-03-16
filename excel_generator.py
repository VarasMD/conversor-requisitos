import io
from pathlib import Path
from copy import copy

import openpyxl
from openpyxl import load_workbook
from openpyxl.styles import Alignment

TEMPLATE_PATH = Path(__file__).parent / "Validación Técnica - ejemplo.xlsx"

# Column indices (1-based) for "Nivel Alcanzado" sub-columns
NIVEL_COLUMN_MAP = {
    "Sin conocimiento": 6,   # F
    "Básico": 7,             # G
    "Intermedio bajo": 8,    # H
    "Intermedio": 9,         # I
    "Intermedio Alto": 10,   # J
    "Avanzado": 11,          # K
}

# Skill data rows in the template
SKILL_START_ROW = 7
SKILL_END_ROW = 14  # 8 rows available (7-14)

# Fit Valores rows: label → row number
FIT_VALOR_ROWS = {
    "emprendedor": 15,
    "dedicado": 16,
    "responsable": 17,
    "inclusivo": 18,
}


def _write_cell(ws, row: int, col: int, value: str) -> None:
    """
    Safely write a value to a cell that may or may not be within a merged range.
    For merged ranges, only the top-left cell accepts writes; others are skipped.
    """
    cell = ws.cell(row=row, column=col)
    cell.value = value
    # Wrap text for readability in wider merged cells
    if cell.alignment:
        cell.alignment = copy(cell.alignment)
    cell.alignment = Alignment(wrap_text=True, vertical="center")


def generate_excel(data: dict) -> bytes:
    """
    Opens the template .xlsx, unmerges the skills area (A7:A14) to allow per-row
    skill names, fills all data cells, and returns the workbook as bytes for download.
    """
    wb = load_workbook(TEMPLATE_PATH)
    ws = wb.active

    # --- 1. Unmerge A7:A14 so each skill row gets its own Perfil cell ---
    # We need to remove this merge before writing individual skill rows.
    ranges_to_remove = [
        rng for rng in ws.merged_cells.ranges
        if str(rng) == "A7:A14"
    ]
    for rng in ranges_to_remove:
        ws.unmerge_cells(str(rng))

    # --- 2. Header fields ---
    ws["B2"] = data.get("posicion", "")
    ws["B3"] = data.get("evaluador", "")
    ws["B4"] = data.get("equipo", "")

    # --- 3. Skills (rows 7–14) ---
    skills = data.get("skills", [])[:SKILL_END_ROW - SKILL_START_ROW + 1]

    for i, skill in enumerate(skills):
        row = SKILL_START_ROW + i

        _write_cell(ws, row, 1, skill.get("perfil", ""))          # A - Perfil
        _write_cell(ws, row, 2, skill.get("turecibo", ""))         # B - Turecibo
        _write_cell(ws, row, 3, skill.get("skills_excluyentes", ""))  # C - Excluyentes
        _write_cell(ws, row, 4, skill.get("descripcion", ""))      # D - Descripción
        _write_cell(ws, row, 5, skill.get("modo_evaluacion", ""))  # E - Modo de Evaluación

        nivel = skill.get("nivel_alcanzado", "")
        col = NIVEL_COLUMN_MAP.get(nivel)
        if col:
            _write_cell(ws, row, col, "X")

    # --- 4. Fit Valores Visma (rows 15–18) ---
    fit_valores = data.get("fit_valores", {})

    for valor_key, row in FIT_VALOR_ROWS.items():
        valor_data = fit_valores.get(valor_key, {})
        nota = valor_data.get("nota", "")
        nivel = valor_data.get("nivel", "")

        # Write note in column C (first free column after merged label area)
        _write_cell(ws, row, 3, nota)

        col = NIVEL_COLUMN_MAP.get(nivel)
        if col:
            _write_cell(ws, row, col, "X")

    # --- 5. Footer fields (all are merged rows: B:K) ---
    ws["B19"] = data.get("feedback_people", "")
    ws["B20"] = data.get("feedback_tecnica", "")
    ws["B21"] = data.get("seniority", "")
    ws["B22"] = data.get("comparacion", "")

    for cell_ref in ("B19", "B20", "B21", "B22"):
        ws[cell_ref].alignment = Alignment(wrap_text=True, vertical="center")

    # --- 6. Return as bytes ---
    output = io.BytesIO()
    wb.save(output)
    output.seek(0)
    return output.getvalue()
