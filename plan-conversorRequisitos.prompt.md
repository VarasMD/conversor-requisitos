## Plan: Conversor de Requisitos a Excel de Validación Técnica

**TL;DR**: Web app Streamlit que recibe texto o archivo .docx con información de un perfil/rol, usa GPT-4 para extraer datos estructurados, y genera un Excel idéntico al template de Visma usando el **archivo original como base** (preservando logo, formato, colores, merged cells).

---

### Steps

#### Fase 1: Setup del proyecto

1. **Crear estructura de archivos** — `app.py`, `excel_generator.py`, `llm_processor.py`, `doc_reader.py`, `requirements.txt`, y copiar el template a `template/`

2. **Dependencias**: `streamlit`, `openpyxl`, `openai`, `python-docx`

#### Fase 2: Lectura de input _(paralelo con Fase 3)_

3. **`doc_reader.py`** — Función para extraer texto plano de un .docx con python-docx

4. **UI Streamlit en `app.py`** — Input de API key (password), selector texto/archivo, text_area o file_uploader (.docx), botón "Generar Excel", spinner, y botón descarga

#### Fase 3: Procesamiento con LLM _(paralelo con Fase 2)_

5. **`llm_processor.py`** — Prompt a GPT-4 que extrae JSON estructurado:
   - `posicion`, `evaluador`, `equipo`
   - Hasta 9 `skills` con: perfil, turecibo, skills_excluyentes, descripción, modo_evaluación ("Entrevista técnica" | "Entrevista People"), nivel_alcanzado (conocimiento→Avanzado)
   - `fit_valores`: Emprendedor, Dedicado, Responsable, Inclusivo
   - `feedback_people`, `feedback_tecnica`, `seniority`, `comparacion`

#### Fase 4: Generación del Excel

6. **`excel_generator.py`** — Abre el template original con openpyxl, rellena celdas con datos extraídos, marca "X" en la columna de nivel correcto (F-K), y devuelve BytesIO para descarga

#### Fase 5: Integración _(depende de 3-6)_

7. **Integrar flujo en `app.py`**: Input → doc_reader → llm_processor → excel_generator → descarga
8. **Testing manual**: texto pegado, .docx subido, verificar formato visual idéntico al template

---

### Relevant files

- `Validación Técnica - ejemplo.xlsx` — Template original, se abre con openpyxl como base
- `app.py` (nuevo) — UI Streamlit
- `excel_generator.py` (nuevo) — Genera Excel desde template
- `llm_processor.py` (nuevo) — Prompt + OpenAI API
- `doc_reader.py` (nuevo) — Lectura de .docx
- `requirements.txt` (nuevo) — Dependencias

### Verification

1. `streamlit run app.py` carga correctamente
2. Texto pegado → genera Excel descargable
3. .docx subido → genera Excel descargable
4. Excel generado visualmente idéntico al template (logo, colores, bordes, merged cells)
5. "Modo de Evaluación" solo contiene "Entrevista técnica" o "Entrevista People"
6. "Nivel Alcanzado" tiene exactamente una X por skill

### Decisions

- **Template-based**: se abre el .xlsx original con openpyxl en vez de crear desde cero → preserva formato automáticamente
- **Solo .docx** (no .doc legacy) — python-docx no soporta .doc
- **Máximo 9 skills** por las filas disponibles (6-14)
- **API key en la UI** (input password en Streamlit)

### Further Considerations

1. **Columna "Turecibo"**: no está claro qué representa. El LLM intentará inferirla del texto. ¿Tiene un significado específico?
2. **Archivos .doc legacy**: si se necesita soporte, habría que agregar conversión con LibreOffice headless o similar, lo cual complica el deploy. ¿Es necesario?
3. **Más de 9 skills**: si el texto tiene más de 9, el LLM priorizará los más relevantes. ¿Alguna regla de priorización preferida?
