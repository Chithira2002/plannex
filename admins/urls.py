from django.urls import path
from . import views

urlpatterns = [

    path('register/', views.admin_register, name='admin_register'),
    path('login/', views.admin_login, name='admin_login'),
    path('dashboard/', views.admin_dashboard, name='admin_dashboard'),
    path('logout/', views.admin_logout, name='admin_logout'),

    path('manage-tutors/', views.manage_tutors, name='manage_tutors'),
    path('manage-students/', views.manage_students, name='manage_students'),
    path('approve-tutor/<int:tutor_id>/',views.approve_tutor,name='approve_tutor'),
    path('reject-tutor/<int:tutor_id>/',views.reject_tutor,name='reject_tutor'),
    path('delete-tutor/<int:tutor_id>/',views.delete_tutor,name='delete_tutor'),
    path('block-student/<int:student_id>/', views.block_student, name='block_student'),

# =========================================================
# Feedback Management
# =========================================================
path(
    'admin/feedback/',
    views.feedback_dashboard,
    name='feedback_dashboard'
),

path(
    'admin/feedback/view/',
    views.view_feedbacks,
    name='view_feedbacks'
),

path(
    'admin/feedback/replies/',
    views.reply_feedback_list,
    name='reply_feedback_list'
),

path(
    'admin/feedback/reply/<int:feedback_id>/',
    views.reply_feedback,
    name='reply_feedback'
),


path('send-notification/', views.send_notification, name='send_notification'),
path('student-detail/<int:student_id>/', views.student_detail, name='student_detail'),
path('block-student/<int:student_id>/', views.block_student, name='block_student'),
path('activate-student/<int:student_id>/', views.activate_student, name='activate_student'),
path('get-tutor-details/<int:tutor_id>/', views.get_tutor_details, name='get_tutor_details'),

]