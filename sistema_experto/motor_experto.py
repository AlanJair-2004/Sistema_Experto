# motor_experto.py
# ============================================================
# Sistema Experto para Detección Temprana de Enfermedades
# ------------------------------------------------------------
# La base de conocimiento sobre CÁNCER DE MAMA está alimentada con
# los lineamientos oficiales del IMSS:
#   - Guía Técnica para la Atención Integral del Cáncer de Mama
#     (IMSS, octubre 2021).
#   - Diagnóstico y tratamiento de enfermedades no transmisibles
#     (Tomo XI, IMSS 2024).
# ============================================================

# ============================================================
# SÍNTOMAS UNIVERSALES
# Catálogo de síntomas reconocidos por el sistema. Las claves
# son los identificadores internos; los valores son la etiqueta
# mostrada al usuario en la interfaz web.
# ============================================================
SINTOMAS_UNIVERSALES = {
    # --- Generales ---
    "fiebre":              "Fiebre",
    "fatiga":              "Fatiga / cansancio extremo",
    "perdida_peso":        "Pérdida de peso involuntaria",
    "perdida_apetito":     "Pérdida del apetito",
    "sudoracion_nocturna": "Sudoración nocturna",
    "escalofrios":         "Escalofríos",
    "debilidad":           "Debilidad generalizada",

    # --- Dolor ---
    "dolor_pecho":         "Dolor en el pecho",
    "dolor_abdominal":     "Dolor abdominal",
    "dolor_oseo":          "Dolor óseo",
    "dolor_cabeza":        "Dolor de cabeza intenso",
    "dolor_mama":          "Dolor en la mama (mastalgia)",

    # --- Respiratorios ---
    "tos":                 "Tos persistente",
    "disnea":              "Dificultad para respirar (disnea)",
    "sibilancias":         "Sibilancias",
    "hemoptisis":          "Tos con sangre",

    # --- Cardiovasculares ---
    "palpitaciones":       "Palpitaciones",
    "edema":               "Edema (hinchazón) en piernas / pies",
    "presion_alta":        "Presión arterial alta",
    "mareo":               "Mareo o aturdimiento",
    "epistaxis":           "Sangrado nasal (epistaxis)",
    "zumbido_oidos":       "Zumbido de oídos (acúfenos)",

    # --- Digestivos ---
    "nauseas":             "Náuseas o vómito",
    "ictericia":           "Ictericia (piel u ojos amarillos)",
    "ascitis":             "Distensión abdominal (ascitis)",

    # --- Neurológicos ---
    "confusion":           "Confusión / desorientación",
    "convulsiones":        "Convulsiones",
    "perdida_equilibrio":  "Pérdida del equilibrio",
    "cambios_vision":      "Cambios en la visión",
    "debilidad_unilateral":"Debilidad en un lado del cuerpo",

    # --- Metabólicos ---
    "sed_excesiva":        "Sed excesiva",
    "orina_frecuente":     "Orina frecuente",
    "vision_borrosa":      "Visión borrosa",

    # --- Renales ---
    "orina_escasa":        "Orina escasa o ausente",
    "sangre_orina":        "Sangre en la orina",

    # --- Específicos de mama (IMSS, NOM-041-SSA2-2011) ---
    "tumor_mama":          "Bulto o tumoración palpable en la mama o axila",
    "secrecion_pezon":     "Secreción por el pezón (especialmente sanguinolenta)",
    "retraccion_pezon":    "Retracción o hundimiento del pezón",
    "cambios_piel_mama":   "Cambios en la piel de la mama (piel de naranja, eritema, ulceración)",
    "asimetria_mama":      "Cambio de tamaño o forma de la mama",
    "ganglios_axilares":   "Ganglios palpables en la axila",
    "engrosamiento_mama":  "Engrosamiento de la piel o el tejido mamario",
}

# ============================================================
# FACTORES DE RIESGO PARA CÁNCER DE MAMA (IMSS – CHKT en Línea)
# Se utilizan para incrementar la prioridad del diagnóstico de
# CaMa cuando el usuario reporta antecedentes relevantes.
# ============================================================
FACTORES_RIESGO_CAMA = {
    "antecedente_familiar":    "Madre, hermana o hija con cáncer de mama",
    "antecedente_personal":    "Antecedente personal de patología o cáncer de mama",
    "menarca_temprana":        "Menarca antes de los 12 años",
    "menopausia_tardia":       "Menopausia después de los 52 años",
    "nuligesta":               "Nunca ha estado embarazada (nuligesta)",
    "primer_embarazo_tardio":  "Primer embarazo a término después de los 30 años",
    "terapia_hormonal":        "Terapia hormonal de reemplazo por más de 5 años",
    "mutacion_brca":           "Portadora de mutación BRCA1 o BRCA2",
    "radiacion_torax":         "Antecedente de radioterapia en tórax",
    "obesidad":                "Obesidad (especialmente postmenopáusica)",
    "alcohol":                 "Consumo de alcohol >15 g/día",
    "tabaquismo":              "Tabaquismo",
    "sedentarismo":            "Sedentarismo",
}

# ============================================================
# BASE DE CONOCIMIENTO
# Cada enfermedad tiene:
#   - sintomas: dict {clave: peso}, donde peso ∈ {1, 2, 3}
#       1 = síntoma general/leve     (presente en muchas enf.)
#       2 = síntoma característico   (sugestivo)
#       3 = síntoma cardinal         (alta sospecha)
#   - descripcion: contexto clínico breve
#   - recomendacion: conducta sugerida (alineada al IMSS cuando aplica)
# ============================================================
base_conocimiento = {

    # --------------------------------------------------------
    # CÁNCER DE MAMA (IMSS – Guía Técnica 2021)
    # --------------------------------------------------------
    "Cáncer de mama": {
        "sintomas": {
            # Cardinales — alta sospecha (BI-RADS 4/5 clínico)
            "tumor_mama":          3,
            "retraccion_pezon":    3,
            "cambios_piel_mama":   3,
            "secrecion_pezon":     3,

            # Característicos
            "ganglios_axilares":   2,
            "asimetria_mama":      2,
            "engrosamiento_mama":  2,
            "dolor_mama":          2,

            # Sistémicos / enfermedad avanzada
            "perdida_peso":        2,
            "dolor_oseo":          2,   # metástasis óseas
            "fatiga":              1,
            "ictericia":           1,   # metástasis hepáticas
            "disnea":              1,   # metástasis pulmonares
            "dolor_cabeza":        1,   # metástasis SNC
            "convulsiones":        1,
            "cambios_vision":      1,
        },
        "descripcion": (
            "El cáncer de mama es la primera causa de muerte por cáncer "
            "entre las mujeres mexicanas de 25 años y más. Cada año el "
            "IMSS diagnostica cerca de 15,000 casos nuevos. La detección "
            "temprana mediante autoexploración mensual (≥20 años), "
            "exploración clínica anual (≥25 años) y mastografía de "
            "tamizaje cada 2 años (40–69 años) es la herramienta más "
            "efectiva para reducir la mortalidad."
        ),
        "recomendacion": (
            "Acuda de inmediato a su Unidad de Medicina Familiar para "
            "exploración clínica. Si los hallazgos son sospechosos, será "
            "referida en un máximo de 14 días naturales a una Unidad de "
            "Detección y Diagnóstico de Cáncer de Mama (Clínica de Mama) "
            "para mastografía diagnóstica, ultrasonido y, en su caso, "
            "biopsia. NO espere — el diagnóstico oportuno permite "
            "tratamiento conservador y supervivencia >90%."
        ),
        "edad_tamizaje": (40, 69),
        "factores_riesgo_relevantes": list(FACTORES_RIESGO_CAMA.keys()),
        "fuente": "Guía Técnica IMSS 2021; NOM-041-SSA2-2011",
        "epidemiologia": {
            "edad_pico":         (40, 69),
            "edad_min_relevante": 25,
            "nota_pico":          "Rango oficial de tamizaje del IMSS (mastografía bienal).",
            "nota_baja":          "Antes de los 25 años el cáncer de mama es muy infrecuente; predominan tumores benignos.",
        },
    },

    # --------------------------------------------------------
    # ENFERMEDADES DEL CORAZÓN
    # --------------------------------------------------------
    "Enfermedades del corazón": {
        "sintomas": {
            "dolor_pecho":     3,
            "disnea":          3,
            "palpitaciones":   2,
            "edema":           2,
            "fatiga":          2,
            "presion_alta":    2,
            "nauseas":         1,
            "debilidad":       1,
        },
        "descripcion": (
            "Las enfermedades cardiovasculares (isquémicas, hipertensivas "
            "y otras) son la primera causa de muerte en México. Incluyen "
            "infarto agudo de miocardio, angina de pecho, insuficiencia "
            "cardiaca y arritmias."
        ),
        "recomendacion": (
            "El dolor torácico opresivo, irradiado al brazo izquierdo o "
            "mandíbula, asociado a disnea y diaforesis es una EMERGENCIA. "
            "Acuda al servicio de Urgencias de inmediato o llame al 911."
        ),
        "epidemiologia": {
            "edad_pico":         (50, 85),
            "edad_min_relevante": 35,
            "nota_pico":          "Mayor incidencia tras los 50 años, especialmente con hipertensión o diabetes.",
            "nota_baja":          "En menores de 35 años predominan causas congénitas o miocarditis, no cardiopatía isquémica.",
        },
    },

    # --------------------------------------------------------
    # DIABETES MELLITUS
    # --------------------------------------------------------
    "Diabetes mellitus": {
        "sintomas": {
            "sed_excesiva":     3,
            "orina_frecuente":  3,
            "perdida_peso":     2,
            "vision_borrosa":   2,
            "fatiga":           2,
            "perdida_apetito":  1,
            "debilidad":        1,
        },
        "descripcion": (
            "La diabetes mellitus es una enfermedad crónica caracterizada "
            "por hiperglucemia. La triada clásica es poliuria, polidipsia "
            "y pérdida de peso. Es factor de riesgo para enfermedades "
            "cardiovasculares, renales y oftalmológicas."
        ),
        "recomendacion": (
            "Acuda a su Unidad de Medicina Familiar para glucosa en "
            "ayuno y hemoglobina glucosilada (HbA1c). El diagnóstico "
            "temprano y el control metabólico previenen complicaciones."
        ),
        "epidemiologia": {
            "edad_pico":         (40, 70),
            "edad_min_relevante": 25,
            "nota_pico":          "Diabetes tipo 2: máxima prevalencia entre 40 y 70 años.",
            "nota_baja":          "En menores de 25 años predomina diabetes tipo 1, con presentación más aguda.",
        },
    },

    # --------------------------------------------------------
    # INFLUENZA Y NEUMONÍA
    # --------------------------------------------------------
    "Influenza y neumonía": {
        "sintomas": {
            "fiebre":              3,
            "tos":                 3,
            "disnea":              3,
            "escalofrios":         2,
            "dolor_pecho":         2,
            "fatiga":              2,
            "dolor_cabeza":        1,
            "nauseas":             1,
            "sudoracion_nocturna": 1,
        },
        "descripcion": (
            "Infecciones agudas del tracto respiratorio. La neumonía "
            "puede ser viral o bacteriana y representa una causa "
            "importante de hospitalización y mortalidad, especialmente "
            "en adultos mayores y pacientes con comorbilidades."
        ),
        "recomendacion": (
            "Si presenta fiebre alta + dificultad respiratoria + dolor "
            "torácico, acuda a Urgencias. Un cuadro leve sin disnea "
            "puede valorarse en consulta externa."
        ),
        "epidemiologia": {
            "edad_pico":         (65, 100),
            "edad_min_relevante": 0,
            "nota_pico":          "En mayores de 65 años la neumonía conlleva mayor mortalidad y hospitalización.",
            "nota_baja":          "",
        },
    },

    # --------------------------------------------------------
    # ENFERMEDADES DEL HÍGADO
    # --------------------------------------------------------
    "Enfermedades del hígado": {
        "sintomas": {
            "ictericia":        3,
            "ascitis":          3,
            "dolor_abdominal":  2,
            "fatiga":           2,
            "perdida_peso":     2,
            "perdida_apetito":  2,
            "nauseas":          1,
            "edema":            1,
        },
        "descripcion": (
            "Las enfermedades hepáticas crónicas (cirrosis, hepatitis "
            "viral, hígado graso, carcinoma hepatocelular) suelen "
            "manifestarse en etapas avanzadas con ictericia y ascitis."
        ),
        "recomendacion": (
            "Solicite valoración médica para pruebas de funcionamiento "
            "hepático, ultrasonido abdominal y serologías virales."
        ),
        "epidemiologia": {
            "edad_pico":         (40, 70),
            "edad_min_relevante": 25,
            "nota_pico":          "Cirrosis y hepatitis crónica son más prevalentes entre 40 y 70 años.",
            "nota_baja":          "En jóvenes considere hepatitis viral aguda u otras causas no crónicas.",
        },
    },

    # --------------------------------------------------------
    # ENFERMEDADES CEREBROVASCULARES
    # --------------------------------------------------------
    "Enfermedades cerebrovasculares": {
        "sintomas": {
            "debilidad_unilateral": 3,
            "confusion":            3,
            "cambios_vision":       2,
            "perdida_equilibrio":   2,
            "dolor_cabeza":         2,
            "convulsiones":         2,
            "nauseas":              1,
        },
        "descripcion": (
            "Los eventos vasculares cerebrales (EVC) incluyen el "
            "infarto cerebral isquémico y la hemorragia intracerebral. "
            "El tiempo es cerebro: cada minuto sin tratamiento se "
            "pierden ~2 millones de neuronas."
        ),
        "recomendacion": (
            "EMERGENCIA — Use la regla F.A.S.T.: Face (cara desviada), "
            "Arm (debilidad de brazo), Speech (habla alterada), Time "
            "(tiempo, llame al 911 ya). El tratamiento trombolítico "
            "tiene ventana de 4.5 horas."
        ),
        "epidemiologia": {
            "edad_pico":         (60, 100),
            "edad_min_relevante": 35,
            "nota_pico":          "El riesgo de ictus se duplica con cada década después de los 55 años.",
            "nota_baja":          "En menores de 35 años son raros y suelen asociarse a malformaciones o trombofilias.",
        },
    },

    # --------------------------------------------------------
    # EPOC
    # --------------------------------------------------------
    "EPOC (enfermedad pulmonar obstructiva crónica)": {
        "sintomas": {
            "tos":           3,
            "disnea":        3,
            "sibilancias":   2,
            "fatiga":        2,
            "dolor_pecho":   1,
            "perdida_peso":  1,
            "edema":         1,
        },
        "descripcion": (
            "Enfermedad pulmonar progresiva caracterizada por "
            "limitación crónica al flujo aéreo, asociada principalmente "
            "al tabaquismo y a la exposición a humo de leña."
        ),
        "recomendacion": (
            "Realice espirometría. Si fuma, abandonar el tabaco es la "
            "intervención más efectiva. Existen broncodilatadores y "
            "rehabilitación pulmonar como parte del tratamiento."
        ),
        "epidemiologia": {
            "edad_pico":         (45, 100),
            "edad_min_relevante": 35,
            "nota_pico":          "Aparece tras décadas de exposición al humo (tabaco o leña), generalmente >45 años.",
            "nota_baja":          "Síntomas similares en jóvenes apuntan más a asma que a EPOC.",
        },
    },

    # --------------------------------------------------------
    # INSUFICIENCIA RENAL
    # --------------------------------------------------------
    "Insuficiencia renal": {
        "sintomas": {
            "orina_escasa":    3,
            "edema":           3,
            "sangre_orina":    2,
            "fatiga":          2,
            "nauseas":         2,
            "presion_alta":    2,
            "perdida_apetito": 1,
            "confusion":       1,
        },
        "descripcion": (
            "La enfermedad renal crónica (ERC) es una complicación "
            "frecuente de la diabetes y la hipertensión arterial. Su "
            "detección temprana mediante creatinina sérica y "
            "albuminuria permite retrasar la progresión a diálisis."
        ),
        "recomendacion": (
            "Acuda a valoración para creatinina, urea, EGO y ultrasonido "
            "renal. El control estricto de glucosa y presión arterial es "
            "fundamental."
        ),
        "epidemiologia": {
            "edad_pico":         (60, 100),
            "edad_min_relevante": 35,
            "nota_pico":          "La función renal disminuye fisiológicamente y la ERC es más prevalente >60 años.",
            "nota_baja":          "En jóvenes considere causas glomerulares, congénitas o autoinmunes.",
        },
    },

    # --------------------------------------------------------
    # HIPERTENSIÓN ARTERIAL (IMSS Tomo XI ENT 2024)
    # La HAS es asintomática la mayoría del tiempo ("asesino
    # silencioso"); cuando hay síntomas suelen indicar cifras
    # ya elevadas o crisis hipertensiva. Por eso los pesos
    # cardinales (3) son los del cuadro de crisis: cefalea +
    # presion_alta auto-reportada por el paciente.
    # --------------------------------------------------------
    "Hipertensión arterial": {
        "sintomas": {
            "presion_alta":   3,
            "dolor_cabeza":   3,
            "vision_borrosa": 2,
            "mareo":          2,
            "zumbido_oidos":  2,
            "epistaxis":      1,
            "palpitaciones":  1,
            "nauseas":        1,
            "fatiga":         1,
        },
        "descripcion": (
            "La hipertensión arterial sistémica (HAS) es una de las "
            "principales causas de enfermedad cardiovascular, renal y "
            "cerebrovascular en México. Suele ser asintomática durante "
            "años; cuando produce síntomas (cefalea intensa, visión "
            "borrosa, mareo) es porque ha llegado a cifras elevadas o "
            "a una crisis hipertensiva."
        ),
        "recomendacion": (
            "Mídase la presión arterial en su Unidad de Medicina "
            "Familiar. El diagnóstico requiere ≥140/90 mmHg en al "
            "menos 2 mediciones separadas. Si la presión está "
            "≥180/120 mmHg con cefalea intensa, visión borrosa o "
            "dolor torácico, acuda a Urgencias (crisis hipertensiva)."
        ),
        "fuente": "Tomo XI IMSS 2024",
        "epidemiologia": {
            "edad_pico":         (40, 80),
            "edad_min_relevante": 18,
            "nota_pico":          "La prevalencia de HTA aumenta con la edad; más del 60% de los adultos mayores de 60 años en México son hipertensos.",
            "nota_baja":          "En menores de 18 años la HTA suele ser secundaria (renal, endocrina); requiere estudio especializado.",
        },
    },
}


# ============================================================
# AJUSTE POR EDAD
# ------------------------------------------------------------
# Cada enfermedad declara su perfil epidemiológico (rango de
# mayor prevalencia y edad mínima relevante).  Si la edad del
# paciente cae dentro del "edad_pico" se suma BONUS_EDAD al
# puntaje y al puntaje_maximo (de modo que el % siga siendo
# coherente).  Si la edad es menor a "edad_min_relevante" se
# añade una nota informativa pero no se modifica el puntaje.
# ============================================================
BONUS_EDAD = 3   # puntos extra cuando la edad está en el pico


def factor_edad(edad, datos_enf: dict) -> tuple:
    """
    Devuelve (bonus, nota) para una enfermedad y una edad dadas.

    bonus : int  — puntos a sumar al puntaje (0 si no aplica).
    nota  : str  — explicación breve para mostrar en el resultado.
    """
    epi = datos_enf.get("epidemiologia")
    if not epi or edad is None:
        return 0, ""

    edad_pico = epi.get("edad_pico") or (None, None)
    edad_min  = epi.get("edad_min_relevante", 0)

    if edad_pico[0] is not None and edad_pico[0] <= edad <= edad_pico[1]:
        nota = epi.get("nota_pico") or (
            f"Tu edad ({edad} años) coincide con el rango de mayor "
            f"prevalencia clínica."
        )
        return BONUS_EDAD, nota

    if edad < edad_min:
        nota = epi.get("nota_baja") or (
            f"A los {edad} años el riesgo basal de esta enfermedad es bajo."
        )
        return 0, nota

    return 0, ""


# ============================================================
# CLASIFICACIÓN DEL RIESGO
# ------------------------------------------------------------
# Se basa en el porcentaje del puntaje obtenido respecto al
# puntaje máximo posible de la enfermedad evaluada.
# ============================================================
def clasificar_riesgo(puntaje: int, puntaje_maximo: int) -> str:
    """
    Clasifica el riesgo en bajo, moderado o alto.

    Usa puntaje absoluto + porcentaje:
        - alto:     ≥9 puntos  o  ≥45% del máximo
        - moderado: ≥5 puntos  o  ≥25% del máximo
        - bajo:     resto
    """
    if puntaje_maximo == 0:
        return "bajo"
    porcentaje = (puntaje / puntaje_maximo) * 100

    if puntaje >= 9 or porcentaje >= 45:
        return "alto"
    if puntaje >= 5 or porcentaje >= 25:
        return "moderado"
    return "bajo"


# ============================================================
# EVALUACIÓN
# ============================================================
def evaluar_todas_las_enfermedades(sintomas_usuario: list,
                                    factores_riesgo: list = None,
                                    edad: int = None) -> list:
    """
    Evalúa los síntomas del usuario contra todas las enfermedades
    de la base de conocimiento y devuelve una lista ordenada por
    puntaje (descendente).

    Parámetros:
        sintomas_usuario : lista de claves de SINTOMAS_UNIVERSALES
        factores_riesgo  : (opcional) lista de claves de
                           FACTORES_RIESGO_CAMA. Si se proporciona,
                           se suma un bonus al puntaje de cáncer de mama.
        edad             : (opcional) edad del paciente en años. Si se
                           proporciona, las enfermedades cuyo rango
                           epidemiológico de mayor prevalencia incluya
                           esa edad reciben BONUS_EDAD puntos extra.

    Retorna:
        Lista de dicts con la estructura:
        {
            "enfermedad_evaluada": str,
            "puntaje": int,
            "puntaje_maximo": int,
            "porcentaje": float,
            "nivel_riesgo": "bajo" | "moderado" | "alto",
            "sintomas_coincidentes": [str, ...],
            "descripcion": str,
            "recomendacion": str,
            "edad_evaluada": int  (opcional),
            "bonus_edad":    int  (opcional),
            "nota_edad":     str  (opcional),
            "fuente":        str  (opcional),
        }
    """
    if factores_riesgo is None:
        factores_riesgo = []

    resultados = []

    for nombre_enf, datos in base_conocimiento.items():
        sintomas_enf = datos["sintomas"]
        puntaje = 0
        coincidentes = []

        for sintoma in sintomas_usuario:
            if sintoma in sintomas_enf:
                puntaje += sintomas_enf[sintoma]
                coincidentes.append(SINTOMAS_UNIVERSALES.get(sintoma, sintoma))

        # Bonus por factores de riesgo (solo aplica a Cáncer de Mama)
        bonus_riesgo = 0
        if nombre_enf == "Cáncer de mama" and factores_riesgo:
            # Cada factor de riesgo conocido suma 1 punto, máximo 5
            factores_validos = [f for f in factores_riesgo
                                if f in FACTORES_RIESGO_CAMA]
            bonus_riesgo = min(len(factores_validos), 5)
            puntaje += bonus_riesgo

        # Bonus por edad (epidemiología)
        bonus_e, nota_edad = factor_edad(edad, datos)
        if bonus_e:
            puntaje += bonus_e

        puntaje_maximo = sum(sintomas_enf.values())
        if nombre_enf == "Cáncer de mama":
            puntaje_maximo += 5  # techo del bonus por factores
        # Solo se suma el techo del bonus de edad cuando el usuario
        # provee la edad: así no se penaliza a quien no la informa.
        if datos.get("epidemiologia") and edad is not None:
            puntaje_maximo += BONUS_EDAD

        if puntaje == 0:
            continue  # no se reportan enfermedades sin coincidencia

        porcentaje = (puntaje / puntaje_maximo) * 100 if puntaje_maximo else 0
        nivel = clasificar_riesgo(puntaje, puntaje_maximo)

        resultado = {
            "enfermedad_evaluada":   nombre_enf,
            "puntaje":               puntaje,
            "puntaje_maximo":        puntaje_maximo,
            "porcentaje":            round(porcentaje, 1),
            "nivel_riesgo":          nivel,
            "sintomas_coincidentes": coincidentes,
            "descripcion":           datos.get("descripcion", ""),
            "recomendacion":         datos.get("recomendacion", ""),
        }

        if "fuente" in datos:
            resultado["fuente"] = datos["fuente"]
        if bonus_riesgo:
            resultado["bonus_factores_riesgo"] = bonus_riesgo
        if edad is not None:
            resultado["edad_evaluada"] = edad
        if bonus_e:
            resultado["bonus_edad"] = bonus_e
        if nota_edad:
            resultado["nota_edad"] = nota_edad

        resultados.append(resultado)

    # Orden descendente por puntaje
    resultados.sort(key=lambda r: r["puntaje"], reverse=True)
    return resultados


# ============================================================
# EVALUACIÓN DE RIESGO CHKT (IMSS) — solo Cáncer de Mama
# Replica el cuestionario del Anexo 1 de la Guía Técnica.
# ============================================================
def evaluar_riesgo_chkt(respuestas: dict) -> dict:
    """
    Aplica el cuestionario de evaluación de riesgo del IMSS para
    mujeres de 20 a 69 años (no embarazadas, sin diagnóstico de
    cáncer de mama).

    Parámetros:
        respuestas : dict con las claves:
            - "antecedente_familiar"  (bool)
            - "enfermedad_mama_previa" (bool)
            - "mastografia_2_anos"     (bool)  [solo para 40–69]
            - "menstruando"            (bool)
            - "terapia_hormonal_5"     (bool)  [solo si no menstrua]

    Retorna:
        {
            "puntaje": int,
            "nivel": "bajo" | "alto",
            "recomendaciones": [str, ...]
        }
    """
    puntaje = 0
    recomendaciones = []

    if respuestas.get("antecedente_familiar"):
        puntaje += 5
        recomendaciones.append(
            "Por antecedente familiar directo, inicie mastografía anual "
            "a los 30 años o 10 años antes de la edad del familiar más "
            "joven con cáncer."
        )

    if respuestas.get("enfermedad_mama_previa"):
        puntaje += 5
        recomendaciones.append(
            "Por antecedente personal de patología mamaria, mantenga "
            "vigilancia con su Médico Familiar."
        )

    if respuestas.get("mastografia_2_anos") is False:
        puntaje += 5
        recomendaciones.append(
            "No tiene mastografía vigente. Solicite una de tamizaje en "
            "su Unidad de Medicina Familiar."
        )

    # Pregunta condicional: solo si NO está menstruando
    if respuestas.get("menstruando") is False:
        if respuestas.get("terapia_hormonal_5"):
            puntaje += 5
            recomendaciones.append(
                "Terapia hormonal >5 años aumenta el riesgo. Discuta "
                "con su médico la conveniencia de continuarla."
            )

    nivel = "alto" if puntaje > 5 else "bajo"

    if nivel == "bajo" and not recomendaciones:
        recomendaciones.append(
            "Continúe con autoexploración mensual y exploración clínica "
            "anual. Si tiene 40–69 años, mastografía cada 2 años."
        )

    return {
        "puntaje": puntaje,
        "nivel": nivel,
        "recomendaciones": recomendaciones,
    }


# ============================================================
# Punto de prueba
# ============================================================
if __name__ == "__main__":
    # Ejemplo: paciente con tumor palpable, retracción del pezón
    # y antecedente familiar.
    sintomas_demo = ["tumor_mama", "retraccion_pezon", "ganglios_axilares"]
    factores_demo = ["antecedente_familiar", "menarca_temprana"]

    print("=== Evaluación demo ===")
    resultados = evaluar_todas_las_enfermedades(sintomas_demo, factores_demo)
    for r in resultados[:3]:
        print(f"\n• {r['enfermedad_evaluada']}")
        print(f"  Puntaje: {r['puntaje']}/{r['puntaje_maximo']} "
              f"({r['porcentaje']}%) — Riesgo {r['nivel_riesgo'].upper()}")
        print(f"  Síntomas: {', '.join(r['sintomas_coincidentes'])}")

    print("\n=== Cuestionario CHKT demo ===")
    chkt = evaluar_riesgo_chkt({
        "antecedente_familiar": True,
        "enfermedad_mama_previa": False,
        "mastografia_2_anos": False,
        "menstruando": True,
    })
    print(f"Puntaje: {chkt['puntaje']} — Nivel: {chkt['nivel'].upper()}")
    for rec in chkt["recomendaciones"]:
        print(f"  • {rec}")
