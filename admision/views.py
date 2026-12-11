"""
Vistas del CRM Admisión 360
Class-Based Views con control de acceso y lógica de negocio
Cumple con todos los RF-G y RF-AD
"""
from django.shortcuts import render, get_object_or_404, redirect
from django.views.generic import (
    ListView, DetailView, CreateView, UpdateView, DeleteView,
    TemplateView, View
)
from django.views.generic.edit import FormView
from django.contrib.auth.mixins import LoginRequiredMixin, PermissionRequiredMixin
from django.contrib.auth.views import LoginView, LogoutView
from django.contrib.auth.models import User
from django.contrib import messages
from django.urls import reverse_lazy, reverse
from django.http import JsonResponse, HttpResponse
from django.db.models import Count, Sum, Avg, Q, F, DecimalField
from django.db.models.functions import TruncMonth, TruncYear
from django.utils import timezone
from django.core.paginator import Paginator
from django.core.exceptions import PermissionDenied
from datetime import date, timedelta
from datetime import datetime as dt
import json

from .models import (
    Persona, Postulacion, ProgramaEstudio, Convocatoria, Vacante,
    DocumentoPostulante, Evaluacion, Comunicacion, Actividad,
    Perfil, Rol, ModalidadAdmision, TipoExoneracion,
    TipoDocumento, ResultadoAdmisionModel, Notificacion, Auditoria,
    Campana, EstadoPersona, EstadoPostulacion, EstadoConvocatoria,
    TipoEvaluacion, ResultadoAdmision
)
from .forms import (
    PersonaForm, PostulacionForm, DocumentoPostulanteForm,
    RevisionDocumentoForm, EvaluacionForm, ComunicacionForm,
    ActividadForm, ProgramaEstudioForm, ConvocatoriaForm,
    VacanteForm, PerfilForm, UsuarioRegistroForm,
    PersonaFilterForm, PostulacionFilterForm,
    ResultadoForm, CampanaForm , UsuarioForm
)
from .permissions import RoleRequiredMixin


# ============================================================
# DASHBOARD - RF-G07
# ============================================================

class DashboardView(LoginRequiredMixin, TemplateView):
    """Vista principal del Dashboard"""
    template_name = 'admision/dashboard.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        
        # Indicadores principales
        context['total_interesados'] = Persona.objects.count()
        context['total_postulantes'] = Persona.objects.filter(estado=EstadoPersona.POSTULANTE).count()
        context['total_ingresantes'] = Persona.objects.filter(estado=EstadoPersona.INGRESANTE).count()
        context['total_matriculados'] = Persona.objects.filter(estado=EstadoPersona.MATRICULADO).count()
        
        # Convocatoria activa
        context['convocatoria_activa'] = Convocatoria.objects.filter(
            estado=EstadoConvocatoria.EN_PROCESO
        ).first()
        
        # Postulaciones por estado
        context['postulaciones_por_estado'] = Postulacion.objects.values('estado').annotate(
            total=Count('id')
        ).order_by('-total')
        
        # Vacantes disponibles
        context['vacantes_disponibles'] = Vacante.objects.aggregate(
            total=Sum('cantidad_vacantes'),
            ocupadas=Sum('vacantes_ocupadas')
        )
        
        # Últimas postulaciones
        context['ultimas_postulaciones'] = Postulacion.objects.select_related(
            'persona', 'vacante__programa'
        )[:10]
        
        # Actividades pendientes
        context['actividades_pendientes'] = Actividad.objects.filter(
            completada=False,
            fecha_programada__gte=timezone.now()
        ).order_by('fecha_programada')[:5]
        
        # Comunicaciones pendientes de seguimiento
        context['comunicaciones_pendientes'] = Comunicacion.objects.filter(
            seguimiento_requerido=True,
            fecha_seguimiento__lte=timezone.now()
        ).count()
        
        # Gráfico: Postulaciones por mes (últimos 12 meses)
        doce_meses_atras = timezone.now() - timedelta(days=365)
        context['postulaciones_por_mes'] = Postulacion.objects.filter(
            fecha_postulacion__gte=doce_meses_atras
        ).annotate(
            mes=TruncMonth('fecha_postulacion')
        ).values('mes').annotate(
            total=Count('id')
        ).order_by('mes')
        
        # Gráfico: Interesados por canal
        context['interesados_por_canal'] = Persona.objects.values('canal').annotate(
            total=Count('id')
        ).order_by('-total')
        
        # Tasa de conversión
        total_interesados = Persona.objects.count()
        if total_interesados > 0:
            context['tasa_conversion'] = (context['total_matriculados'] / total_interesados) * 100
        else:
            context['tasa_conversion'] = 0
        
        # Notificaciones no leídas
        context['notificaciones_no_leidas'] = Notificacion.objects.filter(
            usuario=self.request.user,
            leida=False
        ).count()
        
        return context


# ============================================================
# AUTENTICACIÓN - RF-G01, RF-G06
# ============================================================

class CustomLoginView(LoginView):
    """Vista de login personalizada"""
    template_name = 'admision/login.html'
    redirect_authenticated_user = True

    def form_valid(self, form):
        response = super().form_valid(form)
        # Registrar auditoría de login
        Auditoria.objects.create(
            usuario=self.request.user,
            tipo='LOGIN',
            modelo='User',
            objeto_id=self.request.user.pk,
            descripcion=f"Usuario {self.request.user.username} inició sesión",
            ip_address=self.request.META.get('REMOTE_ADDR'),
            user_agent=self.request.META.get('HTTP_USER_AGENT')
        )
        messages.success(self.request, f"Bienvenido, {self.request.user.username}!")
        return response


class CustomLogoutView(LogoutView):
    """Vista de logout con auditoría"""
    def dispatch(self, request, *args, **kwargs):
        if request.user.is_authenticated:
            Auditoria.objects.create(
                usuario=request.user,
                tipo='LOGOUT',
                modelo='User',
                objeto_id=request.user.pk,
                descripcion=f"Usuario {request.user.username} cerró sesión",
                ip_address=request.META.get('REMOTE_ADDR')
            )
        return super().dispatch(request, *args, **kwargs)


# ============================================================
# PERFIL DE USUARIO - RF-G05
# ============================================================

class PerfilView(LoginRequiredMixin, TemplateView):
    """Vista de perfil de usuario"""
    template_name = 'admision/perfil.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['perfil'] = self.request.user.perfil
        context['form'] = PerfilForm(instance=self.request.user.perfil)
        return context


class PerfilUpdateView(LoginRequiredMixin, UpdateView):
    """Actualizar perfil de usuario"""
    model = Perfil
    form_class = PerfilForm
    template_name = 'admision/perfil_update.html'
    # ✅ CORREGIDO
    success_url = reverse_lazy('admision:perfil')

    def get_object(self, queryset=None):
        return self.request.user.perfil

    def form_valid(self, form):
        messages.success(self.request, "Perfil actualizado correctamente")
        return super().form_valid(form)


class CambiarPasswordView(LoginRequiredMixin, View):
    """Cambiar contraseña - RF-G05"""
    def get(self, request):
        return render(request, 'admision/cambiar_password.html')

    def post(self, request):
        password_actual = request.POST.get('password_actual')
        password_nuevo = request.POST.get('password_nuevo')
        password_confirmar = request.POST.get('password_confirmar')

        if not request.user.check_password(password_actual):
            messages.error(request, "La contraseña actual es incorrecta")
            return redirect('admision:cambiar_password')  # ✅ CORREGIDO

        if password_nuevo != password_confirmar:
            messages.error(request, "Las contraseñas nuevas no coinciden")
            return redirect('admision:cambiar_password')  # ✅ CORREGIDO

        if len(password_nuevo) < 8:
            messages.error(request, "La contraseña debe tener al menos 8 caracteres")
            return redirect('admision:cambiar_password')  # ✅ CORREGIDO

        request.user.set_password(password_nuevo)
        request.user.save()
        messages.success(request, "Contraseña actualizada correctamente")
        return redirect('admision:perfil')  # ✅ CORREGIDO


# ============================================================
# GESTIÓN DE USUARIOS - RF-G02, RF-G03, RF-G04
# ============================================================

class UsuarioListView(LoginRequiredMixin, PermissionRequiredMixin, ListView):
    """Lista de usuarios del sistema"""
    model = User
    template_name = 'admision/usuarios/list.html'
    context_object_name = 'usuarios'
    paginate_by = 20
    permission_required = 'auth.view_user'

    def get_queryset(self):
        queryset = User.objects.select_related('perfil__rol').all()
        busqueda = self.request.GET.get('q')
        if busqueda:
            queryset = queryset.filter(
                Q(username__icontains=busqueda) |
                Q(first_name__icontains=busqueda) |
                Q(last_name__icontains=busqueda) |
                Q(email__icontains=busqueda)
            )
        return queryset


class UsuarioCreateView(LoginRequiredMixin, PermissionRequiredMixin, CreateView):
    """Crear nuevo usuario"""
    form_class = UsuarioForm  # ✅ CAMBIO
    template_name = 'admision/usuarios/form.html'
    success_url = reverse_lazy('admision:usuario_list')
    permission_required = 'auth.add_user'

    def form_valid(self, form):
        # Crear usuario con contraseña temporal
        user = form.save(commit=False)
        user.set_password('Cambio123*')  # Contraseña temporal
        user.save()
        
        # Crear perfil automáticamente
        from admision.models import Perfil
        perfil, created = Perfil.objects.get_or_create(usuario=user)
        perfil.nombres = form.cleaned_data.get('first_name', '')
        perfil.apellidos = form.cleaned_data.get('last_name', '')
        rol = form.cleaned_data.get('rol')
        if rol:
            perfil.rol = rol
        perfil.save()
        
        messages.success(self.request, f"Usuario {user.username} creado correctamente. Contraseña temporal: Cambio123*")
        return redirect(self.success_url)


class UsuarioUpdateView(LoginRequiredMixin, PermissionRequiredMixin, UpdateView):
    """Editar usuario"""
    model = User
    form_class = UsuarioForm  # ✅ CAMBIO: usar form_class en lugar de fields
    template_name = 'admision/usuarios/form.html'
    success_url = reverse_lazy('admision:usuario_list')
    permission_required = 'auth.change_user'

    def form_valid(self, form):
        response = super().form_valid(form)
        user = self.object
        
        # Actualizar el rol en el perfil
        rol = form.cleaned_data.get('rol')
        if hasattr(user, 'perfil'):
            user.perfil.rol = rol
            user.perfil.save()
        
        messages.success(self.request, "Usuario actualizado correctamente")
        return response


class UsuarioToggleActivoView(LoginRequiredMixin, PermissionRequiredMixin, View):
    """Activar/Desactivar usuario - RF-G02"""
    permission_required = 'auth.change_user'

    def post(self, request, pk):
        user = get_object_or_404(User, pk=pk)
        if user == request.user:
            messages.error(request, "No puedes desactivar tu propio usuario")
            return redirect('admision:usuario_list')  # ✅ CORREGIDO
        
        user.is_active = not user.is_active
        user.save()
        
        estado = "activado" if user.is_active else "desactivado"
        messages.success(request, f"Usuario {user.username} {estado} correctamente")
        return redirect('admision:usuario_list')  # ✅ CORREGIDO

class UsuarioDeleteView(LoginRequiredMixin, PermissionRequiredMixin, DeleteView):
    """Eliminar usuario"""
    model = User
    template_name = 'admision/usuarios/confirm_delete.html'
    success_url = reverse_lazy('admision:usuario_list')
    permission_required = 'auth.delete_user'

    def form_valid(self, form):
        if self.object == self.request.user:
            messages.error(self.request, "No puedes eliminar tu propio usuario")
            return redirect('admision:usuario_list')
        messages.success(self.request, f"Usuario '{self.object.username}' eliminado correctamente")
        return super().form_valid(form)

# ============================================================
# PROGRAMAS DE ESTUDIO - RF-AD01
# ============================================================

class ProgramaListView(LoginRequiredMixin, ListView):
    """Lista de programas de estudio"""
    model = ProgramaEstudio
    template_name = 'admision/programas/list.html'
    context_object_name = 'programas'
    paginate_by = 20

    def get_queryset(self):
        queryset = ProgramaEstudio.objects.all()
        busqueda = self.request.GET.get('q')
        if busqueda:
            queryset = queryset.filter(
                Q(nombre__icontains=busqueda) | Q(codigo__icontains=busqueda)
            )
        return queryset


class ProgramaDetailView(LoginRequiredMixin, DetailView):
    """Detalle de programa"""
    model = ProgramaEstudio
    template_name = 'admision/programas/detail.html'
    context_object_name = 'programa'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['vacantes'] = self.object.vacantes.select_related('convocatoria').all()
        context['total_interesados'] = self.object.interesados.count()
        return context


class ProgramaCreateView(LoginRequiredMixin, PermissionRequiredMixin, CreateView):
    """Crear programa"""
    model = ProgramaEstudio
    form_class = ProgramaEstudioForm
    template_name = 'admision/programas/form.html'
    # ✅ CORREGIDO
    success_url = reverse_lazy('admision:programa_list')
    permission_required = 'admision.add_programaestudio'

    def form_valid(self, form):
        messages.success(self.request, "Programa creado correctamente")
        return super().form_valid(form)


class ProgramaUpdateView(LoginRequiredMixin, PermissionRequiredMixin, UpdateView):
    """Editar programa"""
    model = ProgramaEstudio
    form_class = ProgramaEstudioForm
    template_name = 'admision/programas/form.html'
    # ✅ CORREGIDO
    success_url = reverse_lazy('admision:programa_list')
    permission_required = 'admision.change_programaestudio'

    def form_valid(self, form):
        messages.success(self.request, "Programa actualizado correctamente")
        return super().form_valid(form)


class ProgramaDeleteView(LoginRequiredMixin, PermissionRequiredMixin, DeleteView):
    """Eliminar programa"""
    model = ProgramaEstudio
    template_name = 'admision/programas/confirm_delete.html'
    success_url = reverse_lazy('admision:programa_list')
    permission_required = 'admision.delete_programaestudio'

    def form_valid(self, form):
        messages.success(self.request, f"Programa '{self.object.nombre}' eliminado correctamente")
        return super().form_valid(form)


# ============================================================
# CONVOCATORIAS - RF-AD02
# ============================================================

class ConvocatoriaListView(LoginRequiredMixin, ListView):
    """Lista de convocatorias"""
    model = Convocatoria
    template_name = 'admision/convocatorias/list.html'
    context_object_name = 'convocatorias'
    paginate_by = 20


class ConvocatoriaDetailView(LoginRequiredMixin, DetailView):
    """Detalle de convocatoria"""
    model = Convocatoria
    template_name = 'admision/convocatorias/detail.html'
    context_object_name = 'convocatoria'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['vacantes'] = self.object.vacantes.select_related('programa').all()
        context['total_postulantes'] = sum(v.postulaciones.count() for v in self.object.vacantes.all())
        return context


class ConvocatoriaCreateView(LoginRequiredMixin, PermissionRequiredMixin, CreateView):
    """Crear convocatoria"""
    model = Convocatoria
    form_class = ConvocatoriaForm
    template_name = 'admision/convocatorias/form.html'
    # ✅ CORREGIDO
    success_url = reverse_lazy('admision:convocatoria_list')
    permission_required = 'admision.add_convocatoria'

    def form_valid(self, form):
        form.instance.creado_por = self.request.user
        messages.success(self.request, "Convocatoria creada correctamente")
        return super().form_valid(form)


class ConvocatoriaUpdateView(LoginRequiredMixin, PermissionRequiredMixin, UpdateView):
    """Editar convocatoria"""
    model = Convocatoria
    form_class = ConvocatoriaForm
    template_name = 'admision/convocatorias/form.html'
    # ✅ CORREGIDO
    success_url = reverse_lazy('admision:convocatoria_list')
    permission_required = 'admision.change_convocatoria'

class ConvocatoriaDeleteView(LoginRequiredMixin, PermissionRequiredMixin, DeleteView):
    """Eliminar convocatoria"""
    model = Convocatoria
    template_name = 'admision/convocatorias/confirm_delete.html'
    success_url = reverse_lazy('admision:convocatoria_list')
    permission_required = 'admision.delete_convocatoria'

    def form_valid(self, form):
        messages.success(self.request, f"Convocatoria '{self.object.nombre}' eliminada correctamente")
        return super().form_valid(form)


# ============================================================
# PERSONAS (INTERESADOS/POSTULANTES) - RF-AD03, RF-AD04, RF-AD05, RF-AD06, RF-AD07
# ============================================================

class PersonaListView(LoginRequiredMixin, ListView):
    """Lista de personas/interesados - RF-G08, RF-G09"""
    model = Persona
    template_name = 'admision/personas/list.html'
    context_object_name = 'personas'
    paginate_by = 20

    def get_queryset(self):
        queryset = Persona.objects.select_related('programa_interes', 'responsable').all()
        
        # Filtros
        estado = self.request.GET.get('estado')
        canal = self.request.GET.get('canal')
        programa = self.request.GET.get('programa_interes')
        # ✅ CORREGIDO: Cambiado de 'q' a 'busqueda' para coincidir con el formulario
        busqueda = self.request.GET.get('busqueda')
        
        if estado:
            queryset = queryset.filter(estado=estado)
        if canal:
            queryset = queryset.filter(canal=canal)
        if programa:
            queryset = queryset.filter(programa_interes_id=programa)
        if busqueda:
            queryset = queryset.filter(
                Q(nombres__icontains=busqueda) |
                Q(apellido_paterno__icontains=busqueda) |
                Q(apellido_materno__icontains=busqueda) |
                Q(numero_documento__icontains=busqueda) |
                Q(correo__icontains=busqueda)
            )
        
        return queryset

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['filter_form'] = PersonaFilterForm(self.request.GET)
        context['programas'] = ProgramaEstudio.objects.filter(estado=True)
        return context


class PersonaDetailView(LoginRequiredMixin, DetailView):
    """Detalle de persona"""
    model = Persona
    template_name = 'admision/personas/detail.html'
    context_object_name = 'persona'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['postulaciones'] = self.object.postulaciones.select_related(
            'vacante__programa', 'vacante__convocatoria'
        ).all()
        context['comunicaciones'] = self.object.comunicaciones.all()[:10]
        context['actividades'] = self.object.actividades.all()[:10]
        return context


class PersonaCreateView(LoginRequiredMixin, PermissionRequiredMixin, CreateView):
    model = Persona
    form_class = PersonaForm
    template_name = 'admision/personas/form.html'
    success_url = reverse_lazy('admision:persona_list')  # ✅ YA ESTABA CORRECTO
    permission_required = 'admision.add_persona'

    def form_valid(self, form):
        form.instance.responsable = self.request.user
        messages.success(self.request, "Interesado registrado correctamente")
        return super().form_valid(form)


class PersonaUpdateView(LoginRequiredMixin, PermissionRequiredMixin, UpdateView):
    """Editar persona"""
    model = Persona
    form_class = PersonaForm
    template_name = 'admision/personas/form.html'
    success_url = reverse_lazy('admision:persona_list')  # ✅ YA ESTABA CORRECTO
    permission_required = 'admision.change_persona'

    def form_valid(self, form):
        messages.success(self.request, "Datos actualizados correctamente")
        return super().form_valid(form)


class PersonaAsignarResponsableView(LoginRequiredMixin, View):
    """Asignar responsable a interesado - RF-AD07"""
    def post(self, request, pk):
        persona = get_object_or_404(Persona, pk=pk)
        responsable_id = request.POST.get('responsable')
        
        if responsable_id:
            responsable = get_object_or_404(User, pk=responsable_id)
            persona.responsable = responsable
            persona.save()
            messages.success(request, f"Responsable asignado: {responsable.username}")
        else:
            persona.responsable = None
            persona.save()
            messages.success(request, "Responsable removido")
        
        # ✅ CORREGIDO
        return redirect('admision:persona_detail', pk=pk)

class PersonaDeleteView(LoginRequiredMixin, PermissionRequiredMixin, DeleteView):
    """Eliminar persona/interesado"""
    model = Persona
    template_name = 'admision/personas/confirm_delete.html'
    success_url = reverse_lazy('admision:persona_list')
    permission_required = 'admision.delete_persona'

    def form_valid(self, form):
        messages.success(self.request, f"Interesado '{self.object.nombre_completo}' eliminado correctamente")
        return super().form_valid(form)

# ============================================================
# POSTULACIONES - RF-AD11
# ============================================================

class PostulacionListView(LoginRequiredMixin, ListView):
    """Lista de postulaciones - RF-G08, RF-G09"""
    model = Postulacion
    template_name = 'admision/postulaciones/list.html'
    context_object_name = 'postulaciones'
    paginate_by = 20

    def get_queryset(self):
        queryset = Postulacion.objects.select_related(
            'persona', 'vacante__programa', 'vacante__convocatoria', 'modalidad'
        ).all()
        
        estado = self.request.GET.get('estado')
        convocatoria = self.request.GET.get('convocatoria')
        programa = self.request.GET.get('programa')
        busqueda = self.request.GET.get('q')
        
        if estado:
            queryset = queryset.filter(estado=estado)
        if convocatoria:
            queryset = queryset.filter(vacante__convocatoria_id=convocatoria)
        if programa:
            queryset = queryset.filter(vacante__programa_id=programa)
        if busqueda:
            queryset = queryset.filter(
                Q(codigo_postulacion__icontains=busqueda) |
                Q(persona__nombres__icontains=busqueda) |
                Q(persona__apellido_paterno__icontains=busqueda)
            )
        
        return queryset


class PostulacionDetailView(LoginRequiredMixin, DetailView):
    """Detalle de postulación"""
    model = Postulacion
    template_name = 'admision/postulaciones/detail.html'
    context_object_name = 'postulacion'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['documentos'] = self.object.documentos.select_related('tipo_documento').all()
        context['evaluaciones'] = self.object.evaluaciones.all()
        context['resultado'] = getattr(self.object, 'resultado', None)
        return context


class PostulacionCreateView(LoginRequiredMixin, PermissionRequiredMixin, CreateView):
    """Crear postulación - RF-AD11"""
    model = Postulacion
    form_class = PostulacionForm
    template_name = 'admision/postulaciones/form.html'
    # ✅ CORREGIDO
    success_url = reverse_lazy('admision:postulacion_list')
    permission_required = 'admision.add_postulacion'

    def form_valid(self, form):
        form.instance.creado_por = self.request.user
        messages.success(self.request, f"Postulación creada: {form.instance.codigo_postulacion}")
        return super().form_valid(form)


class PostulacionUpdateView(LoginRequiredMixin, PermissionRequiredMixin, UpdateView):
    model = Postulacion
    form_class = PostulacionForm
    template_name = 'admision/postulaciones/form.html'
    success_url = reverse_lazy('admision:postulacion_list')  # ✅ YA ESTABA CORRECTO
    permission_required = 'admision.change_postulacion'

    def form_valid(self, form):
        messages.success(self.request, "Postulación actualizada correctamente")
        return super().form_valid(form)


class PostulacionCambiarEstadoView(LoginRequiredMixin, View):
    """Cambiar estado de postulación"""
    def post(self, request, pk):
        postulacion = get_object_or_404(Postulacion, pk=pk)
        nuevo_estado = request.POST.get('estado')
        
        if nuevo_estado and nuevo_estado in dict(EstadoPostulacion.choices):
            postulacion.estado = nuevo_estado
            postulacion.save()
            messages.success(request, f"Estado actualizado a: {postulacion.get_estado_display()}")
        else:
            messages.error(request, "Estado no válido")
        
        # ✅ CORREGIDO
        return redirect('admision:postulacion_detail', pk=pk)

class PostulacionDeleteView(LoginRequiredMixin, PermissionRequiredMixin, DeleteView):
    """Eliminar postulación"""
    model = Postulacion
    template_name = 'admision/postulaciones/confirm_delete.html'
    success_url = reverse_lazy('admision:postulacion_list')
    permission_required = 'admision.delete_postulacion'

    def form_valid(self, form):
        messages.success(self.request, f"Postulación '{self.object.codigo_postulacion}' eliminada correctamente")
        return super().form_valid(form)
    
# ============================================================
# DOCUMENTOS - RF-AD12
# ============================================================

class DocumentoListView(LoginRequiredMixin, ListView):
    """Lista de documentos"""
    model = DocumentoPostulante
    template_name = 'admision/documentos/list.html'
    context_object_name = 'documentos'
    paginate_by = 20

    def get_queryset(self):
        queryset = DocumentoPostulante.objects.select_related(
            'postulacion__persona', 'tipo_documento', 'usuario_revisor'
        ).all()
        
        estado = self.request.GET.get('estado')
        if estado:
            queryset = queryset.filter(estado_revision=estado)
        
        return queryset


class DocumentoCreateView(LoginRequiredMixin, CreateView):
    """Subir documento - RF-AD12"""
    model = DocumentoPostulante
    form_class = DocumentoPostulanteForm
    template_name = 'admision/documentos/form.html'

    def get_form_kwargs(self):
        """Pasa el postulacion_id desde la URL al formulario"""
        kwargs = super().get_form_kwargs()
        postulacion_id = self.request.GET.get('postulacion')
        if postulacion_id:
            from .models import Postulacion
            postulacion = get_object_or_404(Postulacion, pk=postulacion_id)
            kwargs['instance'] = DocumentoPostulante(postulacion=postulacion)
        return kwargs

    def get_success_url(self):
        return reverse('admision:postulacion_detail', kwargs={'pk': self.object.postulacion.pk})

    def form_valid(self, form):
        # Asegurar que la postulacion esté asignada
        if not form.instance.postulacion:
            postulacion_id = self.request.GET.get('postulacion')
            if postulacion_id:
                from .models import Postulacion
                form.instance.postulacion = get_object_or_404(Postulacion, pk=postulacion_id)
        messages.success(self.request, "Documento subido correctamente")
        return super().form_valid(form)




class DocumentoRevisionView(LoginRequiredMixin, PermissionRequiredMixin, UpdateView):
    """Revisar documento - RF-AD12"""
    model = DocumentoPostulante
    form_class = RevisionDocumentoForm
    template_name = 'admision/documentos/revision.html'
    permission_required = 'admision.change_documentopostulante'

    def get_success_url(self):
        # ✅ CORREGIDO
        return reverse('admision:documento_list')

    def form_valid(self, form):
        form.instance.usuario_revisor = self.request.user
        form.instance.fecha_revision = timezone.now()
        messages.success(self.request, "Documento revisado correctamente")
        return super().form_valid(form)

class DocumentoDeleteView(LoginRequiredMixin, PermissionRequiredMixin, DeleteView):
    """Eliminar documento"""
    model = DocumentoPostulante
    template_name = 'admision/documentos/confirm_delete.html'
    success_url = reverse_lazy('admision:documento_list')
    permission_required = 'admision.delete_documentopostulante'

    def form_valid(self, form):
        messages.success(self.request, "Documento eliminado correctamente")
        return super().form_valid(form)

# ============================================================
# EVALUACIONES - RF-AD16
# ============================================================

class EvaluacionListView(LoginRequiredMixin, ListView):
    """Lista de evaluaciones"""
    model = Evaluacion
    template_name = 'admision/evaluaciones/list.html'
    context_object_name = 'evaluaciones'
    paginate_by = 20


class EvaluacionCreateView(LoginRequiredMixin, PermissionRequiredMixin, CreateView):
    """Registrar evaluación"""
    model = Evaluacion
    form_class = EvaluacionForm
    template_name = 'admision/evaluaciones/form.html'
    # ✅ CORREGIDO
    success_url = reverse_lazy('admision:evaluacion_list')
    permission_required = 'admision.add_evaluacion'

    def form_valid(self, form):
        form.instance.usuario = self.request.user
        messages.success(self.request, "Evaluación registrada correctamente")
        return super().form_valid(form)


class EvaluacionUpdateView(LoginRequiredMixin, PermissionRequiredMixin, UpdateView):
    """Editar evaluación"""
    model = Evaluacion
    form_class = EvaluacionForm
    template_name = 'admision/evaluaciones/form.html'
    # ✅ CORREGIDO
    success_url = reverse_lazy('admision:evaluacion_list')
    permission_required = 'admision.change_evaluacion'

class EvaluacionDeleteView(LoginRequiredMixin, PermissionRequiredMixin, DeleteView):
    """Eliminar evaluación"""
    model = Evaluacion
    template_name = 'admision/evaluaciones/confirm_delete.html'
    success_url = reverse_lazy('admision:evaluacion_list')
    permission_required = 'admision.delete_evaluacion'

    def form_valid(self, form):
        messages.success(self.request, "Evaluación eliminada correctamente")
        return super().form_valid(form)

# ============================================================
# RESULTADOS - RF-AD16, RF-AD17
# ============================================================

class ResultadoListView(LoginRequiredMixin, ListView):
    """Lista de resultados"""
    model = ResultadoAdmisionModel
    template_name = 'admision/resultados/list.html'
    context_object_name = 'resultados'
    paginate_by = 20


class ResultadoCreateView(LoginRequiredMixin, PermissionRequiredMixin, CreateView):
    """Publicar resultado"""
    model = ResultadoAdmisionModel
    form_class = ResultadoForm  # ✅ CAMBIO: usar form_class en lugar de fields
    template_name = 'admision/resultados/form.html'
    success_url = reverse_lazy('admision:resultado_list')
    permission_required = 'admision.add_resultadoadmisionmodel'

    def form_valid(self, form):
        form.instance.usuario = self.request.user
        messages.success(self.request, "Resultado publicado correctamente")
        return super().form_valid(form)


# ============================================================
# COMUNICACIONES - RF-AD08
# ============================================================

class ComunicacionListView(LoginRequiredMixin, ListView):
    """Lista de comunicaciones"""
    model = Comunicacion
    template_name = 'admision/comunicaciones/list.html'
    context_object_name = 'comunicaciones'
    paginate_by = 20

    def get_queryset(self):
        return Comunicacion.objects.select_related('persona', 'usuario').all()


class ComunicacionCreateView(LoginRequiredMixin, CreateView):
    """Registrar comunicación - RF-AD08"""
    model = Comunicacion
    form_class = ComunicacionForm
    template_name = 'admision/comunicaciones/form.html'
    # ✅ CORREGIDO
    success_url = reverse_lazy('admision:comunicacion_list')

    def form_valid(self, form):
        form.instance.usuario = self.request.user
        messages.success(self.request, "Comunicación registrada correctamente")
        return super().form_valid(form)

class ComunicacionDeleteView(LoginRequiredMixin, PermissionRequiredMixin, DeleteView):
    """Eliminar comunicación"""
    model = Comunicacion
    template_name = 'admision/comunicaciones/confirm_delete.html'
    success_url = reverse_lazy('admision:comunicacion_list')
    permission_required = 'admision.delete_comunicacion'

    def form_valid(self, form):
        messages.success(self.request, "Comunicación eliminada correctamente")
        return super().form_valid(form)

# ============================================================
# ACTIVIDADES - RF-AD14, RF-AD15
# ============================================================

class ActividadListView(LoginRequiredMixin, ListView):
    """Lista de actividades"""
    model = Actividad
    template_name = 'admision/actividades/list.html'
    context_object_name = 'actividades'
    paginate_by = 20

    def get_queryset(self):
        return Actividad.objects.select_related('persona', 'responsable').all()


class ActividadCreateView(LoginRequiredMixin, CreateView):
    """Programar actividad - RF-AD14"""
    model = Actividad
    form_class = ActividadForm
    template_name = 'admision/actividades/form.html'
    # ✅ CORREGIDO
    success_url = reverse_lazy('admision:actividad_list')

    def form_valid(self, form):
        form.instance.responsable = self.request.user
        messages.success(self.request, "Actividad programada correctamente")
        return super().form_valid(form)


class ActividadCompletarView(LoginRequiredMixin, View):
    """Marcar actividad como completada"""
    def post(self, request, pk):
        actividad = get_object_or_404(Actividad, pk=pk)
        actividad.completada = True
        actividad.fecha_realizacion = timezone.now()
        actividad.save()
        messages.success(request, "Actividad marcada como completada")
        # ✅ CORREGIDO
        return redirect('admision:actividad_list')

class ActividadDeleteView(LoginRequiredMixin, PermissionRequiredMixin, DeleteView):
    """Eliminar actividad"""
    model = Actividad
    template_name = 'admision/actividades/confirm_delete.html'
    success_url = reverse_lazy('admision:actividad_list')
    permission_required = 'admision.delete_actividad'

    def form_valid(self, form):
        messages.success(self.request, "Actividad eliminada correctamente")
        return super().form_valid(form)

# ============================================================
# TABLERO KANBAN - RF-AD10
# ============================================================

class KanbanView(LoginRequiredMixin, TemplateView):
    """Tablero Kanban para gestión de etapas - RF-AD10"""
    template_name = 'admision/kanban.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        
        # Agrupar postulaciones por estado
        context['columnas'] = []
        for estado_value, estado_label in EstadoPostulacion.choices:
            postulaciones = Postulacion.objects.filter(
                estado=estado_value
            ).select_related('persona', 'vacante__programa')[:20]
            
            context['columnas'].append({
                'estado': estado_value,
                'label': estado_label,
                'postulaciones': postulaciones,
                'count': postulaciones.count()
            })
        
        return context


class KanbanMoveView(LoginRequiredMixin, View):
    """Mover postulación en el Kanban"""
    def post(self, request, pk):
        postulacion = get_object_or_404(Postulacion, pk=pk)
        nuevo_estado = request.POST.get('estado')
        
        if nuevo_estado and nuevo_estado in dict(EstadoPostulacion.choices):
            postulacion.estado = nuevo_estado
            postulacion.save()
            return JsonResponse({'success': True, 'message': 'Estado actualizado'})
        
        return JsonResponse({'success': False, 'message': 'Estado no válido'}, status=400)


# ============================================================
# CAMPANAS - RF-AD20
# ============================================================

class CampanaListView(LoginRequiredMixin, ListView):
    """Lista de campañas"""
    model = Campana
    template_name = 'admision/campanas/list.html'
    context_object_name = 'campanas'
    paginate_by = 20


class CampanaCreateView(LoginRequiredMixin, PermissionRequiredMixin, CreateView):
    """Crear campaña"""
    model = Campana
    form_class = CampanaForm  # ✅ CAMBIO: usar form_class en lugar de fields
    template_name = 'admision/campanas/form.html'
    success_url = reverse_lazy('admision:campana_list')
    permission_required = 'admision.add_campana'

    def form_valid(self, form):
        form.instance.responsable = self.request.user
        messages.success(self.request, "Campaña creada correctamente")
        return super().form_valid(form)

class CampanaUpdateView(LoginRequiredMixin, PermissionRequiredMixin, UpdateView):
    """Editar campaña - RF-AD20"""
    model = Campana
    form_class = CampanaForm  # Usa el mismo formulario que crear
    template_name = 'admision/campanas/form.html'
    success_url = reverse_lazy('admision:campana_list')
    permission_required = 'admision.change_campana'

    def form_valid(self, form):
        messages.success(self.request, f"Campaña '{form.instance.nombre}' actualizada correctamente")
        return super().form_valid(form)

class CampanaDeleteView(LoginRequiredMixin, PermissionRequiredMixin, DeleteView):
    """Eliminar campaña"""
    model = Campana
    template_name = 'admision/campanas/confirm_delete.html'
    success_url = reverse_lazy('admision:campana_list')
    permission_required = 'admision.delete_campana'

    def form_valid(self, form):
        messages.success(self.request, f"Campaña '{self.object.nombre}' eliminada correctamente")
        return super().form_valid(form)

# ============================================================
# NOTIFICACIONES - RF-G10
# ============================================================

class NotificacionListView(LoginRequiredMixin, ListView):
    """Lista de notificaciones"""
    model = Notificacion
    template_name = 'admision/notificaciones/list.html'
    context_object_name = 'notificaciones'
    paginate_by = 20

    def get_queryset(self):
        return Notificacion.objects.filter(usuario=self.request.user)


class NotificacionMarcarLeidaView(LoginRequiredMixin, View):
    """Marcar notificación como leída"""
    def post(self, request, pk):
        notificacion = get_object_or_404(Notificacion, pk=pk, usuario=request.user)
        notificacion.leida = True
        notificacion.save()
        return JsonResponse({'success': True})


class NotificacionMarcarTodasLeidasView(LoginRequiredMixin, View):
    """Marcar todas las notificaciones como leídas"""
    def post(self, request):
        Notificacion.objects.filter(usuario=request.user, leida=False).update(leida=True)
        return JsonResponse({'success': True})


# ============================================================
# AUDITORÍA - RF-G13, RF-G14
# ============================================================

class AuditoriaListView(LoginRequiredMixin, PermissionRequiredMixin, ListView):
    """Lista de registros de auditoría"""
    model = Auditoria
    template_name = 'admision/auditoria/list.html'
    context_object_name = 'auditorias'
    paginate_by = 50
    permission_required = 'admision.view_auditoria'

    def get_queryset(self):
        queryset = Auditoria.objects.select_related('usuario').all()
        
        usuario = self.request.GET.get('usuario')
        tipo = self.request.GET.get('tipo')
        fecha_desde = self.request.GET.get('fecha_desde')
        fecha_hasta = self.request.GET.get('fecha_hasta')
        
        if usuario:
            queryset = queryset.filter(usuario_id=usuario)
        if tipo:
            queryset = queryset.filter(tipo=tipo)
        if fecha_desde:
            queryset = queryset.filter(creado_en__gte=fecha_desde)
        if fecha_hasta:
            queryset = queryset.filter(creado_en__lte=fecha_hasta)
        
        return queryset


# ============================================================
# REPORTES - RF-G11, RF-G12
# ============================================================

class ReporteDashboardView(LoginRequiredMixin, TemplateView):
    """Vista de reportes del dashboard"""
    template_name = 'admision/reportes/dashboard.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        
        # Estadísticas generales
        context['stats'] = {
            'total_personas': Persona.objects.count(),
            'por_estado': dict(
                Persona.objects.values_list('estado').annotate(count=Count('id'))
            ),
            'por_canal': dict(
                Persona.objects.values_list('canal').annotate(count=Count('id'))
            ),
            'por_programa': dict(
                Persona.objects.values_list('programa_interes__nombre').annotate(count=Count('id'))
            ),
        }
        
        return context


class ExportarPersonasExcelView(LoginRequiredMixin, View):
    """Exportar lista de personas a Excel - RF-G12"""
    def get(self, request):
        from .utils import generar_excel_personas
        response = generar_excel_personas(Persona.objects.all())
        return response


class ExportarPostulacionesExcelView(LoginRequiredMixin, View):
    """Exportar postulaciones a Excel"""
    def get(self, request):
        from .utils import generar_excel_postulaciones
        response = generar_excel_postulaciones(Postulacion.objects.all())
        return response


class GenerarReportePDFView(LoginRequiredMixin, View):
    """Generar reporte en PDF - RF-G11"""
    def get(self, request, tipo_reporte):
        from .utils import generar_reporte_pdf
        
        if tipo_reporte == 'postulaciones':
            data = Postulacion.objects.select_related('persona', 'vacante__programa').all()
            titulo = 'Reporte de Postulaciones'
        elif tipo_reporte == 'evaluaciones':
            data = Evaluacion.objects.select_related('postulacion__persona').all()
            titulo = 'Reporte de Evaluaciones'
        else:
            messages.error(request, "Tipo de reporte no válido")
            # ✅ CORREGIDO (no existe 'reporte_list', es 'reporte_dashboard')
            return redirect('admision:reporte_dashboard')
        
        response = generar_reporte_pdf(data, titulo)
        return response


# ============================================================
# API VIEWS (para AJAX y servicios) - RF-G15
# ============================================================

class APIPostulacionesPorEstadoView(LoginRequiredMixin, View):
    """API para obtener postulaciones por estado (usado en gráficos)"""
    def get(self, request):
        data = list(
            Postulacion.objects.values('estado').annotate(total=Count('id')).order_by('-total')
        )
        return JsonResponse(data, safe=False)


class APIInteresadosPorCanalView(LoginRequiredMixin, View):
    """API para obtener interesados por canal"""
    def get(self, request):
        data = list(
            Persona.objects.values('canal').annotate(total=Count('id')).order_by('-total')
        )
        return JsonResponse(data, safe=False)


class APIPostulacionesPorMesView(LoginRequiredMixin, View):
    """API para obtener postulaciones por mes"""
    def get(self, request):
        doce_meses_atras = timezone.now() - timedelta(days=365)
        data = list(
            Postulacion.objects.filter(fecha_postulacion__gte=doce_meses_atras)
            .annotate(mes=TruncMonth('fecha_postulacion'))
            .values('mes')
            .annotate(total=Count('id'))
            .order_by('mes')
        )
        # Formatear fechas
        for item in data:
            if item['mes']:
                item['mes'] = item['mes'].strftime('%Y-%m')
        return JsonResponse(data, safe=False)