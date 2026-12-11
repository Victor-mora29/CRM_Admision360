"""
Enrutamiento de la aplicación Admisión
"""
from django.urls import path
from . import views

app_name = 'admision'

urlpatterns = [
    # Dashboard y Perfil
    path('', views.DashboardView.as_view(), name='dashboard'),
    path('perfil/', views.PerfilView.as_view(), name='perfil'),
    path('perfil/editar/', views.PerfilUpdateView.as_view(), name='perfil_update'),
    path('cambiar-password/', views.CambiarPasswordView.as_view(), name='cambiar_password'),

    # Gestión de Usuarios
    path('usuarios/', views.UsuarioListView.as_view(), name='usuario_list'),
    path('usuarios/nuevo/', views.UsuarioCreateView.as_view(), name='usuario_create'),
    path('usuarios/<int:pk>/editar/', views.UsuarioUpdateView.as_view(), name='usuario_update'),
    path('usuarios/<int:pk>/eliminar/', views.UsuarioDeleteView.as_view(), name='usuario_delete'),
    path('usuarios/<int:pk>/toggle/', views.UsuarioToggleActivoView.as_view(), name='usuario_toggle'),

    # Programas y Convocatorias
    path('programas/', views.ProgramaListView.as_view(), name='programa_list'),
    path('programas/<int:pk>/', views.ProgramaDetailView.as_view(), name='programa_detail'),
    path('programas/nuevo/', views.ProgramaCreateView.as_view(), name='programa_create'),
    path('programas/<int:pk>/editar/', views.ProgramaUpdateView.as_view(), name='programa_update'),
    path('programas/<int:pk>/eliminar/', views.ProgramaDeleteView.as_view(), name='programa_delete'),


    path('convocatorias/', views.ConvocatoriaListView.as_view(), name='convocatoria_list'),
    path('convocatorias/<int:pk>/', views.ConvocatoriaDetailView.as_view(), name='convocatoria_detail'),
    path('convocatorias/nueva/', views.ConvocatoriaCreateView.as_view(), name='convocatoria_create'),
    path('convocatorias/<int:pk>/editar/', views.ConvocatoriaUpdateView.as_view(), name='convocatoria_update'),
    path('convocatorias/<int:pk>/eliminar/', views.ConvocatoriaDeleteView.as_view(), name='convocatoria_delete'),


    # Personas (Interesados/Postulantes)
    path('personas/', views.PersonaListView.as_view(), name='persona_list'),
    path('personas/<int:pk>/', views.PersonaDetailView.as_view(), name='persona_detail'),
    path('personas/nueva/', views.PersonaCreateView.as_view(), name='persona_create'),
    path('personas/<int:pk>/editar/', views.PersonaUpdateView.as_view(), name='persona_update'),
    path('personas/<int:pk>/asignar/', views.PersonaAsignarResponsableView.as_view(), name='persona_asignar'),
    path('personas/<int:pk>/eliminar/', views.PersonaDeleteView.as_view(), name='persona_delete'),

    # Postulaciones
    path('postulaciones/', views.PostulacionListView.as_view(), name='postulacion_list'),
    path('postulaciones/<int:pk>/', views.PostulacionDetailView.as_view(), name='postulacion_detail'),
    path('postulaciones/nueva/', views.PostulacionCreateView.as_view(), name='postulacion_create'),
    path('postulaciones/<int:pk>/editar/', views.PostulacionUpdateView.as_view(), name='postulacion_update'),
    path('postulaciones/<int:pk>/cambiar-estado/', views.PostulacionCambiarEstadoView.as_view(), name='postulacion_cambiar_estado'),
    path('postulaciones/<int:pk>/eliminar/', views.PostulacionDeleteView.as_view(), name='postulacion_delete'),

    # Documentos
    path('documentos/', views.DocumentoListView.as_view(), name='documento_list'),
    path('documentos/nuevo/', views.DocumentoCreateView.as_view(), name='documento_create'),
    path('documentos/<int:pk>/revision/', views.DocumentoRevisionView.as_view(), name='documento_revision'),
    path('documentos/<int:pk>/eliminar/', views.DocumentoDeleteView.as_view(), name='documento_delete'),

    # Evaluaciones y Resultados
    path('evaluaciones/', views.EvaluacionListView.as_view(), name='evaluacion_list'),
    path('evaluaciones/nueva/', views.EvaluacionCreateView.as_view(), name='evaluacion_create'),
    path('evaluaciones/<int:pk>/editar/', views.EvaluacionUpdateView.as_view(), name='evaluacion_update'),
    path('evaluaciones/<int:pk>/eliminar/', views.EvaluacionDeleteView.as_view(), name='evaluacion_delete'),
    
    path('resultados/', views.ResultadoListView.as_view(), name='resultado_list'),
    path('resultados/nuevo/', views.ResultadoCreateView.as_view(), name='resultado_create'),

    # Comunicaciones y Actividades
    path('comunicaciones/', views.ComunicacionListView.as_view(), name='comunicacion_list'),
    path('comunicaciones/nueva/', views.ComunicacionCreateView.as_view(), name='comunicacion_create'),
    path('comunicaciones/<int:pk>/eliminar/', views.ComunicacionDeleteView.as_view(), name='comunicacion_delete'),
    
    path('actividades/', views.ActividadListView.as_view(), name='actividad_list'),
    path('actividades/nueva/', views.ActividadCreateView.as_view(), name='actividad_create'),
    path('actividades/<int:pk>/completar/', views.ActividadCompletarView.as_view(), name='actividad_completar'),
    path('actividades/<int:pk>/eliminar/', views.ActividadDeleteView.as_view(), name='actividad_delete'),


    # Kanban
    path('kanban/', views.KanbanView.as_view(), name='kanban'),
    path('kanban/mover/<int:pk>/', views.KanbanMoveView.as_view(), name='kanban_move'),

    
    # Campañas
    path('campanas/', views.CampanaListView.as_view(), name='campana_list'),
    path('campanas/nueva/', views.CampanaCreateView.as_view(), name='campana_create'),
    path('campanas/<int:pk>/editar/', views.CampanaUpdateView.as_view(), name='campana_update'), 
    path('campanas/<int:pk>/eliminar/', views.CampanaDeleteView.as_view(), name='campana_delete'),


    # Notificaciones
    path('notificaciones/', views.NotificacionListView.as_view(), name='notificacion_list'),
    path('notificaciones/<int:pk>/leida/', views.NotificacionMarcarLeidaView.as_view(), name='notificacion_leida'),
    path('notificaciones/leer-todas/', views.NotificacionMarcarTodasLeidasView.as_view(), name='notificacion_leer_todas'),

    # Auditoría
    path('auditoria/', views.AuditoriaListView.as_view(), name='auditoria_list'),

    # Reportes
    path('reportes/', views.ReporteDashboardView.as_view(), name='reporte_dashboard'),
    path('reportes/exportar-personas/', views.ExportarPersonasExcelView.as_view(), name='exportar_personas_excel'),
    path('reportes/exportar-postulaciones/', views.ExportarPostulacionesExcelView.as_view(), name='exportar_postulaciones_excel'),
    path('reportes/pdf/<str:tipo_reporte>/', views.GenerarReportePDFView.as_view(), name='generar_reporte_pdf'),

    # APIs (JSON para gráficos)
    path('api/postulaciones/estado/', views.APIPostulacionesPorEstadoView.as_view(), name='api_postulaciones_estado'),
    path('api/interesados/canal/', views.APIInteresadosPorCanalView.as_view(), name='api_interesados_canal'),
    path('api/postulaciones/mes/', views.APIPostulacionesPorMesView.as_view(), name='api_postulaciones_mes'),
]