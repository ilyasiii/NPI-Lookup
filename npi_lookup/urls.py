from django.urls import path
from . import views

app_name = 'npi_lookup'

urlpatterns = [
    # API Info
    path('', views.api_info, name='api_info'),
    
    # Provider lookup (by NPI number or name)
    path('provider/', views.provider_lookup, name='provider_lookup'),
    
    # Organization lookup
    path('organization/', views.organization_lookup, name='organization_lookup'),
]
