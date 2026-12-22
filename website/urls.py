from django.urls import path
from django.views.generic.base import RedirectView

from . import views

app_name = 'website'

urlpatterns = [
    path('', views.home, name='home'),
    path('projects/', views.project_list, name='projects'),
    path('projects/<slug:slug>/', views.project_detail, name='project'),
    # Old portfolio and blog addresses
    path('blog/', RedirectView.as_view(pattern_name='website:home', permanent=True)),
    path('blog/<path:rest>', RedirectView.as_view(url='/', permanent=True)),
]
