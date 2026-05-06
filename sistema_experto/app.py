# app.py
from flask import Flask, request, jsonify, render_template, session, redirect, url_for, flash
from flask_sqlalchemy import SQLAlchemy
from functools import wraps
from motor_experto import evaluar_todas_las_enfermedades, SINTOMAS_UNIVERSALES
from database import guardar_evaluacion, obtener_historial, borrar_todo_historial

app = Flask(__name__)

app.secret_key = "clave_secreta"

app.config['SQLALCHEMY_DATABASE_URI'] = 'postgresql://postgres:Pomerania2200@localhost:5432/sistema_experto'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)

# ============================================================
# USUARIOS DEMO (en producción esto debería ir a BD con hash)
# ============================================================
USUARIOS_DEMO = {
    "admin":   {"password": "admin123", "nombre": "Administrador"},
    "doctor":  {"password": "doctor123", "nombre": "Dr. García"},
    "demo":    {"password": "demo1234", "nombre": "Usuario Demo"},
}

# ============================================================
# DECORADOR para proteger rutas
# ============================================================
def login_requerido(f):
    @wraps(f)
    def decorada(*args, **kwargs):
        if "usuario" not in session:
            return redirect(url_for("login"))
        return f(*args, **kwargs)
    return decorada

# ============================================================
# CONTEXT PROCESSOR — disponible en todos los templates
# ============================================================
@app.context_processor
def inyectar_usuario():
    return {
        "usuario_actual": session.get("usuario"),
        "nombre_actual":  session.get("nombre"),
    }

# ============================================================
# RUTAS DE AUTENTICACIÓN
# ============================================================
@app.route("/login", methods=["GET", "POST"])
def login():
    # Si ya está logueado, redirige a inicio
    if "usuario" in session:
        return redirect(url_for("inicio"))

    if request.method == "POST":
        datos = request.get_json() if request.is_json else request.form
        usuario = datos.get("usuario", "").strip()
        password = datos.get("password", "")

        if usuario in USUARIOS_DEMO and USUARIOS_DEMO[usuario]["password"] == password:
            session["usuario"] = usuario
            session["nombre"]  = USUARIOS_DEMO[usuario]["nombre"]
            if request.is_json:
                return jsonify({"ok": True, "redirect": url_for("inicio")})
            return redirect(url_for("inicio"))
        else:
            if request.is_json:
                return jsonify({"ok": False, "error": "Usuario o contraseña incorrectos"}), 401
            flash("Usuario o contraseña incorrectos", "error")

    return render_template("login.html")

@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))

@app.route("/invitado")
def invitado():
    """Continuar sin login — sesión marcada como invitado."""
    session["usuario"] = "invitado"
    session["nombre"]  = "Invitado"
    return redirect(url_for("inicio"))

# ============================================================
# RUTAS PRINCIPALES (protegidas)
# ============================================================
@app.route("/")
@login_requerido
def inicio():
    return render_template("index.html", sintomas=SINTOMAS_UNIVERSALES)

@app.route("/evaluacion")
@login_requerido
def evaluacion():
    return render_template("evaluacion.html", sintomas=SINTOMAS_UNIVERSALES)

@app.route("/borrar_historial", methods=["POST"])
@login_requerido
def borrar_historial():
    exito = borrar_todo_historial()
    if exito:
        return jsonify({"mensaje": "Historial eliminado correctamente."}), 200
    else:
        return jsonify({"error": "No se pudo borrar el historial."}), 500

@app.route("/evaluar", methods=["POST"])
@login_requerido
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
@login_requerido
def resultado():
    resultado = session.get("resultado")

    if not resultado:
        return "No hay resultados disponibles"

    return render_template("resultado.html", resultado=resultado)

@app.route("/historial")
@login_requerido
def historial():
    registros = obtener_historial()
    return render_template("historial.html", registros=registros)

if __name__ == "__main__":
    app.run(debug=True)
