from django.contrib import admin
from .models import Corredor, Instrumento, CalificacionTributaria, Auditoria


@admin.register(Corredor)
class CorredorAdmin(admin.ModelAdmin):
    list_display = ('codigo', 'nombre')
    search_fields = ('codigo', 'nombre')


@admin.register(Instrumento)
class InstrumentoAdmin(admin.ModelAdmin):
    list_display = ('codigo', 'nombre', 'es_inscrito', 'corredor')
    list_filter = ('es_inscrito', 'corredor')
    search_fields = ('codigo', 'nombre')


@admin.register(CalificacionTributaria)
class CalificacionTributariaAdmin(admin.ModelAdmin):
    list_display = ('corredor', 'instrumento', 'anio', 'tipo', 'monto', 'creado_por', 'creado_en')
    list_filter = ('tipo', 'anio', 'corredor')
    search_fields = ('corredor__codigo', 'instrumento__codigo', 'instrumento__nombre')
    readonly_fields = ('creado_por', 'creado_en', 'actualizado_en')
    
    fieldsets = (
        ('Información Principal', {
            'fields': ('corredor', 'instrumento', 'tipo', 'anio')
        }),
        ('Valores', {
            'fields': ('monto', 'factor_8', 'factor_9', 'factor_10', 'factor_11', 
                      'factor_12', 'factor_13', 'factor_14', 'factor_15', 
                      'factor_16', 'factor_17', 'factor_18', 'factor_19')
        }),
        ('Auditoría', {
            'fields': ('creado_por', 'creado_en', 'actualizado_en'),
            'classes': ('collapse',)
        }),
    )
    
    def get_form(self, request, obj=None, **kwargs):
        form = super().get_form(request, obj, **kwargs)
        # Hacer que creado_por no sea requerido en el formulario
        if 'creado_por' in form.base_fields:
            form.base_fields['creado_por'].required = False
        return form
    
    def save_model(self, request, obj, form, change):
        if not change:  # Si es un nuevo objeto
            obj.creado_por = request.user
        super().save_model(request, obj, form, change)


@admin.register(Auditoria)
class AuditoriaAdmin(admin.ModelAdmin):
    list_display = ('usuario', 'accion', 'fecha')
    list_filter = ('accion', 'fecha')
    search_fields = ('accion', 'descripcion', 'usuario__username')
    readonly_fields = ('usuario', 'accion', 'descripcion', 'fecha')

