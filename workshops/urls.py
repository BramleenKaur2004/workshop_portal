from django.urls import path
from . import views

app_name = 'workshops'

urlpatterns = [
    path('', views.WorkshopListView.as_view(), name='workshop_list'),
    path('create/', views.WorkshopCreateView.as_view(), name='workshop_create'),
    path('<int:pk>/', views.WorkshopDetailView.as_view(), name='workshop_detail'),
    path('<int:pk>/edit/', views.WorkshopUpdateView.as_view(), name='workshop_update'),
    path('<int:pk>/delete/', views.WorkshopDeleteView.as_view(), name='workshop_delete'),
]
