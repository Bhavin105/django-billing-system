from django.urls import path
from . import views

urlpatterns = [
    path('', views.pos_dashboard, name='pos_dashboard'),
    path('inventory/', views.inventory_list, name='inventory_list'),
    path('inventory/add/', views.add_product, name='add_product'),
    
    # New URLs added below:
    path('inventory/update/<int:pk>/', views.update_product, name='update_product'),
    path('inventory/delete/<int:pk>/', views.delete_product, name='delete_product'),
    path('report/', views.day_report, name='day_report'),
    path('checkout/', views.process_checkout, name='process_checkout'),
]