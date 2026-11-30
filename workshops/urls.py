from django.urls import path
from . import views

app_name = 'workshops'

urlpatterns = [
    path('', views.placeholder_view, name='workshop_list'),
    path('create/', views.placeholder_view, name='workshop_create'),
    path('<int:pk>/', views.placeholder_view, name='workshop_detail'),
    path('<int:pk>/edit/', views.placeholder_view, name='workshop_update'),
    path('<int:pk>/delete/', views.placeholder_view, name='workshop_delete'),
]
