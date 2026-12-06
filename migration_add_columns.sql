-- Migración: Agregar columnas faltantes a tabla sesiones
-- Para ejecutar en PostgreSQL (Render)

-- Agregar columna intensidad_emocional si no existe
DO $$
BEGIN
    IF NOT EXISTS (
        SELECT 1 FROM information_schema.columns
        WHERE table_name='sesiones' AND column_name='intensidad_emocional'
    ) THEN
        ALTER TABLE sesiones ADD COLUMN intensidad_emocional INTEGER;
        RAISE NOTICE 'Columna intensidad_emocional agregada';
    ELSE
        RAISE NOTICE 'Columna intensidad_emocional ya existe';
    END IF;
END $$;

-- Agregar columna pensamiento_asociado si no existe
DO $$
BEGIN
    IF NOT EXISTS (
        SELECT 1 FROM information_schema.columns
        WHERE table_name='sesiones' AND column_name='pensamiento_asociado'
    ) THEN
        ALTER TABLE sesiones ADD COLUMN pensamiento_asociado TEXT;
        RAISE NOTICE 'Columna pensamiento_asociado agregada';
    ELSE
        RAISE NOTICE 'Columna pensamiento_asociado ya existe';
    END IF;
END $$;

-- Verificar que las columnas existen
SELECT column_name, data_type
FROM information_schema.columns
WHERE table_name = 'sesiones'
AND column_name IN ('intensidad_emocional', 'pensamiento_asociado');
