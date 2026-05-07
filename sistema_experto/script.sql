-- ============================================================
-- Sistema Experto SaludDetect — Script de base de datos
-- ============================================================
-- PostgreSQL 13+
--
-- USO:
--   1. Crear la base de datos (si no existe):
--      createdb -U postgres sistema_experto
--   2. Ejecutar este script:
--      psql -U postgres -d sistema_experto -f script.sql
--
-- Este script es IDEMPOTENTE: puede ejecutarse varias veces
-- sin error (usa DROP IF EXISTS al inicio).
-- ============================================================

-- Limpieza previa (opcional, para entornos de desarrollo)
DROP TABLE IF EXISTS evaluacion_sintomas    CASCADE;
DROP TABLE IF EXISTS evaluacion_factores    CASCADE;
DROP TABLE IF EXISTS registros_evaluacion   CASCADE;
DROP TABLE IF EXISTS usuarios               CASCADE;

-- ============================================================
-- TABLA: usuarios
-- ------------------------------------------------------------
-- Almacena las cuentas que pueden iniciar sesión en el sistema.
-- La contraseña SE GUARDA HASHEADA con werkzeug.security
-- (generate_password_hash) — NUNCA en texto plano.
-- ============================================================
CREATE TABLE usuarios (
    id              SERIAL          PRIMARY KEY,
    usuario         VARCHAR(50)     UNIQUE NOT NULL,
    email           VARCHAR(120)    UNIQUE NOT NULL,
    password_hash   VARCHAR(255)    NOT NULL,
    nombre          VARCHAR(120)    NOT NULL,
    sexo            CHAR(1)         CHECK (sexo IN ('F','M','O')),
    fecha_nacimiento DATE,
    rol             VARCHAR(20)     NOT NULL DEFAULT 'paciente'
                                    CHECK (rol IN ('paciente','medico','admin')),
    activo          BOOLEAN         NOT NULL DEFAULT TRUE,
    fecha_registro  TIMESTAMP       NOT NULL DEFAULT CURRENT_TIMESTAMP,
    ultimo_login    TIMESTAMP
);

CREATE INDEX idx_usuarios_email   ON usuarios(email);
CREATE INDEX idx_usuarios_usuario ON usuarios(usuario);

-- ============================================================
-- TABLA: registros_evaluacion
-- ------------------------------------------------------------
-- Cada fila = una evaluación realizada por un usuario.
-- La FK a usuarios usa ON DELETE CASCADE: si el usuario se
-- elimina, también su historial.
-- ============================================================
CREATE TABLE registros_evaluacion (
    id                  SERIAL          PRIMARY KEY,
    usuario_id          INTEGER         NOT NULL
                                        REFERENCES usuarios(id)
                                        ON DELETE CASCADE,
    fecha               TIMESTAMP       NOT NULL DEFAULT CURRENT_TIMESTAMP,
    enfermedad          VARCHAR(120)    NOT NULL,
    puntaje             INTEGER         NOT NULL,
    puntaje_maximo      INTEGER         NOT NULL,
    porcentaje          NUMERIC(5,2),
    nivel_riesgo        VARCHAR(20)     NOT NULL
                                        CHECK (nivel_riesgo IN ('bajo','moderado','alto')),
    sintomas            TEXT,           -- síntomas separados por coma
    recomendacion       TEXT
);

CREATE INDEX idx_evaluacion_usuario ON registros_evaluacion(usuario_id);
CREATE INDEX idx_evaluacion_fecha   ON registros_evaluacion(fecha DESC);
CREATE INDEX idx_evaluacion_riesgo  ON registros_evaluacion(nivel_riesgo);

-- ============================================================
-- TABLA: evaluacion_sintomas (relación N:M normalizada — opcional)
-- ------------------------------------------------------------
-- Si en el futuro se quiere consultar "qué evaluaciones
-- incluyeron el síntoma X" o generar estadísticas, esta tabla
-- es más eficiente que parsear el TEXT de registros_evaluacion.
-- ============================================================
CREATE TABLE evaluacion_sintomas (
    id              SERIAL      PRIMARY KEY,
    evaluacion_id   INTEGER     NOT NULL
                                REFERENCES registros_evaluacion(id)
                                ON DELETE CASCADE,
    sintoma_clave   VARCHAR(50) NOT NULL,
    sintoma_label   VARCHAR(150)
);

CREATE INDEX idx_eval_sint_evaluacion ON evaluacion_sintomas(evaluacion_id);
CREATE INDEX idx_eval_sint_clave      ON evaluacion_sintomas(sintoma_clave);

-- ============================================================
-- TABLA: evaluacion_factores (factores de riesgo CaMa)
-- ------------------------------------------------------------
-- Guarda los factores de riesgo seleccionados en cada
-- evaluación de cáncer de mama (CHKT en Línea).
-- ============================================================
CREATE TABLE evaluacion_factores (
    id              SERIAL      PRIMARY KEY,
    evaluacion_id   INTEGER     NOT NULL
                                REFERENCES registros_evaluacion(id)
                                ON DELETE CASCADE,
    factor_clave    VARCHAR(50) NOT NULL,
    factor_label    VARCHAR(200)
);

CREATE INDEX idx_eval_fact_evaluacion ON evaluacion_factores(evaluacion_id);

-- ============================================================
-- USUARIO ADMINISTRADOR INICIAL
-- ------------------------------------------------------------
-- Hash de "admin123" generado con werkzeug.generate_password_hash
-- (método pbkdf2:sha256, 600,000 iteraciones).
--
-- Para producción: cambiar esta contraseña INMEDIATAMENTE
-- después de la primera ejecución.
--
-- Hash de ejemplo (válido para "admin123"):
--   pbkdf2:sha256:600000$xxxxxxxxxxxxxxx$...
-- Como el hash incluye sal aleatoria, lo ideal es generarlo
-- desde Python al instalar el sistema:
--
--   from werkzeug.security import generate_password_hash
--   print(generate_password_hash("admin123"))
--
-- Aquí dejamos un hash válido pre-calculado para "admin123":
-- ============================================================
INSERT INTO usuarios (usuario, email, password_hash, nombre, rol)
VALUES (
    'admin',
    'admin@saluddetect.local',
    'scrypt:32768:8:1$vbqpeD1U1qX3Kaof$a19240ef4b64e026945a3e1555bbf533f513acf35e5594836cc424918d6016dc3c81f4b9c47bf457dabfac5598e1b4250fb9a8b0c1333b2d4d86d8c515b9e61a',
    'Administrador del Sistema',
    'admin'
);

-- ============================================================
-- VISTA: v_historial_completo
-- ------------------------------------------------------------
-- Conveniente para mostrar el historial con datos del usuario.
-- ============================================================
CREATE OR REPLACE VIEW v_historial_completo AS
SELECT
    re.id,
    re.fecha,
    u.usuario,
    u.nombre        AS nombre_usuario,
    re.enfermedad,
    re.nivel_riesgo,
    re.puntaje,
    re.puntaje_maximo,
    re.porcentaje,
    re.sintomas,
    re.recomendacion
FROM registros_evaluacion re
JOIN usuarios u ON re.usuario_id = u.id
ORDER BY re.fecha DESC;

-- ============================================================
-- Verificación
-- ============================================================
SELECT 'Tablas creadas:' AS info;
SELECT tablename
FROM   pg_tables
WHERE  schemaname = 'public'
ORDER  BY tablename;

SELECT 'Usuarios iniciales:' AS info;
SELECT id, usuario, email, nombre, rol, fecha_registro
FROM   usuarios;
