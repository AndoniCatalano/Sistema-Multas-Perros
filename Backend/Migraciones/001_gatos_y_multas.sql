CREATE TABLE IF NOT EXISTS gatos (
    id SERIAL PRIMARY KEY,
    tutorid INTEGER NOT NULL REFERENCES tutores(id),
    raza VARCHAR(120) NOT NULL,
    genero VARCHAR(20) NOT NULL,
    nombregato VARCHAR(120) NOT NULL,
    color VARCHAR(120) NOT NULL,
    edad VARCHAR(20) NOT NULL,
    tamanio VARCHAR(20) NOT NULL,
    foto TEXT NOT NULL,
    CONSTRAINT gatos_edad_check CHECK (edad IN ('Cachorro', 'Adulto', 'Anciano')),
    CONSTRAINT gatos_tamanio_check CHECK (tamanio IN ('Pequeño', 'Mediano', 'Grande'))
);

ALTER TABLE multas ADD COLUMN IF NOT EXISTS gatoid INTEGER;
ALTER TABLE multas ALTER COLUMN perroid DROP NOT NULL;

DO $$
BEGIN
    IF NOT EXISTS (
        SELECT 1 FROM pg_constraint
        WHERE conname = 'multas_gatoid_fkey'
    ) THEN
        ALTER TABLE multas
            ADD CONSTRAINT multas_gatoid_fkey
            FOREIGN KEY (gatoid) REFERENCES gatos(id);
    END IF;
END $$;

UPDATE multas SET perroid = NULL WHERE gatoid IS NOT NULL;
