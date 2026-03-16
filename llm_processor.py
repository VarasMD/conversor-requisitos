import json
from groq import Groq

NIVEL_OPTIONS = ["Sin conocimiento", "Básico", "Intermedio bajo", "Intermedio", "Intermedio Alto", "Avanzado"]
MODO_OPTIONS = ["Entrevista técnica", "Entrevista People"]

SYSTEM_PROMPT = """Sos un asistente especializado en análisis de perfiles y evaluaciones técnicas de recursos humanos para la empresa Visma.
Tu tarea es analizar texto que describe un perfil de rol, requisitos técnicos, evaluación de candidato, o información similar, y extraer datos estructurados para completar una planilla de Validación Técnica.

Reglas estrictas:
- "modo_evaluacion" SOLO puede ser exactamente "Entrevista técnica" o "Entrevista People". No usar otras variantes.
- "nivel_alcanzado" SOLO puede ser uno de: "Sin conocimiento", "Básico", "Intermedio bajo", "Intermedio", "Intermedio Alto", "Avanzado". Si no hay información, usar "".
- "skills_excluyentes" indica si ese skill es excluyente/obligatorio para el rol. Usar "Sí" o "No".
- "turecibo" es lo que aparece como requisito en la oferta laboral publicada (el "tu recibo" del candidato). 
- Extraer MÁXIMO 8 skills. Priorizar los más relevantes y específicos del rol.
- Si un dato no está en el texto, dejar el campo como string vacío "".
- Para fit_valores, evaluar si el texto menciona características de cada valor de Visma (Emprendedor, Dedicado, Responsable, Inclusivo).
- Responder ÚNICAMENTE con JSON válido, sin texto adicional."""

JSON_SCHEMA = {
    "type": "object",
    "properties": {
        "posicion": {"type": "string", "description": "Nombre del puesto o rol"},
        "evaluador": {"type": "string", "description": "Nombre del evaluador, si aparece en el texto"},
        "equipo": {"type": "string", "description": "Equipo o área del puesto"},
        "skills": {
            "type": "array",
            "description": "Lista de hasta 8 skills/competencias técnicas del perfil",
            "maxItems": 8,
            "items": {
                "type": "object",
                "properties": {
                    "perfil": {"type": "string", "description": "Nombre del skill o tecnología"},
                    "turecibo": {"type": "string", "description": "Requisito tal como aparece en la oferta laboral"},
                    "skills_excluyentes": {
                        "type": "string",
                        "enum": ["Sí", "No", ""],
                        "description": "Si el skill es excluyente/obligatorio para el rol"
                    },
                    "descripcion": {"type": "string", "description": "Descripción breve del skill o lo que se evalúa"},
                    "modo_evaluacion": {
                        "type": "string",
                        "enum": ["Entrevista técnica", "Entrevista People"],
                        "description": "Cómo se evalúa el skill"
                    },
                    "nivel_alcanzado": {
                        "type": "string",
                        "enum": ["Sin conocimiento", "Básico", "Intermedio bajo", "Intermedio", "Intermedio Alto", "Avanzado", ""],
                        "description": "Nivel que alcanzó o se requiere para este skill"
                    }
                },
                "required": ["perfil", "turecibo", "skills_excluyentes", "descripcion", "modo_evaluacion", "nivel_alcanzado"]
            }
        },
        "fit_valores": {
            "type": "object",
            "description": "Evaluación del candidato según los valores Visma",
            "properties": {
                "emprendedor": {
                    "type": "object",
                    "properties": {
                        "nivel": {
                            "type": "string",
                            "enum": ["Sin conocimiento", "Básico", "Intermedio bajo", "Intermedio", "Intermedio Alto", "Avanzado", ""],
                        },
                        "nota": {"type": "string", "description": "Observación sobre este valor"}
                    },
                    "required": ["nivel", "nota"]
                },
                "dedicado": {
                    "type": "object",
                    "properties": {
                        "nivel": {
                            "type": "string",
                            "enum": ["Sin conocimiento", "Básico", "Intermedio bajo", "Intermedio", "Intermedio Alto", "Avanzado", ""],
                        },
                        "nota": {"type": "string"}
                    },
                    "required": ["nivel", "nota"]
                },
                "responsable": {
                    "type": "object",
                    "properties": {
                        "nivel": {
                            "type": "string",
                            "enum": ["Sin conocimiento", "Básico", "Intermedio bajo", "Intermedio", "Intermedio Alto", "Avanzado", ""],
                        },
                        "nota": {"type": "string"}
                    },
                    "required": ["nivel", "nota"]
                },
                "inclusivo": {
                    "type": "object",
                    "properties": {
                        "nivel": {
                            "type": "string",
                            "enum": ["Sin conocimiento", "Básico", "Intermedio bajo", "Intermedio", "Intermedio Alto", "Avanzado", ""],
                        },
                        "nota": {"type": "string"}
                    },
                    "required": ["nivel", "nota"]
                }
            },
            "required": ["emprendedor", "dedicado", "responsable", "inclusivo"]
        },
        "feedback_people": {"type": "string", "description": "Feedback global de la entrevista People"},
        "feedback_tecnica": {"type": "string", "description": "Feedback global de la entrevista técnica"},
        "seniority": {"type": "string", "description": "Seniority inicial definido para el candidato"},
        "comparacion": {"type": "string", "description": "Con quién del equipo se compara al candidato"}
    },
    "required": ["posicion", "evaluador", "equipo", "skills", "fit_valores",
                 "feedback_people", "feedback_tecnica", "seniority", "comparacion"]
}


def extract_profile_data(text: str, api_key: str) -> dict:
    """
    Sends the input text to Groq and returns a structured dict with all
    fields needed to fill the Validación Técnica Excel template.
    Raises an exception if the API call fails or returns invalid JSON.
    """
    client = Groq(api_key=api_key)

    response = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        response_format={"type": "json_object"},
        temperature=0.1,
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {
                "role": "user",
                "content": (
                    "Analizá el siguiente texto y extraé la información estructurada "
                    "según el schema JSON indicado. El JSON debe tener exactamente los "
                    "campos: posicion, evaluador, equipo, skills (max 8), fit_valores, "
                    "feedback_people, feedback_tecnica, seniority, comparacion.\n\n"
                    f"TEXTO A ANALIZAR:\n{text}"
                )
            }
        ],
    )
    raw = response.choices[0].message.content
    data = json.loads(raw)

    # Validate and sanitize modo_evaluacion and nivel_alcanzado
    for skill in data.get("skills", []):
        if not isinstance(skill, dict):
            continue
        if skill.get("modo_evaluacion") not in MODO_OPTIONS:
            skill["modo_evaluacion"] = "Entrevista técnica"
        if skill.get("nivel_alcanzado") not in NIVEL_OPTIONS + [""]:
            skill["nivel_alcanzado"] = ""

    for valor in ["emprendedor", "dedicado", "responsable", "inclusivo"]:
        nivel = data.get("fit_valores", {}).get(valor, {}).get("nivel", "")
        if nivel not in NIVEL_OPTIONS + [""]:
            data["fit_valores"][valor]["nivel"] = ""

    return data
