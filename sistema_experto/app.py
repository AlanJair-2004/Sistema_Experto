# app.py
# ============================================================
# Sistema Experto MedDetect — Servidor Flask
# ------------------------------------------------------------
# - Login y registro REAL contra PostgreSQL (sin modo invitado).
# - Sesiones con Flask session.
# - Las rutas protegidas requieren @login_requerido.
# ============================================================

from datetime import date, datetime

from flask import (
    Flask, request, jsonify, render_template,
    session, redirect, url_for, flash
)
from functools import wraps

from motor_experto import (
    evaluar_todas_las_enfermedades,
    evaluar_riesgo_chkt,
    SINTOMAS_UNIVERSALES,
    FACTORES_RIESGO_CAMA,
    base_conocimiento,
)
from database import (
    crear_usuario,
    autenticar_usuario,
    obtener_usuario_por_id,
    guardar_evaluacion,
    obtener_historial,
    borrar_historial_usuario,
    obtener_resumen_dashboard,
)

# Días sin evaluación tras los cuales mostramos “consulta preventiva pendiente”.
DIAS_RECOMENDADOS_ENTRE_EVAL = 28


# ============================================================
# UTILIDADES
# ============================================================
def _calcular_edad(fecha_nac):
    """
    Devuelve la edad en años a partir de un objeto `date` o de
    una cadena ISO (YYYY-MM-DD).  Devuelve None si no se puede
    interpretar la fecha.
    """
    if not fecha_nac:
        return None
    if isinstance(fecha_nac, str):
        try:
            fecha_nac = datetime.strptime(fecha_nac[:10], "%Y-%m-%d").date()
        except ValueError:
            return None
    if not isinstance(fecha_nac, date):
        return None
    hoy = date.today()
    edad = hoy.year - fecha_nac.year - (
        (hoy.month, hoy.day) < (fecha_nac.month, fecha_nac.day)
    )
    return edad if 0 <= edad <= 120 else None

app = Flask(__name__)

# ------------------------------------------------------------
# Configuración
# ------------------------------------------------------------
# IMPORTANTE: en producción, esta clave debe leerse de una
# variable de entorno y ser un valor aleatorio largo.
app.secret_key = "cambia-esta-clave-en-produccion-123456"


# ============================================================
# DECORADOR — protección de rutas
# ============================================================
def login_requerido(f):
    """Redirige a /login si el usuario no tiene sesión activa."""
    @wraps(f)
    def decorada(*args, **kwargs):
        if "usuario_id" not in session:
            flash("Debes iniciar sesión para acceder.", "info")
            return redirect(url_for("login"))
        return f(*args, **kwargs)
    return decorada


def admin_requerido(f):
    """Solo permite el paso a usuarios con rol 'admin'."""
    @wraps(f)
    def decorada(*args, **kwargs):
        if "usuario_id" not in session:
            return redirect(url_for("login"))
        if session.get("rol") != "admin":
            flash("Acción no autorizada.", "error")
            return redirect(url_for("inicio"))
        return f(*args, **kwargs)
    return decorada


# ============================================================
# CONTEXT PROCESSOR — variables globales en plantillas
# ============================================================
@app.context_processor
def inyectar_usuario():
    return {
        "usuario_actual": session.get("usuario"),
        "nombre_actual":  session.get("nombre"),
        "rol_actual":     session.get("rol"),
    }


# ============================================================
# RUTAS DE AUTENTICACIÓN
# ============================================================
@app.route("/login", methods=["GET", "POST"])
def login():
    # Si ya hay sesión, vamos al inicio
    if "usuario_id" in session:
        return redirect(url_for("inicio"))

    if request.method == "POST":
        datos = request.get_json() if request.is_json else request.form
        identificador = datos.get("usuario", "").strip()
        password      = datos.get("password", "")

        if not identificador or not password:
            msg = "Usuario y contraseña son obligatorios."
            if request.is_json:
                return jsonify({"ok": False, "error": msg}), 400
            flash(msg, "error")
            return render_template("login.html")

        usuario = autenticar_usuario(identificador, password)

        if usuario:
            session["usuario_id"] = usuario["id"]
            session["usuario"]    = usuario["usuario"]
            session["nombre"]     = usuario["nombre"]
            session["rol"]        = usuario["rol"]
            fnac = usuario.get("fecha_nacimiento")
            session["fecha_nacimiento"] = fnac.isoformat() if fnac else None

            if request.is_json:
                return jsonify({"ok": True, "redirect": url_for("inicio")})
            return redirect(url_for("inicio"))

        # Credenciales inválidas
        msg = "Usuario o contraseña incorrectos."
        if request.is_json:
            return jsonify({"ok": False, "error": msg}), 401
        flash(msg, "error")

    return render_template("login.html")


@app.route("/registro", methods=["GET", "POST"])
def registro():
    """Registro de nuevos usuarios."""
    if "usuario_id" in session:
        return redirect(url_for("inicio"))

    if request.method == "POST":
        datos = request.get_json() if request.is_json else request.form

        usuario = datos.get("usuario", "").strip()
        email   = datos.get("email", "").strip().lower()
        nombre  = datos.get("nombre", "").strip()
        password  = datos.get("password", "")
        password2 = datos.get("password2", "")
        sexo    = datos.get("sexo") or None
        fecha_nac = datos.get("fecha_nacimiento") or None

        # ---- Validaciones ----
        errores = []
        if not usuario or len(usuario) < 4:
            errores.append("El usuario debe tener al menos 4 caracteres.")
        if not email or "@" not in email:
            errores.append("Correo electrónico inválido.")
        if not nombre:
            errores.append("El nombre es obligatorio.")
        if len(password) < 8:
            errores.append("La contraseña debe tener al menos 8 caracteres.")
        if password != password2:
            errores.append("Las contraseñas no coinciden.")

        if errores:
            if request.is_json:
                return jsonify({"ok": False, "errores": errores}), 400
            for e in errores:
                flash(e, "error")
            return render_template("registro.html")

        # ---- Crear usuario ----
        ok, info = crear_usuario(
            usuario=usuario,
            email=email,
            password=password,
            nombre=nombre,
            sexo=sexo,
            fecha_nacimiento=fecha_nac,
        )

        if ok:
            # Auto-login tras el registro
            session["usuario_id"] = info
            session["usuario"]    = usuario
            session["nombre"]     = nombre
            session["rol"]        = "paciente"
            session["fecha_nacimiento"] = fecha_nac or None

            if request.is_json:
                return jsonify({"ok": True, "redirect": url_for("inicio")})
            flash(f"¡Bienvenido(a), {nombre}! Tu cuenta fue creada.", "success")
            return redirect(url_for("inicio"))

        # info contiene el mensaje de error
        if request.is_json:
            return jsonify({"ok": False, "error": info}), 400
        flash(info, "error")

    return render_template("registro.html")


@app.route("/logout")
def logout():
    nombre = session.get("nombre", "")
    session.clear()
    flash(f"Hasta pronto{', ' + nombre if nombre else ''}.", "info")
    return redirect(url_for("landing"))


# ============================================================
# LANDING PÚBLICA (sin sesión)
# ------------------------------------------------------------
# "/" es la portada MedDetect para visitantes. Si ya hay sesión,
# redirige al panel /inicio para no mostrar dos "homes".
# ============================================================
@app.route("/")
def landing():
    if "usuario_id" in session:
        return redirect(url_for("inicio"))
    return render_template("landing.html")


# ============================================================
# RUTAS PRINCIPALES (protegidas)
# ============================================================
@app.route("/inicio")
@login_requerido
def inicio():
    uid = session["usuario_id"]
    dashboard = obtener_resumen_dashboard(uid)
    ultima = dashboard.get("ultima_fecha")
    dias_desde = None
    ultima_fmt = None
    if ultima is not None:
        if isinstance(ultima, datetime):
            udt = ultima.date()
        elif isinstance(ultima, date):
            udt = ultima
        else:
            udt = ultima
        dias_desde = (date.today() - udt).days
        ultima_fmt = udt.strftime("%d/%m/%Y")

    total_ev = int(dashboard.get("total_evaluaciones") or 0)
    if total_ev == 0:
        consulta_estado = "primera"
    elif dias_desde is not None and dias_desde >= DIAS_RECOMENDADOS_ENTRE_EVAL:
        consulta_estado = "recordatorio"
    else:
        consulta_estado = "al_dia"

    motor_stats = {
        "num_enfermedades": len(base_conocimiento),
        "num_sintomas": len(SINTOMAS_UNIVERSALES),
    }

    return render_template(
        "index.html",
        sintomas=SINTOMAS_UNIVERSALES,
        dashboard=dashboard,
        dashboard_dias_desde_ultima=dias_desde,
        dashboard_ultima_fmt=ultima_fmt,
        consulta_estado=consulta_estado,
        dias_recomendados_eval=DIAS_RECOMENDADOS_ENTRE_EVAL,
        motor_stats=motor_stats,
    )


@app.route("/evaluacion")
@login_requerido
def evaluacion():
    # Pre-llenar el slider de edad con la edad calculada desde
    # la fecha de nacimiento del usuario (si la tiene registrada).
    edad_inicial = _calcular_edad(session.get("fecha_nacimiento"))
    if edad_inicial is None:
        # Si por algún motivo no está en la sesión, intentamos
        # recuperarla de la base de datos.
        u = obtener_usuario_por_id(session["usuario_id"])
        if u:
            fnac = u.get("fecha_nacimiento")
            session["fecha_nacimiento"] = fnac.isoformat() if fnac else None
            edad_inicial = _calcular_edad(fnac)

    return render_template(
        "evaluacion.html",
        sintomas=SINTOMAS_UNIVERSALES,
        factores=FACTORES_RIESGO_CAMA,
        edad_inicial=edad_inicial,
        edad_desde_registro=edad_inicial is not None,
    )


@app.route("/evaluar", methods=["POST"])
@login_requerido
def evaluar():
    datos = request.get_json()
    if not datos or "sintomas" not in datos:
        return jsonify({"error": "Debes enviar una lista de síntomas."}), 400

    sintomas_usuario = datos["sintomas"]
    factores_usuario = datos.get("factores_riesgo", [])

    sintomas_validos = [s for s in sintomas_usuario if s in SINTOMAS_UNIVERSALES]
    factores_validos = [f for f in factores_usuario if f in FACTORES_RIESGO_CAMA]

    # Edad: si el cliente no la envía, se intenta calcular desde
    # la fecha de nacimiento guardada en sesión.
    try:
        edad_envio = int(datos.get("edad")) if datos.get("edad") not in (None, "") else None
    except (TypeError, ValueError):
        edad_envio = None
    if edad_envio is None:
        edad_envio = _calcular_edad(session.get("fecha_nacimiento"))
    if edad_envio is not None and not (0 <= edad_envio <= 120):
        edad_envio = None

    if not sintomas_validos:
        return jsonify({
            "error": "No se seleccionó ningún síntoma reconocido."
        }), 400

    resultados = evaluar_todas_las_enfermedades(
        sintomas_validos, factores_validos, edad=edad_envio
    )

    if not resultados:
        session["resultado"] = None
        return jsonify({"ok": True, "vacio": True})

    # Etiquetas legibles para guardar en BD y mostrar
    sintomas_labels = [SINTOMAS_UNIVERSALES[s] for s in sintomas_validos]
    factores_labels = [FACTORES_RIESGO_CAMA[f] for f in factores_validos]

    resultado = resultados[0]
    resultado["otras_enfermedades"] = resultados[1:]

    # Guardar en BD asociado al usuario logueado
    guardar_evaluacion(
        usuario_id=session["usuario_id"],
        resultado_principal=resultado,
        sintomas_seleccionados=sintomas_labels,
        factores_seleccionados=factores_labels,
    )

    session["resultado"] = resultado
    return jsonify({"ok": True})


@app.route("/resultado")
@login_requerido
def resultado():
    resultado = session.get("resultado")
    if not resultado:
        flash("No hay resultados disponibles. Realiza una evaluación.", "info")
        return redirect(url_for("evaluacion"))
    return render_template("resultado.html", resultado=resultado)


@app.route("/historial")
@login_requerido
def historial():
    # Cada usuario ve SOLO su propio historial
    registros = obtener_historial(usuario_id=session["usuario_id"])
    return render_template("historial.html", registros=registros)


@app.route("/borrar_historial", methods=["POST"])
@login_requerido
def borrar_historial():
    exito = borrar_historial_usuario(session["usuario_id"])
    if exito:
        return jsonify({"mensaje": "Historial eliminado correctamente."}), 200
    return jsonify({"error": "No se pudo borrar el historial."}), 500


# ============================================================
# Módulo cáncer de mama — Guía + CHKT (F6)
# Ruta canónica: /modulos/cancer-mama
# /chkt redirige GET → canónica; POST sigue atendido en ambas URLs.
# ============================================================
def _chkt_handle():
    if request.method == "POST":
        datos = request.get_json() or request.form
        respuestas = {
            "antecedente_familiar":   datos.get("antecedente_familiar")  in (True, "true", "on", "1"),
            "enfermedad_mama_previa": datos.get("enfermedad_mama_previa") in (True, "true", "on", "1"),
            "mastografia_2_anos":     datos.get("mastografia_2_anos")     in (True, "true", "on", "1"),
            "menstruando":            datos.get("menstruando")            in (True, "true", "on", "1"),
            "terapia_hormonal_5":     datos.get("terapia_hormonal_5")     in (True, "true", "on", "1"),
        }
        evaluacion = evaluar_riesgo_chkt(respuestas)
        return jsonify({"ok": True, "evaluacion": evaluacion})

    return render_template("chkt.html")


@app.route("/modulos/cancer-mama", methods=["GET", "POST"])
@login_requerido
def modulos_cancer_mama():
    return _chkt_handle()


@app.route("/chkt", methods=["GET", "POST"])
@login_requerido
def chkt():
    if request.method == "GET":
        return redirect(url_for("modulos_cancer_mama"), code=301)
    return _chkt_handle()


# ============================================================
# RUTA DE DESARROLLO — Styleguide del Design System
# Solo disponible cuando la app corre en modo debug. No requiere
# login. Muestra paleta, tipografía y componentes nuevos para
# validar visualmente el rediseño antes de aplicarlo a producción.
# ============================================================
@app.route("/styleguide")
def styleguide():
    if not app.debug:
        return render_template("404.html"), 404
    return render_template("styleguide.html")


# ============================================================
# Manejo de errores
# ============================================================
@app.errorhandler(404)
def no_encontrado(_):
    return render_template("404.html"), 404


# ============================================================
# Punto de entrada
# ============================================================
if __name__ == "__main__":
    app.run(debug=True, host="0.0.0.0", port=5000)
