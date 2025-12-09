from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db.models import Q, Count
from django.core.paginator import Paginator
from .models import Corredor, Instrumento, CalificacionTributaria, Auditoria
from .forms import (
    CalificacionMontoForm, CalificacionFactorForm, InstrumentoForm,
    CargaMasivaMontosForm, CargaMasivaFactoresForm
)
from .services.carga_masiva import cargar_montos_desde_csv, cargar_factores_desde_csv


def listar_calificaciones(request):
    """Lista todas las calificaciones con filtros y búsqueda."""
    calificaciones = CalificacionTributaria.objects.select_related('corredor', 'instrumento', 'creado_por').all()

    # Filtros
    tipo_filtro = request.GET.get('tipo', '')
    anio_filtro = request.GET.get('anio', '')
    corredor_filtro = request.GET.get('corredor', '')
    busqueda = request.GET.get('busqueda', '')

    if tipo_filtro:
        calificaciones = calificaciones.filter(tipo=tipo_filtro)
    if anio_filtro:
        calificaciones = calificaciones.filter(anio=anio_filtro)
    if corredor_filtro:
        calificaciones = calificaciones.filter(corredor_id=corredor_filtro)
    if busqueda:
        calificaciones = calificaciones.filter(
            Q(instrumento__codigo__icontains=busqueda) |
            Q(instrumento__nombre__icontains=busqueda) |
            Q(corredor__codigo__icontains=busqueda) |
            Q(corredor__nombre__icontains=busqueda)
        )

    # Paginación
    paginator = Paginator(calificaciones, 20)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    corredores = Corredor.objects.all().order_by('nombre')
    anios = CalificacionTributaria.objects.values_list('anio', flat=True).distinct().order_by('-anio')

    context = {
        'page_obj': page_obj,
        'corredores': corredores,
        'anios': anios,
        'tipo_filtro': tipo_filtro,
        'anio_filtro': anio_filtro,
        'corredor_filtro': corredor_filtro,
        'busqueda': busqueda,
    }
    return render(request, 'ratings/listar_calificaciones.html', context)


@login_required
def crear_calificacion_monto(request):
    """Crea una nueva calificación por monto."""
    if request.method == 'POST':
        form = CalificacionMontoForm(request.POST)
        if form.is_valid():
            calificacion = form.save(commit=False)
            calificacion.tipo = 'MONTO'
            calificacion.creado_por = request.user
            calificacion.save()

            # Registrar en auditoría
            Auditoria.objects.create(
                usuario=request.user,
                accion="CREAR CALIFICACIÓN MONTO",
                descripcion=f"Calificación {calificacion.id} creada para instrumento {calificacion.instrumento.codigo}, corredor {calificacion.corredor.codigo}, año {calificacion.anio}"
            )

            messages.success(request, 'Calificación por monto creada exitosamente.')
            return redirect('listar')
    else:
        form = CalificacionMontoForm()

    return render(request, 'ratings/crear_calificacion.html', {
        'form': form,
        'tipo': 'MONTO',
        'titulo': 'Crear Calificación por Monto'
    })


@login_required
def crear_calificacion_factor(request):
    """Crea una nueva calificación por factor."""
    if request.method == 'POST':
        form = CalificacionFactorForm(request.POST)
        if form.is_valid():
            calificacion = form.save(commit=False)
            calificacion.tipo = 'FACTOR'
            calificacion.creado_por = request.user
            calificacion.save()

            # Registrar en auditoría
            Auditoria.objects.create(
                usuario=request.user,
                accion="CREAR CALIFICACIÓN FACTOR",
                descripcion=f"Calificación {calificacion.id} creada para instrumento {calificacion.instrumento.codigo}, corredor {calificacion.corredor.codigo}, año {calificacion.anio}"
            )

            messages.success(request, 'Calificación por factor creada exitosamente.')
            return redirect('listar')
    else:
        form = CalificacionFactorForm()

    return render(request, 'ratings/crear_calificacion.html', {
        'form': form,
        'tipo': 'FACTOR',
        'titulo': 'Crear Calificación por Factor'
    })


@login_required
def editar_calificacion(request, id):
    """Edita una calificación existente."""
    calificacion = get_object_or_404(CalificacionTributaria, id=id)

    if request.method == 'POST':
        if calificacion.tipo == 'MONTO':
            form = CalificacionMontoForm(request.POST, instance=calificacion)
        else:
            form = CalificacionFactorForm(request.POST, instance=calificacion)

        if form.is_valid():
            form.save()

            # Registrar en auditoría
            Auditoria.objects.create(
                usuario=request.user,
                accion="EDITAR CALIFICACIÓN",
                descripcion=f"Calificación {calificacion.id} editada (instrumento {calificacion.instrumento.codigo}, corredor {calificacion.corredor.codigo}, año {calificacion.anio})"
            )

            messages.success(request, 'Calificación actualizada exitosamente.')
            return redirect('listar')
    else:
        if calificacion.tipo == 'MONTO':
            form = CalificacionMontoForm(instance=calificacion)
            tipo = 'MONTO'
            titulo = 'Editar Calificación por Monto'
        else:
            form = CalificacionFactorForm(instance=calificacion)
            tipo = 'FACTOR'
            titulo = 'Editar Calificación por Factor'

    return render(request, 'ratings/crear_calificacion.html', {
        'form': form,
        'tipo': tipo,
        'titulo': titulo,
        'editar': True
    })


@login_required
def eliminar_calificacion(request, id):
    """Elimina una calificación."""
    calificacion = get_object_or_404(CalificacionTributaria, id=id)

    if request.method == 'POST':
        descripcion = f"Calificación {calificacion.id} eliminada (instrumento {calificacion.instrumento.codigo}, corredor {calificacion.corredor.codigo}, año {calificacion.anio})"
        calificacion.delete()

        # Registrar en auditoría
        Auditoria.objects.create(
            usuario=request.user,
            accion="ELIMINAR CALIFICACIÓN",
            descripcion=descripcion
        )

        messages.success(request, 'Calificación eliminada exitosamente.')
        return redirect('listar')

    return render(request, 'ratings/eliminar_calificacion.html', {
        'calificacion': calificacion
    })


def listar_instrumentos(request):
    """Lista todos los instrumentos con filtros y búsqueda."""
    instrumentos = Instrumento.objects.select_related('corredor').all()

    # Filtros
    es_inscrito_filtro = request.GET.get('es_inscrito', '')
    busqueda = request.GET.get('busqueda', '')

    if es_inscrito_filtro != '':
        if es_inscrito_filtro == 'True':
            instrumentos = instrumentos.filter(es_inscrito=True)
        else:
            instrumentos = instrumentos.filter(es_inscrito=False)

    if busqueda:
        instrumentos = instrumentos.filter(
            Q(codigo__icontains=busqueda) |
            Q(nombre__icontains=busqueda)
        )

    # Paginación
    paginator = Paginator(instrumentos, 20)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    context = {
        'page_obj': page_obj,
        'es_inscrito_filtro': es_inscrito_filtro,
        'busqueda': busqueda,
    }
    return render(request, 'ratings/listar_instrumentos.html', context)


@login_required
def crear_instrumento(request):
    """Crea un nuevo instrumento."""
    if request.method == 'POST':
        form = InstrumentoForm(request.POST)
        if form.is_valid():
            instrumento = form.save()

            # Registrar en auditoría
            Auditoria.objects.create(
                usuario=request.user,
                accion="CREAR INSTRUMENTO",
                descripcion=f"Instrumento {instrumento.id} creado: {instrumento.codigo} - {instrumento.nombre}"
            )

            messages.success(request, 'Instrumento creado exitosamente.')
            return redirect('listar_instrumentos')
    else:
        form = InstrumentoForm()

    return render(request, 'ratings/crear_instrumento.html', {
        'form': form,
        'titulo': 'Crear Instrumento'
    })


@login_required
def editar_instrumento(request, id):
    """Edita un instrumento existente."""
    instrumento = get_object_or_404(Instrumento, id=id)

    if request.method == 'POST':
        form = InstrumentoForm(request.POST, instance=instrumento)
        if form.is_valid():
            form.save()

            # Registrar en auditoría
            Auditoria.objects.create(
                usuario=request.user,
                accion="EDITAR INSTRUMENTO",
                descripcion=f"Instrumento {instrumento.id} editado: {instrumento.codigo} - {instrumento.nombre}"
            )

            messages.success(request, 'Instrumento actualizado exitosamente.')
            return redirect('listar_instrumentos')
    else:
        form = InstrumentoForm(instance=instrumento)

    return render(request, 'ratings/crear_instrumento.html', {
        'form': form,
        'titulo': 'Editar Instrumento',
        'editar': True
    })


@login_required
def eliminar_instrumento(request, id):
    """Elimina un instrumento."""
    instrumento = get_object_or_404(Instrumento, id=id)

    if request.method == 'POST':
        descripcion = f"Instrumento {instrumento.id} eliminado: {instrumento.codigo} - {instrumento.nombre}"
        instrumento.delete()

        # Registrar en auditoría
        Auditoria.objects.create(
            usuario=request.user,
            accion="ELIMINAR INSTRUMENTO",
            descripcion=descripcion
        )

        messages.success(request, 'Instrumento eliminado exitosamente.')
        return redirect('listar_instrumentos')

    return render(request, 'ratings/eliminar_instrumento.html', {
        'instrumento': instrumento
    })


@login_required
def cargar_montos(request):
    """Vista para carga masiva de montos desde CSV."""
    if request.method == 'POST':
        form = CargaMasivaMontosForm(request.POST, request.FILES)
        if form.is_valid():
            archivo = request.FILES['archivo']
            errores, exitosos, actualizados, creados = cargar_montos_desde_csv(archivo, request.user)

            if errores:
                for error in errores:
                    messages.error(request, error)
            else:
                messages.success(
                    request,
                    f'Carga masiva completada: {creados} creados, {actualizados} actualizados.'
                )
                return redirect('listar')
    else:
        form = CargaMasivaMontosForm()

    return render(request, 'ratings/carga_masiva.html', {
        'form': form,
        'tipo': 'montos',
        'titulo': 'Carga Masiva de Montos'
    })


@login_required
def cargar_factores(request):
    """Vista para carga masiva de factores desde CSV."""
    if request.method == 'POST':
        form = CargaMasivaFactoresForm(request.POST, request.FILES)
        if form.is_valid():
            archivo = request.FILES['archivo']
            errores, exitosos, actualizados, creados = cargar_factores_desde_csv(archivo, request.user)

            if errores:
                for error in errores:
                    messages.error(request, error)
            else:
                messages.success(
                    request,
                    f'Carga masiva completada: {creados} creados, {actualizados} actualizados.'
                )
                return redirect('listar')
    else:
        form = CargaMasivaFactoresForm()

    return render(request, 'ratings/carga_masiva.html', {
        'form': form,
        'tipo': 'factores',
        'titulo': 'Carga Masiva de Factores'
    })


def dashboard(request):
    """Dashboard principal con estadísticas."""
    total_calificaciones = CalificacionTributaria.objects.count()
    instrumentos_inscritos = Instrumento.objects.filter(es_inscrito=True).count()
    instrumentos_no_inscritos = Instrumento.objects.filter(es_inscrito=False).count()
    ultimas_auditorias = Auditoria.objects.select_related('usuario').all()[:10]

    context = {
        'total_calificaciones': total_calificaciones,
        'instrumentos_inscritos': instrumentos_inscritos,
        'instrumentos_no_inscritos': instrumentos_no_inscritos,
        'ultimas_auditorias': ultimas_auditorias,
    }
    return render(request, 'ratings/dashboard.html', context)


