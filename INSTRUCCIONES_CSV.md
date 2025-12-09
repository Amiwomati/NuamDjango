# Archivos CSV de Prueba para Carga Masiva

## 📋 Archivos Generados

1. **ejemplo_carga_montos.csv** - Para cargar calificaciones por monto
2. **ejemplo_carga_factores.csv** - Para cargar calificaciones por factor

## 📝 Formato de Archivos

### Para Montos (ejemplo_carga_montos.csv)

**Columnas requeridas:**

- `corredor_codigo`: Código del corredor (se crea automáticamente si no existe)
- `instrumento_codigo`: Código del instrumento (debe existir previamente)
- `año`: Año de la calificación (número entero)
- `monto`: Monto en formato decimal (puede usar punto o coma como separador)

**Ejemplo:**

```csv
corredor_codigo,instrumento_codigo,año,monto
COR001,INST001,2024,1500000.50
COR002,INST002,2024,2500000.00
```

### Para Factores (ejemplo_carga_factores.csv)

**Columnas requeridas:**

- `corredor_codigo`: Código del corredor
- `instrumento_codigo`: Código del instrumento
- `año`: Año de la calificación
- `factor_8` a `factor_19`: Valores decimales (la suma debe ser ≤ 1.0)

**Ejemplo:**

```csv
corredor_codigo,instrumento_codigo,año,factor_8,factor_9,...,factor_19
COR001,INST001,2024,0.05,0.08,0.10,...,0.06
```

## ⚠️ Importante

### Antes de Cargar los CSV:

1. **Crear los Instrumentos primero:**

   - Los instrumentos deben existir en la base de datos antes de cargar las calificaciones
   - Ve a: `/instrumentos/nuevo/` y crea los instrumentos necesarios
   - Ejemplos de códigos en los CSV: INST001, INST002, INST003

2. **Los Corredores se crean automáticamente:**

   - Si un corredor no existe, se creará automáticamente con el código proporcionado
   - Ejemplos: COR001, COR002, COR003

3. **Validaciones:**
   - **Montos**: Deben ser mayores a 0
   - **Factores**: La suma de todos los factores (8-19) debe ser ≤ 1.0
   - **Unicidad**: No puede haber duplicados por corredor + instrumento + año + tipo

## 🚀 Cómo Usar

1. **Crear Instrumentos de Prueba:**

   ```
   - Ve a: http://127.0.0.1:8000/instrumentos/nuevo/
   - Crea al menos: INST001, INST002, INST003
   ```

2. **Cargar Montos:**

   ```
   - Ve a: http://127.0.0.1:8000/carga/montos/
   - Selecciona: ejemplo_carga_montos.csv
   - Haz clic en "Cargar Archivo"
   ```

3. **Cargar Factores:**
   ```
   - Ve a: http://127.0.0.1:8000/carga/factores/
   - Selecciona: ejemplo_carga_factores.csv
   - Haz clic en "Cargar Archivo"
   ```

## 📊 Datos de Ejemplo Incluidos

### Montos:

- 10 registros de ejemplo
- Años: 2023 y 2024
- Montos variados entre 1,400,000 y 3,200,000

### Factores:

- 8 registros de ejemplo
- Todos los factores suman exactamente 1.0 o menos
- Años: 2023 y 2024

## 🔍 Verificar Resultados

Después de cargar, puedes verificar:

- Lista de calificaciones: http://127.0.0.1:8000/calificaciones/
- Dashboard: http://127.0.0.1:8000/

## ⚡ Notas

- Los archivos usan codificación UTF-8
- Los decimales pueden usar punto (.) o coma (,) como separador
- Si hay errores, se mostrarán mensajes específicos por cada fila problemática
- Los registros existentes se actualizarán automáticamente (update_or_create)
