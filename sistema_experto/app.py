# app.py
from flask import Flask, request, jsonify, render_template, session
from flask_sqlalchemy import SQLAlchemy
from motor_experto import evaluar_todas_las_enfermedades, SINTOMAS_UNIVERSALES
from database import guardar_evaluacion, obtener_historial, borrar_todo_historial
from flask import session

app = Flask(__name__)

app.secret_key = "clave_secreta"

app.config['SQLALCHEMY_DATABASE_URI'] = 'postgresql://postgres:Pomerania2200@localhost:5432/sistema_experto'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)

@app.route("/")
def inicio():
    # Pasamos la lista de síntomas universales al frontend
    return render_template("index.html", sintomas=SINTOMAS_UNIVERSALES)

@app.route("/evaluacion")
def evaluacion():
    return render_template("evaluacion.html", sintomas=SINTOMAS_UNIVERSALES)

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

    if resultados:
        guardar_evaluacion(resultados, sintomas_validos)
        resultado = resultados[0]
        otras = resultados[1:]
        resultado["otras_enfermedades"] = otras
        session["resultado"] = resultado
    else:
        session["resultado"] = None

    return jsonify({"ok": True})

@app.route("/resultado")
def resultado():
    resultado = session.get("resultado")

    if not resultado:
        return "No hay resultados disponibles"

    return render_template("resultado.html", resultado=resultado)

@app.route("/historial")
def historial():
    registros = obtener_historial()
    return render_template("historial.html", registros=registros)

if __name__ == "__main__":
    app.run(debug=True)