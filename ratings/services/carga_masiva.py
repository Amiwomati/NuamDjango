import csv
import io
from decimal import Decimal, InvalidOperation
from django.contrib.auth.models import User
from ratings.models import Corredor, Instrumento, CalificacionTributaria, Auditoria


def cargar_montos_desde_csv(archivo, usuario):
    """
    Carga calificaciones por monto desde un archivo CSV.
    Formato esperado: corredor_codigo,instrumento_codigo,año,monto
    """
    errores = []
    exitosos = 0
    actualizados = 0
    creados = 0

    try:
        # Leer el archivo CSV
        contenido = archivo.read().decode('utf-8')
        archivo_csv = io.StringIO(contenido)
        reader = csv.DictReader(archivo_csv)

        # Validar columnas requeridas
        columnas_requeridas = ['corredor_codigo', 'instrumento_codigo', 'año', 'monto']
        if not all(col in reader.fieldnames for col in columnas_requeridas):
            errores.append("El archivo CSV debe contener las columnas: corredor_codigo, instrumento_codigo, año, monto")
            return errores, exitosos, actualizados, creados

        for fila_num, fila in enumerate(reader, start=2):  # Empezar en 2 porque la fila 1 es el encabezado
            try:
                corredor_codigo = fila['corredor_codigo'].strip()
                instrumento_codigo = fila['instrumento_codigo'].strip()
                anio = int(fila['año'].strip())
                monto = Decimal(fila['monto'].strip().replace(',', '.'))

                # Validar monto
                if monto <= 0:
                    errores.append(f"Fila {fila_num}: El monto debe ser mayor a 0")
                    continue

                # Obtener o crear corredor
                corredor, _ = Corredor.objects.get_or_create(
                    codigo=corredor_codigo,
                    defaults={'nombre': corredor_codigo}
                )

                # Obtener instrumento
                try:
                    instrumento = Instrumento.objects.get(codigo=instrumento_codigo)
                except Instrumento.DoesNotExist:
                    errores.append(f"Fila {fila_num}: Instrumento '{instrumento_codigo}' no existe")
                    continue

                # Crear o actualizar calificación
                calificacion, creado = CalificacionTributaria.objects.update_or_create(
                    corredor=corredor,
                    instrumento=instrumento,
                    anio=anio,
                    tipo='MONTO',
                    defaults={
                        'monto': monto,
                        'creado_por': usuario if usuario.is_authenticated else None,
                    }
                )

                if creado:
                    creados += 1
                else:
                    actualizados += 1
                exitosos += 1

            except (ValueError, InvalidOperation, KeyError) as e:
                errores.append(f"Fila {fila_num}: Error al procesar - {str(e)}")
                continue

        # Registrar en auditoría
        if exitosos > 0:
            Auditoria.objects.create(
                usuario=usuario if usuario.is_authenticated else None,
                accion="CARGA MASIVA MONTOS",
                descripcion=f"Carga masiva completada: {creados} creados, {actualizados} actualizados, {len(errores)} errores"
            )

    except Exception as e:
        errores.append(f"Error al leer el archivo: {str(e)}")

    return errores, exitosos, actualizados, creados


def cargar_factores_desde_csv(archivo, usuario):
    """
    Carga calificaciones por factor desde un archivo CSV.
    Formato esperado: corredor_codigo,instrumento_codigo,año,factor_8,factor_9,...,factor_19
    """
    errores = []
    exitosos = 0
    actualizados = 0
    creados = 0

    try:
        # Leer el archivo CSV
        contenido = archivo.read().decode('utf-8')
        archivo_csv = io.StringIO(contenido)
        reader = csv.DictReader(archivo_csv)

        # Validar columnas requeridas
        columnas_requeridas = ['corredor_codigo', 'instrumento_codigo', 'año']
        factores_requeridos = [f'factor_{i}' for i in range(8, 20)]
        columnas_requeridas.extend(factores_requeridos)

        if not all(col in reader.fieldnames for col in columnas_requeridas):
            errores.append(f"El archivo CSV debe contener las columnas: {', '.join(columnas_requeridas)}")
            return errores, exitosos, actualizados, creados

        for fila_num, fila in enumerate(reader, start=2):
            try:
                corredor_codigo = fila['corredor_codigo'].strip()
                instrumento_codigo = fila['instrumento_codigo'].strip()
                anio = int(fila['año'].strip())

                # Leer factores
                factores = {}
                total = Decimal('0')
                for i in range(8, 20):
                    factor_val = fila.get(f'factor_{i}', '0').strip()
                    try:
                        factor_decimal = Decimal(factor_val.replace(',', '.'))
                        if factor_decimal < 0:
                            errores.append(f"Fila {fila_num}: El factor_{i} no puede ser negativo")
                            raise ValueError(f"Factor {i} negativo")
                        factores[f'factor_{i}'] = factor_decimal
                        total += factor_decimal
                    except (ValueError, InvalidOperation):
                        errores.append(f"Fila {fila_num}: Error al leer factor_{i}")
                        raise

                # Validar suma de factores
                if total > Decimal("1.0"):
                    errores.append(f"Fila {fila_num}: La suma de factores 8-19 ({total}) debe ser ≤ 1")
                    continue

                # Obtener o crear corredor
                corredor, _ = Corredor.objects.get_or_create(
                    codigo=corredor_codigo,
                    defaults={'nombre': corredor_codigo}
                )

                # Obtener instrumento
                try:
                    instrumento = Instrumento.objects.get(codigo=instrumento_codigo)
                except Instrumento.DoesNotExist:
                    errores.append(f"Fila {fila_num}: Instrumento '{instrumento_codigo}' no existe")
                    continue

                # Crear o actualizar calificación
                defaults = {
                    'creado_por': usuario if usuario.is_authenticated else None,
                    'monto': None,
                }
                defaults.update(factores)

                calificacion, creado = CalificacionTributaria.objects.update_or_create(
                    corredor=corredor,
                    instrumento=instrumento,
                    anio=anio,
                    tipo='FACTOR',
                    defaults=defaults
                )

                if creado:
                    creados += 1
                else:
                    actualizados += 1
                exitosos += 1

            except (ValueError, InvalidOperation, KeyError) as e:
                if f"Fila {fila_num}" not in str(errores[-1] if errores else ""):
                    errores.append(f"Fila {fila_num}: Error al procesar - {str(e)}")
                continue

        # Registrar en auditoría
        if exitosos > 0:
            Auditoria.objects.create(
                usuario=usuario if usuario.is_authenticated else None,
                accion="CARGA MASIVA FACTORES",
                descripcion=f"Carga masiva completada: {creados} creados, {actualizados} actualizados, {len(errores)} errores"
            )

    except Exception as e:
        errores.append(f"Error al leer el archivo: {str(e)}")

    return errores, exitosos, actualizados, creados


