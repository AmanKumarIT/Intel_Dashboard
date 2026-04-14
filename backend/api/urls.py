from django.urls import path
from . import views

urlpatterns = [
    path('overview/', views.overview, name='overview'),
    path('brands/', views.brands, name='brands'),
    path('brand/<str:name>/', views.brand_detail, name='brand_detail'),
    path('product/<str:product_id>/', views.product_detail, name='product_detail'),
    path('insights/', views.agent_insights, name='agent_insights'),
    path('status/', views.system_status, name='status'),
]

