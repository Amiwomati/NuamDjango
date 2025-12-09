from django.urls import path
from . import views

urlpatterns = [
    path("", views.dashboard, name="dashboard"),
    path("calificaciones/", views.listar_calificaciones, name="listar"),
    path("nuevo/monto/", views.crear_calificacion_monto, name="crear_monto"),
    path("nuevo/factor/", views.crear_calificacion_factor, name="crear_factor"),
    path("editar/<int:id>/", views.editar_calificacion, name="editar"),
    path("eliminar/<int:id>/", views.eliminar_calificacion, name="eliminar"),

    path("instrumentos/", views.listar_instrumentos, name="listar_instrumentos"),
    path("instrumentos/nuevo/", views.crear_instrumento, name="crear_instrumento"),
    path("instrumentos/editar/<int:id>/", views.editar_instrumento, name="editar_instrumento"),
    path("instrumentos/eliminar/<int:id>/", views.eliminar_instrumento, name="eliminar_instrumento"),

    path("carga/montos/", views.cargar_montos, name="cargar_montos"),
    path("carga/factores/", views.cargar_factores, name="cargar_factores"),
]


