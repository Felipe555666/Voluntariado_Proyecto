from django.urls import path, include
from rest_framework import routers
from . import views

# Creamos el router siguiendo el mismo patrón del proyecto base
router = routers.DefaultRouter()

# Registramos los ViewSets para la API
router.register(r'organizacion', views.OrganizacionViewSet, basename='organizacion')
router.register(r'actividad', views.ActividadViewSet, basename='actividad')
router.register(r'voluntario', views.VoluntarioViewSet, basename='voluntario')
router.register(r'postulacion', views.PostulacionViewSet, basename='postulacion')

# URLs del HTML/Web Interface
web_urlpatterns = [
    # Inicio
    path('', views.InicioView.as_view(), name='inicio'),
    
    # Organizaciones
    path('organizaciones/', views.OrganizacionListView.as_view(), name='organizacion_list'),
    path('organizaciones/<int:pk>/', views.OrganizacionDetailView.as_view(), name='organizacion_detail'),
    path('organizaciones/crear/', views.OrganizacionCreateView.as_view(), name='organizacion_create'),
    path('organizaciones/<int:pk>/editar/', views.OrganizacionUpdateView.as_view(), name='organizacion_update'),
    path('organizaciones/<int:pk>/eliminar/', views.OrganizacionDeleteView.as_view(), name='organizacion_delete'),
    
    # Actividades
    path('actividades/', views.ActividadListView.as_view(), name='actividad_list'),
    path('actividades/<int:pk>/', views.ActividadDetailView.as_view(), name='actividad_detail'),
    path('actividades/crear/', views.ActividadCreateView.as_view(), name='actividad_create'),
    path('actividades/<int:pk>/editar/', views.ActividadUpdateView.as_view(), name='actividad_update'),
    path('actividades/<int:pk>/eliminar/', views.ActividadDeleteView.as_view(), name='actividad_delete'),
    
    # Voluntarios
    path('voluntarios/', views.VoluntarioListView.as_view(), name='voluntario_list'),
    path('voluntarios/<int:pk>/', views.VoluntarioDetailView.as_view(), name='voluntario_detail'),
    path('voluntarios/crear/', views.VoluntarioCreateView.as_view(), name='voluntario_create'),
    path('voluntarios/<int:pk>/editar/', views.VoluntarioUpdateView.as_view(), name='voluntario_update'),
    path('voluntarios/<int:pk>/eliminar/', views.VoluntarioDeleteView.as_view(), name='voluntario_delete'),
    
    # Postulaciones
    path('postulaciones/', views.PostulacionListView.as_view(), name='postulacion_list'),
    path('postulaciones/<int:pk>/', views.PostulacionDetailView.as_view(), name='postulacion_detail'),
    path('postulaciones/crear/', views.PostulacionCreateView.as_view(), name='postulacion_create'),
    path('postulaciones/<int:pk>/editar/', views.PostulacionUpdateView.as_view(), name='postulacion_update'),
    path('postulaciones/<int:pk>/eliminar/', views.PostulacionDeleteView.as_view(), name='postulacion_delete'),
]

urlpatterns = [
    path('api/', include(router.urls)),  # API endpoints bajo /api/
] + web_urlpatterns  # URLs web en la raíz
