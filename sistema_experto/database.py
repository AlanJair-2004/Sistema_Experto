# database.py
# ============================================================
# Capa de acceso a datos para el Sistema Experto SaludDetect
# ------------------------------------------------------------
# Conexión PostgreSQL con psycopg2.
# Las credenciales se leen de variables de entorno; si no
# existen, se usan los valores por defecto (entorno local).
# ============================================================

import os
import psycopg2
from psycopg2.extras import RealDictCursor
from werkzeug.security import generate_password_hash, check_password_hash

# ============================================================
# CONFIGURACIÓN DE CONEXIÓN
# ============================================================
DB_CONFIG = {
    "host":     os.getenv("DB_HOST",     "localhost"),
    "port":     os.getenv("DB_PORT",     "5432"),
    "dbname":   os.getenv("DB_NAME",     "sistema_experto"),
    "user":     os.getenv("DB_USER",     "postgres"),
    "password": os.getenv("DB_PASSWORD", "Pomerania2200"),
}


def get_connection():
    """Devuelve una conexión nueva a PostgreSQL."""
    return psycopg2.connect(**DB_CONFIG)


# ============================================================
# USUARIOS
# ============================================================
def crear_usuario(usuario: str,
                  email: str,
                  password: str,
                  nombre: str,
                  sexo: str = None,
                  fecha_nacimiento: str = None,
                  rol: str = "paciente") -> tuple:
    """
    Registra un nuevo usuario.

    Retorna:
        (True,  usuario_id) si se creó correctamente.
        (False, mensaje_error) si falló (usuario/email duplicado, etc.).
    """
    password_hash = generate_password_hash(password)

    try:
        conn = get_connection()
        cur  = conn.cursor()
        cur.execute(
            """
            INSERT INTO usuarios
                (usuario, email, password_hash, nombre,
                 sexo, fecha_nacimiento, rol)
            VALUES (%s, %s, %s, %s, %s, %s, %s)
            RETURNING id;
            """,
            (usuario, email, password_hash, nombre,
             sexo, fecha_nacimiento, rol),
        )
        nuevo_id = cur.fetchone()[0]
        conn.commit()
        cur.close()
        conn.close()
        return True, nuevo_id

    except psycopg2.errors.UniqueViolation as e:
        # usuario o email ya existe
        if "usuarios_usuario_key" in str(e):
            return False, "El nombre de usuario ya está en uso."
        if "usuarios_email_key" in str(e):
            return False, "El correo electrónico ya está registrado."
        return False, "Datos duplicados."

    except Exception as e:
        print(f"[ERROR crear_usuario] {e}")
        return False, "Error al registrar usuario."


def autenticar_usuario(identificador: str, password: str) -> dict | None:
    """
    Verifica credenciales (acepta usuario o email como identificador).
    Retorna el dict del usuario si las credenciales son válidas, o
    None si no.

    El dict incluye: id, usuario, email, nombre, rol, fecha_nacimiento.
    NO incluye password_hash.
    """
    try:
        conn = get_connection()
        cur  = conn.cursor(cursor_factory=RealDictCursor)
        cur.execute(
            """
            SELECT id, usuario, email, password_hash, nombre, rol,
                   fecha_nacimiento, activo
            FROM   usuarios
            WHERE  (usuario = %s OR email = %s)
              AND  activo = TRUE
            LIMIT  1;
            """,
            (identificador, identificador),
        )
        row = cur.fetchone()

        if row and check_password_hash(row["password_hash"], password):
            # Actualizar último login
            cur.execute(
                "UPDATE usuarios SET ultimo_login = CURRENT_TIMESTAMP "
                "WHERE id = %s;",
                (row["id"],),
            )
            conn.commit()
            cur.close()
            conn.close()
            # Quitar el hash antes de devolver
            row.pop("password_hash", None)
            return dict(row)

        cur.close()
        conn.close()
        return None

    except Exception as e:
        print(f"[ERROR autenticar_usuario] {e}")
        return None


def obtener_usuario_por_id(usuario_id: int) -> dict | None:
    """Busca un usuario por su id."""
    try:
        conn = get_connection()
        cur  = conn.cursor(cursor_factory=RealDictCursor)
        cur.execute(
            """
            SELECT id, usuario, email, nombre, rol, sexo,
                   fecha_nacimiento, fecha_registro, ultimo_login
            FROM   usuarios
            WHERE  id = %s;
            """,
            (usuario_id,),
        )
        row = cur.fetchone()
        cur.close()
        conn.close()
        return dict(row) if row else None

    except Exception as e:
        print(f"[ERROR obtener_usuario_por_id] {e}")
        return None


# ============================================================
# EVALUACIONES (HISTORIAL)
# ============================================================
def guardar_evaluacion(usuario_id: int,
                       resultado_principal: dict,
                       sintomas_seleccionados: list,
                       factores_seleccionados: list = None) -> int | None:
    """
    Guarda el resultado principal de una evaluación.

    Parámetros:
        usuario_id            : id del usuario logueado.
        resultado_principal   : dict devuelto por
                                evaluar_todas_las_enfermedades()[0]
        sintomas_seleccionados: lista de etiquetas (str) de síntomas
        factores_seleccionados: (opcional) lista de etiquetas de factores

    Retorna:
        id de la evaluación insertada, o None si falló.
    """
    if factores_seleccionados is None:
        factores_seleccionados = []

    try:
        conn = get_connection()
        cur  = conn.cursor()

        sintomas_str = ", ".join(sintomas_seleccionados)

        cur.execute(
            """
            INSERT INTO registros_evaluacion
                (usuario_id, enfermedad, puntaje, puntaje_maximo,
                 porcentaje, nivel_riesgo, sintomas, recomendacion)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
            RETURNING id;
            """,
            (
                usuario_id,
                resultado_principal["enfermedad_evaluada"],
                resultado_principal["puntaje"],
                resultado_principal["puntaje_maximo"],
                resultado_principal.get("porcentaje", 0),
                resultado_principal["nivel_riesgo"],
                sintomas_str,
                resultado_principal.get("recomendacion", ""),
            ),
        )
        evaluacion_id = cur.fetchone()[0]

        # Guardar síntomas en tabla normalizada
        for sintoma in sintomas_seleccionados:
            cur.execute(
                """
                INSERT INTO evaluacion_sintomas
                    (evaluacion_id, sintoma_clave, sintoma_label)
                VALUES (%s, %s, %s);
                """,
                (evaluacion_id, sintoma[:50], sintoma),
            )

        # Guardar factores de riesgo (si los hay)
        for factor in factores_seleccionados:
            cur.execute(
                """
                INSERT INTO evaluacion_factores
                    (evaluacion_id, factor_clave, factor_label)
                VALUES (%s, %s, %s);
                """,
                (evaluacion_id, factor[:50], factor),
            )

        conn.commit()
        cur.close()
        conn.close()
        return evaluacion_id

    except Exception as e:
        print(f"[ERROR guardar_evaluacion] {e}")
        return None


def obtener_historial(usuario_id: int = None) -> list:
    """
    Obtiene el historial de evaluaciones.

    Si se especifica `usuario_id`, devuelve solo las de ese usuario.
    Si no, devuelve TODO el historial (uso administrativo).
    """
    try:
        conn = get_connection()
        cur  = conn.cursor(cursor_factory=RealDictCursor)

        if usuario_id is not None:
            cur.execute(
                """
                SELECT id, fecha, enfermedad, nivel_riesgo,
                       puntaje, puntaje_maximo, porcentaje,
                       sintomas, recomendacion
                FROM   registros_evaluacion
                WHERE  usuario_id = %s
                ORDER  BY fecha DESC;
                """,
                (usuario_id,),
            )
        else:
            cur.execute("SELECT * FROM v_historial_completo;")

        registros = [dict(r) for r in cur.fetchall()]
        cur.close()
        conn.close()
        return registros

    except Exception as e:
        print(f"[ERROR obtener_historial] {e}")
        return []


def borrar_historial_usuario(usuario_id: int) -> bool:
    """Borra todas las evaluaciones del usuario indicado."""
    try:
        conn = get_connection()
        cur  = conn.cursor()
        cur.execute(
            "DELETE FROM registros_evaluacion WHERE usuario_id = %s;",
            (usuario_id,),
        )
        conn.commit()
        cur.close()
        conn.close()
        return True

    except Exception as e:
        print(f"[ERROR borrar_historial_usuario] {e}")
        return False


def borrar_todo_historial() -> bool:
    """Borra TODO el historial (solo administradores)."""
    try:
        conn = get_connection()
        cur  = conn.cursor()
        cur.execute("DELETE FROM registros_evaluacion;")
        conn.commit()
        cur.close()
        conn.close()
        return True

    except Exception as e:
        print(f"[ERROR borrar_todo_historial] {e}")
        return False


def obtener_resumen_dashboard(usuario_id: int) -> dict:
    """
    Totales del historial y última evaluación (para KPIs en /inicio).

    Retorna claves: total_evaluaciones, ultima_fecha (datetime|None),
    ultima_enfermedad, ultima_nivel_riesgo.
    """
    try:
        conn = get_connection()
        cur = conn.cursor(cursor_factory=RealDictCursor)
        cur.execute(
            """
            SELECT COUNT(*)::int AS total
            FROM   registros_evaluacion
            WHERE  usuario_id = %s;
            """,
            (usuario_id,),
        )
        total = cur.fetchone()["total"]

        cur.execute(
            """
            SELECT fecha, enfermedad, nivel_riesgo
            FROM   registros_evaluacion
            WHERE  usuario_id = %s
            ORDER  BY fecha DESC
            LIMIT  1;
            """,
            (usuario_id,),
        )
        ult = cur.fetchone()
        cur.close()
        conn.close()

        if not ult:
            return {
                "total_evaluaciones": total,
                "ultima_fecha": None,
                "ultima_enfermedad": None,
                "ultima_nivel_riesgo": None,
            }

        return {
            "total_evaluaciones": total,
            "ultima_fecha": ult["fecha"],
            "ultima_enfermedad": ult["enfermedad"],
            "ultima_nivel_riesgo": ult["nivel_riesgo"],
        }

    except Exception as e:
        print(f"[ERROR obtener_resumen_dashboard] {e}")
        return {
            "total_evaluaciones": 0,
            "ultima_fecha": None,
            "ultima_enfermedad": None,
            "ultima_nivel_riesgo": None,
        }
