from django.db import models
from django.contrib.auth.models import User
from django.core.exceptions import ValidationError
from decimal import Decimal


class Corredor(models.Model):
    nombre = models.CharField(max_length=255)
    codigo = models.CharField(max_length=50, unique=True)

    class Meta:
        verbose_name = "Corredor"
        verbose_name_plural = "Corredores"
        ordering = ['nombre']

    def __str__(self):
        return f"{self.codigo} - {self.nombre}"


class Instrumento(models.Model):
    codigo = models.CharField(max_length=50)
    nombre = models.CharField(max_length=255)
    es_inscrito = models.BooleanField(default=True)
    corredor = models.ForeignKey(
        'Corredor',
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        help_text="Sólo para instrumentos locales/no inscritos"
    )

    class Meta:
        unique_together = ("codigo", "corredor")
        verbose_name = "Instrumento"
        verbose_name_plural = "Instrumentos"
        ordering = ['codigo']

    def __str__(self):
        return f"{self.codigo} - {self.nombre}"


class CalificacionTributaria(models.Model):
    TIPO_CHOICES = (
        ("MONTO", "Por monto"),
        ("FACTOR", "Por factor"),
        ("NO_INSCRITO", "Instrumento no inscrito"),
    )

    corredor = models.ForeignKey('Corredor', on_delete=models.CASCADE)
    instrumento = models.ForeignKey('Instrumento', on_delete=models.CASCADE)
    tipo = models.CharField(max_length=15, choices=TIPO_CHOICES)
    anio = models.PositiveIntegerField()

    monto = models.DecimalField(max_digits=18, decimal_places=2, null=True, blank=True)

    factor_8 = models.DecimalField(max_digits=6, decimal_places=4, default=0)
    factor_9 = models.DecimalField(max_digits=6, decimal_places=4, default=0)
    factor_10 = models.DecimalField(max_digits=6, decimal_places=4, default=0)
    factor_11 = models.DecimalField(max_digits=6, decimal_places=4, default=0)
    factor_12 = models.DecimalField(max_digits=6, decimal_places=4, default=0)
    factor_13 = models.DecimalField(max_digits=6, decimal_places=4, default=0)
    factor_14 = models.DecimalField(max_digits=6, decimal_places=4, default=0)
    factor_15 = models.DecimalField(max_digits=6, decimal_places=4, default=0)
    factor_16 = models.DecimalField(max_digits=6, decimal_places=4, default=0)
    factor_17 = models.DecimalField(max_digits=6, decimal_places=4, default=0)
    factor_18 = models.DecimalField(max_digits=6, decimal_places=4, default=0)
    factor_19 = models.DecimalField(max_digits=6, decimal_places=4, default=0)

    creado_por = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, related_name='calificaciones_creadas')
    creado_en = models.DateTimeField(auto_now_add=True)
    actualizado_en = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ("corredor", "instrumento", "anio", "tipo")
        verbose_name = "Calificación Tributaria"
        verbose_name_plural = "Calificaciones Tributarias"
        ordering = ['-anio', 'corredor', 'instrumento']

    def clean(self):
        if self.tipo == "MONTO":
            if self.monto is None:
                raise ValidationError("Debe ingresar monto para calificación por monto.")

        if self.tipo == "FACTOR":
            total = (
                self.factor_8 + self.factor_9 + self.factor_10 + self.factor_11 +
                self.factor_12 + self.factor_13 + self.factor_14 + self.factor_15 +
                self.factor_16 + self.factor_17 + self.factor_18 + self.factor_19
            )
            if total > Decimal("1.0"):
                raise ValidationError("La suma de factores 8–19 debe ser ≤ 1.")

    def save(self, *args, **kwargs):
        self.full_clean()
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.corredor.codigo} - {self.instrumento.codigo} - {self.anio} - {self.get_tipo_display()}"


class Auditoria(models.Model):
    usuario = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, related_name='acciones_auditoria')
    accion = models.CharField(max_length=255)
    descripcion = models.TextField()
    fecha = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "Auditoría"
        verbose_name_plural = "Auditorías"
        ordering = ['-fecha']

    def __str__(self):
        return f"{self.accion} - {self.fecha.strftime('%Y-%m-%d %H:%M')}"

