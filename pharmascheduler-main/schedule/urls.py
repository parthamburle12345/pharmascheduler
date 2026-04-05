from django.urls import path
from . import views

urlpatterns = [
    path('', views.current_schedule, name='current'),
    path('generate/', views.generate_schedule_view, name='generate_schedule'),
    path('<int:schedule_id>/', views.schedule_detail, name='schedule_detail'),
    path('<int:schedule_id>/delete/', views.delete_schedule, name='delete_schedule'),
]