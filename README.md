# Nuam Mantenedor - Sistema de Calificaciones Tributarias

Sistema Django completo para la gestión de calificaciones tributarias con soporte para montos, factores y carga masiva.

## Características

- ✅ CRUD completo de Calificaciones Tributarias (por monto y por factor)
- ✅ CRUD completo de Instrumentos
- ✅ Carga masiva desde archivos CSV
- ✅ Sistema de auditoría completo
- ✅ Validaciones de negocio (suma de factores ≤ 1, unicidad, etc.)
- ✅ Dashboard con estadísticas
- ✅ Interfaz moderna con Bootstrap 5

## Requisitos

- Python 3.8+
- Django 4.2+

## Instalación

1. Clonar o descargar el proyecto

2. Crear un entorno virtual (recomendado):
```bash
python -m venv venv
source venv/bin/activate  # En Windows: venv\Scripts\activate
```

3. Instalar dependencias:
```bash
pip install -r requirements.txt
```

4. Ejecutar migraciones:
```bash
python manage.py makemigrations
python manage.py migrate
```

5. Crear un superusuario:
```bash
python manage.py createsuperuser
```

6. Ejecutar el servidor de desarrollo:
```bash
python manage.py runserver
```

7. Acceder a la aplicación:
- Dashboard: http://127.0.0.1:8000/
- Admin: http://127.0.0.1:8000/admin/

## Estructura del Proyecto

```
nuam_mantenedor/
├── manage.py
├── requirements.txt
├── README.md
├── nuam_mantenedor/
│   ├── __init__.py
│   ├── settings.py
│   ├── urls.py
│   ├── wsgi.py
│   └── asgi.py
└── ratings/
    ├── __init__.py
    ├── models.py
    ├── views.py
    ├── urls.py
    ├── forms.py
    ├── admin.py
    ├── services/
    │   ├── __init__.py
    │   └── carga_masiva.py
    ├── templates/
    │   └── ratings/
    │       ├── base.html
    │       ├── dashboard.html
    │       ├── listar_calificaciones.html
    │       ├── crear_calificacion.html
    │       ├── carga_masiva.html
    │       ├── listar_instrumentos.html
    │       ├── crear_instrumento.html
    │       ├── eliminar_calificacion.html
    │       └── eliminar_instrumento.html
    └── migrations/
```

## Modelos

### Corredor
- `codigo`: Código único del corredor
- `nombre`: Nombre del corredor

### Instrumento
- `codigo`: Código del instrumento
- `nombre`: Nombre del instrumento
- `es_inscrito`: Boolean indicando si está inscrito
- `corredor`: ForeignKey a Corredor (solo para no inscritos)

### CalificacionTributaria
- `corredor`: ForeignKey a Corredor
- `instrumento`: ForeignKey a Instrumento
- `tipo`: MONTO, FACTOR o NO_INSCRITO
- `anio`: Año de la calificación
- `monto`: Monto (solo para tipo MONTO)
- `factor_8` a `factor_19`: Factores (solo para tipo FACTOR)
- `creado_por`: Usuario que creó el registro
- `creado_en`: Fecha de creación
- `actualizado_en`: Fecha de actualización

### Auditoria
- `usuario`: Usuario que realizó la acción
- `accion`: Tipo de acción realizada
- `descripcion`: Descripción detallada
- `fecha`: Fecha y hora de la acción

## Validaciones

1. **Suma de factores**: La suma de los factores 8-19 debe ser ≤ 1
2. **Unicidad**: No puede haber duplicados por corredor + instrumento + año + tipo
3. **Monto obligatorio**: Para tipo MONTO, el monto es obligatorio
4. **Corredor en no inscritos**: Los instrumentos no inscritos deben tener corredor

## Carga Masiva

### Formato CSV para Montos
```csv
corredor_codigo,instrumento_codigo,año,monto
COR001,INST001,2024,1500000.50
COR002,INST002,2024,2000000.00
```

### Formato CSV para Factores
```csv
corredor_codigo,instrumento_codigo,año,factor_8,factor_9,factor_10,factor_11,factor_12,factor_13,factor_14,factor_15,factor_16,factor_17,factor_18,factor_19
COR001,INST001,2024,0.1,0.1,0.1,0.1,0.1,0.1,0.1,0.1,0.1,0.1,0.1,0.1
```

## Desarrollo

Para desarrollo, el proyecto usa SQLite. Para producción, se recomienda usar PostgreSQL cambiando la configuración en `settings.py`.

## Licencia

Este proyecto es de uso interno.


