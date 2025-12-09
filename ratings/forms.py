from django import forms
from django.core.exceptions import ValidationError
from decimal import Decimal
from .models import Corredor, Instrumento, CalificacionTributaria


class CalificacionMontoForm(forms.ModelForm):
    class Meta:
        model = CalificacionTributaria
        fields = ['corredor', 'instrumento', 'anio', 'monto', 'tipo']
        widgets = {
            'corredor': forms.Select(attrs={'class': 'form-select'}),
            'instrumento': forms.Select(attrs={'class': 'form-select'}),
            'anio': forms.NumberInput(attrs={'class': 'form-control', 'min': '2000', 'max': '2100'}),
            'monto': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01', 'min': '0'}),
            'tipo': forms.HiddenInput(),
        }
        labels = {
            'corredor': 'Corredor',
            'instrumento': 'Instrumento',
            'anio': 'Año',
            'monto': 'Monto',
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['tipo'].initial = 'MONTO'

    def clean(self):
        cleaned_data = super().clean()
        monto = cleaned_data.get('monto')
        corredor = cleaned_data.get('corredor')
        instrumento = cleaned_data.get('instrumento')
        anio = cleaned_data.get('anio')

        if monto is None or monto <= 0:
            raise ValidationError("El monto debe ser mayor a 0.")

        # Validar unicidad
        if corredor and instrumento and anio:
            existing = CalificacionTributaria.objects.filter(
                corredor=corredor,
                instrumento=instrumento,
                anio=anio,
                tipo='MONTO'
            )
            if self.instance.pk:
                existing = existing.exclude(pk=self.instance.pk)
            if existing.exists():
                raise ValidationError(
                    "Ya existe una calificación por monto para este corredor, instrumento y año."
                )

        return cleaned_data


class CalificacionFactorForm(forms.ModelForm):
    class Meta:
        model = CalificacionTributaria
        fields = [
            'corredor', 'instrumento', 'anio', 'tipo',
            'factor_8', 'factor_9', 'factor_10', 'factor_11',
            'factor_12', 'factor_13', 'factor_14', 'factor_15',
            'factor_16', 'factor_17', 'factor_18', 'factor_19'
        ]
        widgets = {
            'corredor': forms.Select(attrs={'class': 'form-select'}),
            'instrumento': forms.Select(attrs={'class': 'form-select'}),
            'anio': forms.NumberInput(attrs={'class': 'form-control', 'min': '2000', 'max': '2100'}),
            'tipo': forms.HiddenInput(),
            'factor_8': forms.NumberInput(attrs={'class': 'form-control factor-input', 'step': '0.0001', 'min': '0', 'max': '1'}),
            'factor_9': forms.NumberInput(attrs={'class': 'form-control factor-input', 'step': '0.0001', 'min': '0', 'max': '1'}),
            'factor_10': forms.NumberInput(attrs={'class': 'form-control factor-input', 'step': '0.0001', 'min': '0', 'max': '1'}),
            'factor_11': forms.NumberInput(attrs={'class': 'form-control factor-input', 'step': '0.0001', 'min': '0', 'max': '1'}),
            'factor_12': forms.NumberInput(attrs={'class': 'form-control factor-input', 'step': '0.0001', 'min': '0', 'max': '1'}),
            'factor_13': forms.NumberInput(attrs={'class': 'form-control factor-input', 'step': '0.0001', 'min': '0', 'max': '1'}),
            'factor_14': forms.NumberInput(attrs={'class': 'form-control factor-input', 'step': '0.0001', 'min': '0', 'max': '1'}),
            'factor_15': forms.NumberInput(attrs={'class': 'form-control factor-input', 'step': '0.0001', 'min': '0', 'max': '1'}),
            'factor_16': forms.NumberInput(attrs={'class': 'form-control factor-input', 'step': '0.0001', 'min': '0', 'max': '1'}),
            'factor_17': forms.NumberInput(attrs={'class': 'form-control factor-input', 'step': '0.0001', 'min': '0', 'max': '1'}),
            'factor_18': forms.NumberInput(attrs={'class': 'form-control factor-input', 'step': '0.0001', 'min': '0', 'max': '1'}),
            'factor_19': forms.NumberInput(attrs={'class': 'form-control factor-input', 'step': '0.0001', 'min': '0', 'max': '1'}),
        }
        labels = {
            'corredor': 'Corredor',
            'instrumento': 'Instrumento',
            'anio': 'Año',
            'factor_8': 'Factor 8',
            'factor_9': 'Factor 9',
            'factor_10': 'Factor 10',
            'factor_11': 'Factor 11',
            'factor_12': 'Factor 12',
            'factor_13': 'Factor 13',
            'factor_14': 'Factor 14',
            'factor_15': 'Factor 15',
            'factor_16': 'Factor 16',
            'factor_17': 'Factor 17',
            'factor_18': 'Factor 18',
            'factor_19': 'Factor 19',
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['tipo'].initial = 'FACTOR'

    def clean(self):
        cleaned_data = super().clean()
        corredor = cleaned_data.get('corredor')
        instrumento = cleaned_data.get('instrumento')
        anio = cleaned_data.get('anio')

        # Validar suma de factores
        total = sum([
            cleaned_data.get('factor_8', 0) or 0,
            cleaned_data.get('factor_9', 0) or 0,
            cleaned_data.get('factor_10', 0) or 0,
            cleaned_data.get('factor_11', 0) or 0,
            cleaned_data.get('factor_12', 0) or 0,
            cleaned_data.get('factor_13', 0) or 0,
            cleaned_data.get('factor_14', 0) or 0,
            cleaned_data.get('factor_15', 0) or 0,
            cleaned_data.get('factor_16', 0) or 0,
            cleaned_data.get('factor_17', 0) or 0,
            cleaned_data.get('factor_18', 0) or 0,
            cleaned_data.get('factor_19', 0) or 0,
        ])

        if total > Decimal("1.0"):
            raise ValidationError("La suma de los factores 8 a 19 debe ser ≤ 1.")

        # Validar unicidad
        if corredor and instrumento and anio:
            existing = CalificacionTributaria.objects.filter(
                corredor=corredor,
                instrumento=instrumento,
                anio=anio,
                tipo='FACTOR'
            )
            if self.instance.pk:
                existing = existing.exclude(pk=self.instance.pk)
            if existing.exists():
                raise ValidationError(
                    "Ya existe una calificación por factor para este corredor, instrumento y año."
                )

        return cleaned_data


class InstrumentoForm(forms.ModelForm):
    class Meta:
        model = Instrumento
        fields = ['codigo', 'nombre', 'es_inscrito', 'corredor']
        widgets = {
            'codigo': forms.TextInput(attrs={'class': 'form-control'}),
            'nombre': forms.TextInput(attrs={'class': 'form-control'}),
            'es_inscrito': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'corredor': forms.Select(attrs={'class': 'form-select'}),
        }
        labels = {
            'codigo': 'Código',
            'nombre': 'Nombre',
            'es_inscrito': 'Es Inscrito',
            'corredor': 'Corredor (solo para no inscritos)',
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if self.instance and self.instance.es_inscrito:
            self.fields['corredor'].required = False
        else:
            self.fields['corredor'].required = True

    def clean(self):
        cleaned_data = super().clean()
        es_inscrito = cleaned_data.get('es_inscrito')
        corredor = cleaned_data.get('corredor')

        if not es_inscrito and not corredor:
            raise ValidationError("Los instrumentos no inscritos deben tener un corredor asignado.")

        if es_inscrito and corredor:
            raise ValidationError("Los instrumentos inscritos no deben tener corredor asignado.")

        return cleaned_data


class CargaMasivaMontosForm(forms.Form):
    archivo = forms.FileField(
        label='Archivo CSV',
        widget=forms.FileInput(attrs={'class': 'form-control', 'accept': '.csv'}),
        help_text='Archivo CSV con columnas: corredor_codigo,instrumento_codigo,año,monto'
    )


class CargaMasivaFactoresForm(forms.Form):
    archivo = forms.FileField(
        label='Archivo CSV',
        widget=forms.FileInput(attrs={'class': 'form-control', 'accept': '.csv'}),
        help_text='Archivo CSV con columnas: corredor_codigo,instrumento_codigo,año,factor_8,factor_9,...,factor_19'
    )

