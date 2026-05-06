# database.py
import psycopg2
from typing import List, Dict, Any
from datetime import datetime

def obtener_conexion():
    return psycopg2.connect(
        host="localhost",
        database="sistema_experto",
        user="postgres",
        password="Pomerania2200"
    )

def guardar_evaluacion(resultados: List[Dict[str, Any]], sintomas_seleccionados: List[str]):
    """
    Guarda una sola fila por evaluación.
    - enfermedad_evaluada: la más probable (mayor puntaje)
    - enfermedades_posibles: lista de todas las encontradas con puntaje
    """
    if not resultados:
        print("No hay resultados para guardar.")
        return

    
    resultados_ordenados = sorted(resultados, key=lambda x: x["puntaje"], reverse=True)
    enfermedad_principal = resultados_ordenados[0]["enfermedad_evaluada"]

    
    todas = [f"{r['enfermedad_evaluada']} ({r['puntaje']} pts, {r['nivel_riesgo']})" for r in resultados_ordenados]
    posibles_texto = "; ".join(todas)

    sintomas_texto = ", ".join(sintomas_seleccionados)
    fecha_actual = datetime.now()

    try:
        conexion = obtener_conexion()
        cursor = conexion.cursor()

        consulta = """
        INSERT INTO registros_evaluacion
        (sintomas_ingresados, puntaje, nivel_riesgo, recomendacion, enfermedad_evaluada, enfermedades_posibles, fecha)
        VALUES (%s, %s, %s, %s, %s, %s, %s)
        """

        cursor.execute(consulta, (
            sintomas_texto,
            resultados_ordenados[0]["puntaje"],       
            resultados_ordenados[0]["nivel_riesgo"],   
            resultados_ordenados[0]["recomendacion"],  
            enfermedad_principal,
            posibles_texto,
            fecha_actual
        ))

        conexion.commit()
        cursor.close()
        conexion.close()
        print("Evaluación guardada correctamente (1 fila).")
    except Exception as error:
        print("Error al guardar la evaluación:", error)

def obtener_historial():
    try:
        conexion = obtener_conexion()
        cursor = conexion.cursor()

        consulta = """
        SELECT id_registro, sintomas_ingresados, puntaje, nivel_riesgo, recomendacion, fecha, enfermedad_evaluada, enfermedades_posibles
        FROM registros_evaluacion
        ORDER BY fecha DESC;
        """

        cursor.execute(consulta)
        registros = cursor.fetchall()

        historial = []
        for registro in registros:
            historial.append({
                "id": registro[0],
                "sintomas": registro[1],
                "puntaje": registro[2],
                "nivel_riesgo": registro[3],
                "recomendacion": registro[4],
                "fecha": registro[5].strftime("%Y-%m-%d %H:%M:%S") if registro[5] else "",
                "enfermedad_principal": registro[6],
                "enfermedades_posibles": registro[7]
            })

        cursor.close()
        conexion.close()
        return historial
    except Exception as error:
        print("Error al obtener historial:", error)
        return []

def borrar_todo_historial():
    """Elimina todos los registros y reinicia la secuencia del ID a 1."""
    try:
        conexion = obtener_conexion()
        cursor = conexion.cursor()
        cursor.execute("TRUNCATE TABLE registros_evaluacion RESTART IDENTITY;")
        conexion.commit()
        cursor.close()
        conexion.close()
        print("Historial eliminado y secuencia reiniciada.")
        return True
    except Exception as error:
        print("Error al borrar el historial:", error)
        return False