# motor_experto.py
from typing import List, Dict, Any


SINTOMAS_UNIVERSALES = {
    "perdida_peso": "Pérdida de peso inexplicable",
    "fatiga": "Fatiga persistente",
    "bulto_nodulo": "Presencia de bultos o nódulos",
    "cambios_piel": "Cambios en la piel o lunares",
    "tos_persistente": "Tos persistente o ronquera crónica",
    "cambios_intestinales": "Cambios intestinales o urinarios persistentes",
    "sangrado_anormal": "Sangrado anormal",
    "dolor_persistente": "Dolor persistente sin causa aparente",
    "dolor_pecho": "Dolor o presión en el pecho",
    "falta_aire": "Falta de aire repentina",
    "palpitaciones": "Palpitaciones o latidos irregulares",
    "hinchazon_piernas": "Hinchazón en piernas o tobillos",
    "sed_excesiva": "Sed excesiva",
    "miccion_frecuente": "Micción frecuente",
    "vision_borrosa": "Visión borrosa",
    "heridas_lentas": "Heridas que no cicatrizan",
    "fiebre_alta": "Fiebre alta (mayor a 38°C)",
    "tos_flema": "Tos con flema verdosa o amarillenta",
    "dificultad_respirar": "Dificultad para respirar",
    "dolor_torax_respirar": "Dolor en el pecho al respirar",
    "escalofrios": "Escalofríos intensos",
    "ictericia": "Color amarillo en piel u ojos",
    "dolor_abdominal": "Dolor o inflamación abdominal",
    "ascitis": "Hinchazón abdominal por líquido",
    "nauseas": "Náuseas o vómitos frecuentes",
    "orina_oscura": "Orina de color oscuro",
    "debilidad_lado": "Debilidad o parálisis en un lado del cuerpo",
    "dificultad_habla": "Dificultad para hablar o entender",
    "perdida_vision": "Pérdida repentina de visión",
    "mareos": "Mareos o pérdida de equilibrio",
    "dolor_cabeza_brusco": "Dolor de cabeza muy intenso y súbito",
    "tos_cronica": "Tos crónica con flema",
    "sibilancias": "Silbidos al respirar",
    "opresion_toracica": "Opresión en el pecho",
    "oliguria": "Disminución del volumen de orina",
    "confusion": "Confusión o dificultad para concentrarse",
    "prurito": "Picazón persistente"
}


base_conocimiento = {
    "tumores_malignos": {
        "nombre": "Tumores malignos (cáncer)",
        "sintomas": {
            "perdida_peso": 3,
            "fatiga": 2,
            "bulto_nodulo": 3,
            "cambios_piel": 3,
            "tos_persistente": 2,
            "cambios_intestinales": 2,
            "sangrado_anormal": 3,
            "dolor_persistente": 2
        }
    },
    "enfermedades_corazon": {
        "nombre": "Enfermedades del corazón",
        "sintomas": {
            "dolor_pecho": 3,
            "falta_aire": 3,
            "palpitaciones": 2,
            "hinchazon_piernas": 2,
            "fatiga": 2
        }
    },
    "diabetes_mellitus": {
        "nombre": "Diabetes mellitus",
        "sintomas": {
            "sed_excesiva": 2,
            "miccion_frecuente": 2,
            "perdida_peso": 3,
            "fatiga": 2,
            "vision_borrosa": 2,
            "heridas_lentas": 3
        }
    },
    "influenza_neumonia": {
        "nombre": "Influenza y neumonía",
        "sintomas": {
            "fiebre_alta": 3,
            "tos_flema": 2,
            "dificultad_respirar": 3,
            "dolor_torax_respirar": 2,
            "escalofrios": 2
        }
    },
    "enfermedades_higado": {
        "nombre": "Enfermedades del hígado",
        "sintomas": {
            "ictericia": 3,
            "dolor_abdominal": 2,
            "ascitis": 3,
            "nauseas": 2,
            "fatiga": 2,
            "orina_oscura": 2
        }
    },
    "enfermedades_cerebrovasculares": {
        "nombre": "Enfermedades cerebrovasculares",
        "sintomas": {
            "debilidad_lado": 3,
            "dificultad_habla": 3,
            "perdida_vision": 3,
            "mareos": 2,
            "dolor_cabeza_brusco": 3
        }
    },
    "epoc": {
        "nombre": "EPOC (Enfermedad pulmonar obstructiva crónica)",
        "sintomas": {
            "tos_cronica": 2,
            "sibilancias": 2,
            "falta_aire": 3,
            "opresion_toracica": 2,
            "fatiga": 2
        }
    },
    "insuficiencia_renal": {
        "nombre": "Insuficiencia renal",
        "sintomas": {
            "hinchazon_piernas": 2,
            "fatiga": 2,
            "oliguria": 3,
            "nauseas": 2,
            "confusion": 2,
            "prurito": 2
        }
    }
}


def evaluar_todas_las_enfermedades(sintomas_usuario: List[str]) -> List[Dict[str, Any]]:
    """Evalúa los síntomas contra todas las enfermedades y devuelve una lista ordenada por puntaje."""
    resultados = []

    for enferm_id, info in base_conocimiento.items():
        puntaje = 0
        sintomas_coincidentes = []
        for clave_sintoma in sintomas_usuario:
            if clave_sintoma in info["sintomas"]:
                peso = info["sintomas"][clave_sintoma]
                puntaje += peso
                # Buscar el nombre legible del síntoma
                nombre_sintoma = SINTOMAS_UNIVERSALES.get(clave_sintoma, clave_sintoma)
                sintomas_coincidentes.append(nombre_sintoma)

        
        if puntaje > 0:
            if puntaje >= 6:
                nivel = "Riesgo alto"
            elif puntaje >= 3:
                nivel = "Riesgo moderado"
            else:
                nivel = "Riesgo bajo"

            recomendacion = (
                "Acudir lo antes posible con un médico para una valoración profesional."
                if nivel == "Riesgo alto"
                else "Agendar una consulta médica si los síntomas persisten por más de dos semanas."
                if nivel == "Riesgo moderado"
                else "Mantener vigilancia y acudir al médico si aparecen nuevos síntomas."
            )

            resultados.append({
                "enfermedad_id": enferm_id,
                "enfermedad_evaluada": info["nombre"],
                "puntaje": puntaje,
                "nivel_riesgo": nivel,
                "recomendacion": recomendacion,
                "sintomas_detectados": sintomas_coincidentes
            })

    
    resultados.sort(key=lambda x: x["puntaje"], reverse=True)
    return resultados