from django.urls import path
from . import views

urlpatterns = [
    path("students/", views.student_chat_list, name="student_chat_list"),
    path("room/<int:student_id>/", views.open_chat, name="open_chat"),
    path("student-room/<int:tutor_id>/", views.student_open_chat, name="student_open_chat"),
    path("tutors/", views.tutor_list, name="tutor_list"),
    
    
]