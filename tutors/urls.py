from django.urls import path
from . import views

urlpatterns = [
    path('register/', views.tutor_register, name='tutor_register'),
    path('login/', views.tutor_login, name='tutor_login'),
    path('dashboard/', views.tutor_dashboard, name='tutor_dashboard'),
    path('logout/', views.tutor_logout, name='tutor_logout'),

    # PROFILE SYSTEM
    path('profile/', views.tutor_profile, name='tutor_profile'),
    path('edit-profile/', views.tutor_edit_profile, name='tutor_edit_profile'),

    # OPTIONAL CRUD
    path('update/<int:id>/', views.tutor_update, name='tutor_update'),
    path('delete/<int:id>/', views.tutor_delete, name='tutor_delete'),
    
    # SLOT MANAGEMENT
    path('bookings/',views.tutor_bookings,name='tutor_bookings'),
    path('create-slot/', views.create_slot, name='create_slot'),
    path('slot-list/', views.slot_list, name='slot_list'),
    path('approve-booking/<int:booking_id>/',views.approve_booking,name='approve_booking'),
    path('complete-booking/<int:booking_id>/',views.complete_booking,name='complete_booking'),
    path('cancel-booking/<int:booking_id>/',views.cancel_booking,name='cancel_booking'),

# EXAM MANAGEMENT
# path('exams/', views.exam_center, name='exam_center'),
# path('create-exam/', views.create_exam, name='create_exam'),
# path('exam-list/', views.exam_list, name='exam_list'),
# path('edit-exam/<int:id>/', views.edit_exam, name='edit_exam'),
# path('delete-exam/<int:id>/', views.delete_exam, name='delete_exam'),
# # path('add-question/<int:exam_id>/', views.add_question, name='add_question'),
# path('question-list/<int:exam_id>/', views.question_list, name='question_list'),
# path('delete-question/<int:id>/', views.delete_question, name='delete_question'),
# path('student-results/', views.student_results, name='student_results'),
# path('exam-types/', views.exam_types, name='exam_types'),
# path('create-model-paper/',views.create_model_paper,name='create_model_paper'),
# path('model-paper-list/',views.model_paper_list,name='model_paper_list'),
path('slot-dashboard/', views.slot_dashboard, name='slot_dashboard'),




   # =========================================================
    # TUTOR - WEEKEND EXAM MANAGEMENT
    # ========================================================

    path("exam-dashboard/",views.exam_dashboard,name="exam_dashboard"),
    path("weekend-exam/create/", views.create_weekend_exam, name="create_weekend_exam"),
    path("weekend-exam/<int:exam_id>/add-question/", views.add_weekend_question, name="add_weekend_question"),
    path("weekend-exam/question/<int:question_id>/edit/", views.edit_weekend_question, name="edit_weekend_question"),
    path("weekend-exam/question/<int:question_id>/delete/", views.delete_weekend_question, name="delete_weekend_question"),
    path("weekend-exam/<int:exam_id>/publish/", views.publish_weekend_exam, name="publish_weekend_exam"),
    path("exam/<int:exam_id>/evaluate/", views.tutor_evaluate_exam, name="tutor_evaluate_exam"),
    path("exam/<int:exam_id>/save-marks/", views.save_marks, name="save_marks"),
    path("exam/<int:exam_id>/finalize/", views.finalize_exam, name="finalize_exam"),
    path("exam/<int:exam_id>/answers/", views.exam_answer_sheets, name="exam_answer_sheets"),
    path("tutor/attempt/<int:attempt_id>/sheet/",views.attempt_sheet,name="attempt_sheet"),
    path("student/result/<int:result_id>/",views.weekend_result_view,name="student_result"),


    path(
    "timetables/",
    views.timetable_list,
    name="timetable_list"
),

path(
    "performance/<int:performance_id>/edit/",
    views.edit_performance,
    name="edit_performance"
),
path(
    "timetable/<int:timetable_id>/edit/",
    views.edit_timetable,
    name="edit_timetable"
),
path(
    "timetable/<int:timetable_id>/delete/",
    views.delete_timetable,
    name="delete_timetable"
),
path(
    "performance/<int:performance_id>/delete/",
    views.delete_performance,
    name="delete_performance"
),


  path(
        "knowledge-base/",
        views.knowledge_base,
        name="knowledge_base"
    ),

    path(
        "knowledge/<int:id>/",
        views.learning_materials,
        name="learning_materials"
    ),

    path(
        "knowledge/<int:id>/add-video/",
        views.add_video,
        name="add_video"
    ),

    path(
        "knowledge/<int:id>/add-link/",
        views.add_link,
        name="add_link"
    ),

    path(
        "knowledge/<int:id>/add-pdf/",
        views.add_pdf,
        name="add_pdf"
    ),

path(
    'tutor/feedbacks/',
    views.tutor_feedbacks,
    name='tutor_feedbacks'
),

# Tutor performance dashboard (student list)
#===================================================

    path(
        "student-performance/",
        views.tutor_student_performance,
        name="tutor_student_performance"
    ),

#     path(
#     "student-performance/<int:student_id>/",
#     views.student_full_performance,
#     name="student_full_performance"
# ),


]

