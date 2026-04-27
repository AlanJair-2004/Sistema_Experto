# app.py
from flask import Flask, request, jsonify, render_template
from motor_experto import evaluar_todas_las_enfermedades, SINTOMAS_UNIVERSALES
from database import guardar_evaluacion, obtener_historial, borrar_todo_historial

app = Flask(__name__)

@app.route("/")
def inicio():
    # Pasamos la lista de síntomas universales al frontend
    return render_template("index.html", sintomas=SINTOMAS_UNIVERSALES)

@app.route("/borrar_historial", methods=["POST"])
def borrar_historial():
    exito = borrar_todo_historial()
    if exito:
        return jsonify({"mensaje": "Historial eliminado correctamente."}), 200
    else:
        return jsonify({"error": "No se pudo borrar el historial."}), 500
    
@app.route("/evaluar", methods=["POST"])
def evaluar():
    datos = request.get_json()
    if not datos or "sintomas" not in datos:
        return jsonify({"error": "Debes enviar una lista de síntomas."}), 400

    sintomas_usuario = datos["sintomas"]
    sintomas_validos = [s for s in sintomas_usuario if s in SINTOMAS_UNIVERSALES]

    if not sintomas_validos:
        return jsonify({"error": "No se seleccionó ningún síntoma reconocido."}), 400

    resultados = evaluar_todas_las_enfermedades(sintomas_validos)

    # Guardar en la base de datos (una sola fila con la mejor coincidencia + resto)
    if resultados:
        guardar_evaluacion(resultados, sintomas_validos)

    return jsonify(resultados)

@app.route("/historial")
def historial():
    registros = obtener_historial()
    return render_template("historial.html", registros=registros)

if __name__ == "__main__":
    app.run(debug=True)