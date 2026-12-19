from django.urls import path

from . import views

urlpatterns = [
    path("", views.student_list, name="student-list"),
    path("students/new/", views.student_create, name="student-create"),
    path("students/<int:pk>/", views.student_detail, name="student-detail"),
    path("students/<int:pk>/edit/", views.student_update, name="student-update"),
    path("students/<int:pk>/delete/", views.student_delete, name="student-delete"),
]
