CREATE TABLE IF NOT EXISTS auditoria_seguridad (
    id SERIAL PRIMARY KEY,
    usuario VARCHAR(150),
    accion VARCHAR(100) NOT NULL,
    resultado VARCHAR(30) NOT NULL,
    detalle VARCHAR(500),
    ip VARCHAR(45),
    creado_en TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS tokens_revocados (
    jti VARCHAR(64) PRIMARY KEY,
    expira TIMESTAMPTZ NOT NULL,
    usuario VARCHAR(150) NOT NULL,
    revocado_en TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX IF NOT EXISTS idx_auditoria_usuario ON auditoria_seguridad(usuario);
CREATE INDEX IF NOT EXISTS idx_auditoria_creado ON auditoria_seguridad(creado_en);
