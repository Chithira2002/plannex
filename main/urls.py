from django.urls import path
from . import views

urlpatterns = [

    # =========================================================
    # HOME
    # =========================================================

    path(
        '',
        views.index,
        name='index'
    ),

    # =========================================================
    # AUTH
    # =========================================================

    path(
        'register/',
        views.register_student,
        name='register'
    ),

    path(
        'login/',
        views.login_student,
        name='login'
    ),

    path(
        'success/',
        views.success,
        name='success'
    ),

    path('google-success/', views.google_success, name='google_success'),

    # =========================================================
    # PROFILE
    # =========================================================

    path(
        'profile/',
        views.profile,
        name='profile'
    ),

    path(
        'edit-profile/',
        views.edit_profile,
        name='edit_profile'
    ),



    # =========================================================
    # PERFORMANCE
    # =========================================================

    # path(
    #     'performance/',
    #     views.performance,
    #     name='performance'
    # ),

    # =========================================================
    # EXAMS
    # =========================================================

    # path(
    #     'exams/',
    #     views.exams,
    #     name='exams'
    # ),

    # path(
    #     'exam-notifications/',
    #     views.exam_notifications,
    #     name='exam_notifications'
    # ),

    # path(
    #     'attend-exam/<int:exam_id>/',
    #     views.attend_exam,
    #     name='attend_exam'
    # ),

    # path(
    #     'my-exam-results/',
    #     views.my_exam_results,
    #     name='my_exam_results'
    # ),
    # path('exam-dashboard/', views.exam_dashboard, name='exam_dashboard'),
    
#     path(
#     'student-available-exams/',
#     views.available_exams,
#     name='student_available_exams'
# ),

# path(
#     'exam-type/<str:exam_type>/',
#     views.exam_type_page,
#     name='exam_type_page'
# ),

# path(
#     'available-exams/',
#     views.available_exams,
#     name='available_exams'
# ),



    # =========================================================
    # CHAT
    # =========================================================

    path(
        'chat/',
        views.chat,
        name='chat'
    ),

    # =========================================================
    # FEEDBACK
    # =========================================================

path(
    'feedback/',
    views.feedback,
    name='feedback_old'
),

path(
    'student/feedback/',
    views.feedback,
    name='feedback'
),

path(
    'student/feedback-history/',
    views.student_feedback_history,
    name='student_feedback_history'
),

    # =========================================================
    # TUTOR DASHBOARD
    # =========================================================

    path(
        'tutor-dashboard/',
        views.tutor_dashboard,
        name='tutor_dashboard'
    ),

    # =========================================================
    # SLOT BOOKING
    # =========================================================

    path(
        'available-slots/',
        views.available_slots,
        name='available_slots'
    ),

    path(
        'book-slot/<int:slot_id>/',
        views.book_slot,
        name='book_slot'
    ),

    path(
        'my-bookings/',
        views.my_bookings,
        name='my_bookings'
    ),

    path(
        'cancel-booking/<int:booking_id>/',
        views.cancel_booking,
        name='cancel_booking'
    ),

    # path(
    #     'exam-types/',
    #     views.exam_types,
    #     name='exam_types'
    # ),

    # path('exams/<str:exam_type>/', views.exam_page, name='exam_page'),
    # path('student-model-papers/',views.student_model_papers,name='student_model_papers'),
    # path(
    #     "student/exams/",
    #     views.student_exam_list,
    #     name="student_exam_list"
    # ),

    # path(
    #     "student/exam/<int:exam_id>/",
    #     views.attend_exam,
    #     name="attend_exam"
    # ),

    # path(
    #     "student/result/",
    #     views.result_page,
    #     name="result_page"
    # ),


    
    # =========================================================
    # STUDENT - DASHBOARD & EXAM FLOW
    # =========================================================

    # path("student/exams/", views.student_exam_dashboard, name="student_exam_dashboard"),
    path("student/exam/<int:exam_id>/start/", views.start_weekend_exam, name="start_weekend_exam"),
    path("student/exam/<int:exam_id>/submit/", views.submit_weekend_exam, name="submit_weekend_exam"),
    path("student/result/<int:result_id>/", views.weekend_result_view, name="student_result"),
    path("attempt/<int:attempt_id>/sheet/",views.student_answer_sheet,name="student_answer_sheet"),
    path("student/performance/",views.student_performance,name="student_performance"),
    path("student/timetable/",views.student_timetable,name="student_timetable"),
    path("student/exams/",views.student_exam_dashboard,name="student_exam_dashboard"),

    path(
        "student/knowledge-base/",
        views.student_knowledge_base,
        name="student_knowledge_base"
    ),

    path(
        "student/knowledge/<int:id>/",
        views.student_learning_materials,
        name="student_learning_materials"
    ),


    # =========================================================
    # Chat
    # =========================================================

path("student/chat/<int:tutor_id>/", views.student_open_chat, name="student_chat"),


# =========================================================
# Parent monitoring 
# =========================================================

path("parent/dashboard/", views.parent_dashboard, name="parent_dashboard"),
path("parent/results/", views.parent_results, name="parent_results"),
path("parent/performance/", views.parent_performance, name="parent_performance"),
path("parent/timetable/", views.parent_timetable, name="parent_timetable"),
path("parent/logout/", views.parent_logout, name="parent_logout"),
path("parent-pay-subscription/",views.parent_pay_subscription,name="parent_pay_subscription"),
path('parent/login/', views.parent_login, name='parent_login'),



path(
    "student/performance-graph/",
    views.student_performance_graph,
    name="student_performance_graph"
),

path(
    'subscription/',
    views.subscription_dashboard,
    name='subscription_dashboard'
),

path(
    'pay-subscription/',
    views.pay_subscription,
    name='pay_subscription'
),

path(
    'payment-success/',
    views.payment_success,
    name='payment_success'
),



]