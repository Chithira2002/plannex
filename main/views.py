from django.shortcuts import get_object_or_404, render, redirect
from django.db.models import Q
from django.contrib import messages
from datetime import date, timedelta
from django.utils import timezone
from django.db import transaction
import razorpay

from Plannex import settings
from chat.models import ChatRoom
from tutors.models import Slot, Tutor, WeekendAttempt, WeekendExam, WeekendPerformance, WeekendQuestion, WeekendResult, WeekendTimetable
from tutors.models import (
    KnowledgeBase,
    RecordedClass,
    LearningLink,
    PDFMaterial
)
from .models import (
    Student,
    Parent,
    Message,
    Feedback,
    # Timetable,
    # Performance,
    Goal,
    Module,
    Exam,
    Question,
    StudentAnswer,
    ExamResult,
    Booking,
    # ExamApplication,
    Subject,
    Subscription,
    Topic,
    QuestionBank,
    WeekendAnswerSheet
)



# =========================================================
# HOME
# =========================================================

def index(request):

    return render(request, 'index.html')


# =========================================================
# REGISTER STUDENT
# =========================================================

def register_student(request):

    if request.method == "POST":

        name = request.POST.get('name')
        email = request.POST.get('email')
        phone = request.POST.get('phone')
        dob = request.POST.get('dob')

        student_role = request.POST.get('student_role')

        academic_detail = request.POST.get('academic_detail')

        parent_name = request.POST.get('parent_name')
        parent_phone = request.POST.get('parent_phone')
        parent_email = request.POST.get('parent_email')

        certificate = request.FILES.get('certificate')

        # ---------------- NAME VALIDATION ----------------

        if not name:

            messages.error(request, "Name is required")

            return redirect('register')

        if len(name) < 3:

            messages.error(
                request,
                "Name must contain minimum 3 letters"
            )

            return redirect('register')

        if not name.replace(" ", "").isalpha():

            messages.error(
                request,
                "Name must contain only alphabets"
            )

            return redirect('register')

        # ---------------- EMAIL VALIDATION ----------------

        if not email:

            messages.error(request, "Email is required")

            return redirect('register')

        if '@' not in email or '.' not in email:

            messages.error(request, "Enter valid email")

            return redirect('register')

        # ---------------- PHONE VALIDATION ----------------

        if not phone:

            messages.error(request, "Phone number required")

            return redirect('register')

        if len(phone) != 10 or not phone.isdigit():

            messages.error(
                request,
                "Phone number must contain 10 digits"
            )

            return redirect('register')

        # ---------------- DOB VALIDATION ----------------

        if not dob:

            messages.error(request, "DOB required")

            return redirect('register')

        dob_date = date.fromisoformat(dob)

        today = date.today()

        age = today.year - dob_date.year - (
            (today.month, today.day) <
            (dob_date.month, dob_date.day)
        )

        if age < 5:

            messages.error(request,"Students below 5 years not allowed")

            return redirect('register')

        # ---------------- ROLE VALIDATION ----------------

        if not student_role:

            messages.error(request, "Select role")

            return redirect('register')

        # ---------------- ACADEMIC VALIDATION ----------------

        if not academic_detail:

            messages.error(
                request,
                "Academic detail required"
            )

            return redirect('register')

        # ---------------- MINOR CHECK ----------------

        is_minor = age < 18

        if is_minor:

            if not parent_name:
                print("parent_name =", parent_name)
                messages.error(
                    request,
                    "Parent name required"
                )

                return redirect('register')

            if not parent_phone:

                messages.error(
                    request,
                    "Parent phone required"
                )

                return redirect('register')

            if not parent_email:

                messages.error(
                    request,
                    "Parent email required"
                )

                return redirect('register')

        else:

            parent_name = None
            parent_phone = None
            parent_email = None

        # ---------------- DUPLICATE CHECK ----------------

        if Student.objects.filter(email=email).exists():

            messages.error(
                request,
                "Email already exists"
            )

            return redirect('register')

        if Student.objects.filter(phone=phone).exists():

            messages.error(
                request,
                "Phone already exists"
            )

            return redirect('register')

        # ---------------- CREATE STUDENT ----------------

        student = Student.objects.create(

            name=name,
            email=email,
            phone=phone,
            dob=dob_date,

            training_type=student_role,

            academic_class=academic_detail,

            certificate=certificate,

            parent_name=parent_name,
            parent_phone=parent_phone,
            parent_email=parent_email,

            is_minor=is_minor
        )

        # ---------------- CREATE PARENT ----------------

        if is_minor:

            Parent.objects.create(

                name=parent_name,
                email=parent_email,
                phone=parent_phone,
                student=student
            )

        messages.success(
            request,
            "Registration successful"
        )

        return redirect('login')

    return render(request, 'register.html')



# =========================================================
# LOGIN WITH EMAIL / PHONE + NAME
# =========================================================

def login_student(request):

    if request.method == "POST":

        login_input = request.POST.get("login_input")
        name = request.POST.get("name")

        if not login_input or not name:
            return render(request, "login.html", {
                "error": "Email/Phone and Name required"
            })

        student = Student.objects.filter(
            name=name
        ).filter(
            Q(email=login_input) |
            Q(phone=login_input)
        ).first()

        if not student:
            return render(request, "login.html", {
                "error": "Invalid login"
            })

        request.session["student_id"] = student.id

        messages.success(
            request,
            f"Welcome back, {student.name}!"
        )

        return redirect("success")

    return render(request, "login.html")


# =========================================================
# GOOGLE LOGIN CALLBACK
# =========================================================

def google_success(request):

    if not request.user.is_authenticated:
        return redirect("login")

    email = request.user.email

    if not email:
        messages.error(
            request,
            "Google account does not provide an email address."
        )
        return redirect("login")

    # Check existing student
    student = Student.objects.filter(
        email=email
    ).first()

    # Create student automatically if not found
    if not student:

        student = Student.objects.create(
            name=request.user.first_name
                 or request.user.get_full_name()
                 or email.split("@")[0],

            email=email,

            phone=""
        )

    # Login student
    request.session["student_id"] = student.id

    messages.success(
        request,
        f"Welcome {student.name}!"
    )

    return redirect("success")


# =========================================================
# LOGOUT
# =========================================================

def logout_student(request):

    request.session.flush()

    messages.success(
        request,
        "Logged out successfully."
    )

    return redirect("login")

# =========================================================
# DASHBOARD
# =========================================================

def success(request):

    student_id = request.session.get('student_id')

    if not student_id:

        return redirect('login')

    student = Student.objects.get(id=student_id)

    total_students = Student.objects.count()

    total_tutors = Tutor.objects.count()

    tutors = Tutor.objects.all()
    print("Tutors:", tutors)


    return render(request, 'success.html', {

        'student': student,

        'total_students': total_students,

        'total_tutors': total_tutors,

        'tutors': tutors,
    })


# =========================================================
# PROFILE
# =========================================================

def profile(request):

    student_id = request.session.get('student_id')

    if not student_id:

        return redirect('login')

    student = Student.objects.get(id=student_id)

    return render(request, 'profile.html', {

        'student': student
    })


# =========================================================
# EDIT PROFILE
# =========================================================

def edit_profile(request):

    student_id = request.session.get('student_id')

    if not student_id:

        return redirect('login')

    student = Student.objects.get(id=student_id)

    if request.method == "POST":

        student.name = request.POST.get('name')

        student.email = request.POST.get('email')

        student.phone = request.POST.get('phone')

        student.save()

        messages.success(
            request,
            "Profile updated"
        )

        return redirect('profile')

    return render(request, 'edit_profile.html', {

        'student': student
    })


# =========================================================
# CHAT
# =========================================================

def chat(request):

    return render(request, 'chat.html')


# =========================================================
# FEEDBACK
# =========================================================

def feedback(request):

    student_id = request.session.get('student_id')

    if not student_id:
        return redirect('login')

    student = Student.objects.get(id=student_id)

    if request.method == "POST":

        Feedback.objects.create(
            student=student,
            message=request.POST.get('message'),
            rating=request.POST.get('rating')
        )

        messages.success(
            request,
            "Feedback submitted successfully."
        )

        return redirect('student_feedback_history')

    return render(
        request,
        'feedback.html'
    )

def student_feedback_history(request):

    student_id = request.session.get('student_id')

    if not student_id:
        return redirect('login')

    feedbacks = Feedback.objects.filter(
        student_id=student_id
    ).order_by('-created_at')

    return render(
        request,
        'student_feedback_history.html',
        {'feedbacks': feedbacks}
    )



# =========================================================
# EXAMS VIEW
# =========================================================

# def exams(request):

#     student_id = request.session.get('student_id')

#     if not student_id:
#         return redirect('login')

#     student = Student.objects.get(id=student_id)

#     exams = Exam.objects.filter(
#         academic_class=student.academic_class,
#         status='published'
#     ).order_by('-created_at')

#     return render(request, 'exams.html', {
#         'student': student,
#         'exams': exams
#     })


# # =========================================================
# # EXAM DASHBOARD
# # =========================================================

# def exam_dashboard(request):

#     student_id = request.session.get('student_id')

#     if not student_id:
#         return redirect('login')

#     student = Student.objects.get(id=student_id)

#     # SHOW ONLY SAME CLASS EXAMS
#     available_exams = AvailableExam.objects.filter(
#         academic_class=student.academic_class,
#         status='open'
#     ).order_by('-created_at')

#     return render(request, 'exam_dashboard.html', {

#         'student': student,

#         'available_exams': available_exams
#     })



# # =========================================================
# # ATTEND EXAM
# # =========================================================

# def attend_exam(request, exam_id):

#     student = get_student(request)
#     if not student:
#         return redirect('login')

#     exam = get_object_or_404(
#         Exam,
#         id=exam_id,
#         academic_class=student.academic_class,
#         status='published'
#     )

#     if not exam:
#         messages.error(request, "You cannot access this exam")
#         return redirect('exams')
#     # PREVENT MULTIPLE ATTEMPTS

#     already_attended = ExamResult.objects.filter(

#         student=student,

#         exam=exam

#     ).exists()

#     if already_attended:

#         messages.error(
#             request,
#             "You already attended this exam"
#         )

#         return redirect('my_exam_results')

#     questions = Question.objects.filter(
#         exam=exam
#     )

#     if request.method == "POST":

#         total_marks = 0

#         obtained_marks = 0

#         weak_topics = []

#         strong_topics = []

#         for question in questions:

#             answer = request.POST.get(
#                 f'question_{question.id}'
#             )

#             if not answer:

#                 answer = ""

#             is_correct = False

#             marks = 0

#             # CHECK ANSWER

#             if answer.strip().lower() == question.correct_answer.strip().lower():

#                 is_correct = True

#                 marks = question.marks

#                 obtained_marks += marks

#                 if question.topic:

#                     strong_topics.append(str(question.topic))

#             else:

#                 if question.topic:

#                     weak_topics.append(str(question.topic))

#             total_marks += question.marks

#             # SAVE ANSWER

#             StudentAnswer.objects.create(

#                 student=student,

#                 exam=exam,

#                 question=question,

#                 answer=answer,

#                 is_correct=is_correct,

#                 marks_obtained=marks
#             )

#         # PERCENTAGE

#         percentage = 0

#         if total_marks > 0:

#             percentage = (
#                 obtained_marks / total_marks
#             ) * 100

#         # FEEDBACK

#         feedback = ""

#         if percentage >= 90:

#             feedback = "Excellent Performance"

#         elif percentage >= 75:

#             feedback = "Very Good Performance"

#         elif percentage >= 50:

#             feedback = "Good Try - Need Improvement"

#         else:

#             feedback = "Needs More Practice"

#         # SAVE RESULT

#         ExamResult.objects.create(

#             student=student,

#             exam=exam,

#             total_marks=total_marks,

#             obtained_marks=obtained_marks,

#             percentage=percentage,

#             feedback=feedback
#         )

#         # SAVE PERFORMANCE

#         # Performance.objects.create(

#         #     student=student,

#         #     subject=exam.subject,

#         #     marks=obtained_marks,

#         #     exam_name=exam.exam_name,

#         #     weak_topics=", ".join(set(weak_topics)),

#         #     strong_topics=", ".join(set(strong_topics)),

#         #     improvement_rate=percentage
#         # )

#         messages.success(
#             request,
#             "Exam submitted successfully"
#         )

#         return redirect('my_exam_results')

#     return render(request, 'attend_exam.html', {

#         'student': student,

#         'exam': exam,

#         'questions': questions
#     })


# # =========================================================
# # MY EXAM RESULTS
# # =========================================================

# def my_exam_results(request):

#     student_id = request.session.get('student_id')

#     if not student_id:

#         return redirect('login')

#     student = Student.objects.get(id=student_id)

#     results = ExamResult.objects.filter(

#         student=student

#     ).order_by('-created_at')

#     return render(request, 'my_exam_results.html', {

#         'student': student,

#         'results': results
#     })

# def exam_types(request):

#     student_id = request.session.get('student_id')
#     if not student_id:
#         return redirect('login')

#     return render(request, 'exam_types.html')




# # =========================================================
# # EXAM TYPE PAGE
# # =========================================================

# def exam_type_page(request, exam_type):

#     student_id = request.session.get('student_id')

#     if not student_id:
#         return redirect('login')

#     student = Student.objects.get(id=student_id)

#     exams = AvailableExam.objects.filter(

#         academic_class=student.academic_class,

#         exam_type=exam_type,

#         status='open'

#     ).order_by('-id')

#     return render(request, 'exam_type_page.html', {

#         'student': student,

#         'exams': exams,

#         'exam_type': exam_type
#     })


# def take_available_exam(request, exam_id):

#     student = Student.objects.get(
#         id=request.session['student_id']
#     )

#     exam = get_object_or_404(
#         AvailableExam,
#         id=exam_id,
#         academic_class=student.academic_class,
#         status='open'
#     )

#     attempt, created = AvailableExamAttempt.objects.get_or_create(
#         exam=exam,
#         student=student
#     )

#     questions = exam.questions.all()

#     return render(request, "take_exam.html", {
#         "exam": exam,
#         "attempt": attempt,
#         "questions": questions
#     })


# # =========================================================
# # APPLY EXAM
# # =========================================================

# def apply_exam(request):

#     student_id = request.session.get('student_id')

#     if not student_id:

#         return redirect('login')

#     student = Student.objects.get(id=student_id)

#     tutors = Tutor.objects.all()

#     if request.method == "POST":

#         tutor_id = request.POST.get('tutor')

#         weak_subjects = request.POST.get('weak_subjects')

#         difficulty = request.POST.get('difficulty')

#         notes = request.POST.get('notes')

#         tutor = Tutor.objects.get(id=tutor_id)

    #     ExamApplication.objects.create(

    #         student=student,

    #         tutor=tutor,

    #         academic=student.academic_class,

    #         role=student.training_type,

    #         weak_subjects=weak_subjects,

    #         difficulty=difficulty,

    #         notes=notes
    #     )

    #     messages.success(
    #         request,
    #         "Exam application submitted"
    #     )

    #     return redirect('exam_notifications')

    # return render(request, 'apply_exam.html', {

    #     'student': student,

    #     'tutors': tutors
    # })


# # =========================================================
# # EXAM DETAIL
# # =========================================================

# def exam_detail(request, exam_id):

#     student = get_student(request)
#     if not student:
#         return redirect('login')

#     exam = Exam.objects.filter(
#         id=exam_id,
#         status='published',
#         academic_class=student.academic_class
#     ).first()

#     if not exam:
#         messages.error(request, "Exam not found or not allowed")
#         return redirect('exams')

#     questions = Question.objects.filter(exam=exam)

#     return render(request, 'exam_detail.html', {
#         'student': student,
#         'exam': exam,
#         'questions': questions
#     })



# def exam_page(request, exam_type):

#     student_id = request.session.get('student_id')

#     if not student_id:
#         return redirect('login')

#     student = Student.objects.get(id=student_id)

#     exams = Exam.objects.filter(

#         exam_type=exam_type,

#         academic_class=student.academic_class,

#         role=student.training_type,

#         status='published'

#     ).order_by('-created_at')

#     return render(request, "exam_page.html", {

#         "student": student,

#         "exams": exams,

#         "exam_type": exam_type
#     })

#=====================================================================
#Available exam
#----------------------------------------------------------------------
#======================================================================


# def available_exams(request):

#     student_id = request.session.get('student_id')

#     if not student_id:
#         return redirect('login')

#     student = Student.objects.get(id=student_id)

#     exams = AvailableExam.objects.filter(

#         academic_class=student.academic_class,

#         status='open'

#     ).order_by('-id')

#     return render(request, 'available_exams.html', {

#         'student': student,

#         'available_exams': exams
#     })


# def update_performance(student, subject, percentage):

#     perf, created = Performance.objects.get_or_create(
#         student=student,
#         subject=subject
#     )

#     perf.exams_attended += 1

#     perf.average_score = (
#         (perf.average_score + percentage) / perf.exams_attended
#     )

#     perf.highest_score = max(perf.highest_score, percentage)

#     if percentage < 50:
#         perf.weak_topics = subject

#     perf.save()

# =========================================================
# TUTOR DASHBOARD
# =========================================================

def tutor_dashboard(request):

    tutor_id = request.session.get('tutor_id')

    if not tutor_id:

        return redirect('tutor_login')

    tutor = Tutor.objects.get(id=tutor_id)

    exams = Exam.objects.filter(
        tutor=tutor
    )

    return render(request, 'tutor_dashboard.html', {

        'tutor': tutor,

        'exams': exams
    })


# =========================================================
# SLOT STATUS UPDATE
# =========================================================

def update_slot_status():

    today = date.today()

    Slot.objects.filter(
        date__lt=today
    ).update(status='completed')

    Booking.objects.filter(
        slot__date__lt=today
    ).update(status='completed')


# =========================================================
# AVAILABLE SLOTS
# =========================================================

def available_slots(request):

    update_slot_status()

    student_id = request.session.get('student_id')

    if not student_id:

        return redirect('login')

    student = Student.objects.get(id=student_id)

    slots = Slot.objects.filter(

        role=student.training_type,

        status='available',

        date__gte=date.today()

    ).order_by('date')

    return render(request, 'available_slots.html', {

        'slots': slots
    })


# =========================================================
# BOOK SLOT
# =========================================================

def book_slot(request, slot_id):

    student_id = request.session.get('student_id')

    if not student_id:

        return redirect('login')

    student = Student.objects.get(id=student_id)

    slot = Slot.objects.get(id=slot_id)

    already_booked = Booking.objects.filter(

        student=student,

        slot=slot

    ).exists()

    if already_booked:

        messages.error(
            request,
            "Already booked"
        )

        return redirect('available_slots')

    Booking.objects.create(

        student=student,

        slot=slot,

        status='pending'
    )

    slot.status = 'pending'

    slot.save()

    messages.success(
        request,
        "Booking successful"
    )

    return redirect('my_bookings')


# =========================================================
# MY BOOKINGS
# =========================================================

def my_bookings(request):

    student_id = request.session.get('student_id')

    if not student_id:

        return redirect('login')

    student = Student.objects.get(id=student_id)

    bookings = Booking.objects.filter(
        student=student
    ).order_by('-booked_at')

    return render(request, 'my_bookings.html', {

        'bookings': bookings
    })


# =========================================================
# CANCEL BOOKING
# =========================================================

def cancel_booking(request, booking_id):

    booking = Booking.objects.get(id=booking_id)

    booking.status = 'cancelled'

    booking.save()

    slot = booking.slot

    slot.status = 'available'

    slot.save()

    messages.success(
        request,
        "Booking cancelled"
    )

    return redirect('my_bookings')


# =========================================================
# LOGOUT
# =========================================================

def logout_student(request):

    if 'student_id' in request.session:

        del request.session['student_id']

    messages.success(
        request,
        "Logged out successfully"
    )

    return redirect('login')


# =========================================================
# SEARCH RESOURCES
# =========================================================

# def search_resources(request):

#     query = request.GET.get('q')

#     resources = Resource.objects.all()

#     if query:

#         resources = resources.filter(

#             Q(title__icontains=query) |
#             Q(subject__icontains=query)

#         )

#     return render(request, 'search_resources.html', {

#         'query': query,

#         'resources': resources
#     })


# # =========================================================
# # GOALS
# # =========================================================

# def goals(request):

#     student_id = request.session.get('student_id')

#     if not student_id:

#         return redirect('login')

#     student = Student.objects.get(id=student_id)

#     goals = Goal.objects.filter(
#         student=student
#     ).order_by('-id')

#     return render(request, 'goals.html', {

#         'student': student,

#         'goals': goals
#     })


# # =========================================================
# # ADD GOAL
# # =========================================================

# def add_goal(request):

#     student_id = request.session.get('student_id')

#     if not student_id:

#         return redirect('login')

#     student = Student.objects.get(id=student_id)

#     if request.method == "POST":

#         title = request.POST.get('title')

#         target_date = request.POST.get('target_date')

#         status = request.POST.get('status')

#         Goal.objects.create(

#             student=student,

#             title=title,

#             target_date=target_date,

#             status=status
#         )

#         messages.success(
#             request,
#             "Goal added successfully"
#         )

#         return redirect('goals')

#     return render(request, 'add_goal.html', {

#         'student': student
#     })


# # =========================================================
# # DELETE GOAL
# # =========================================================

# def delete_goal(request, goal_id):

#     student_id = request.session.get('student_id')

#     if not student_id:

#         return redirect('login')

#     try:

#         goal = Goal.objects.get(id=goal_id)

#         goal.delete()

#         messages.success(
#             request,
#             "Goal deleted successfully"
#         )

#     except Goal.DoesNotExist:

#         messages.error(
#             request,
#             "Goal not found"
#         )

#     return redirect('goals')


# =========================================================
# STUDENT CHAT MESSAGE
# =========================================================

# def send_message(request):

#     student_id = request.session.get('student_id')

#     if not student_id:

#         return redirect('login')

#     student = Student.objects.get(id=student_id)

#     tutors = Tutor.objects.all()

#     if request.method == "POST":

#         tutor_id = request.POST.get('tutor')

#         content = request.POST.get('content')

#         tutor = Tutor.objects.get(id=tutor_id)

#         Message.objects.create(

#             student=student,

#             tutor=tutor,

#             content=content
#         )

#         messages.success(
#             request,
#             "Message sent successfully"
#         )

#         return redirect('chat')

#     return render(request, 'send_message.html', {

#         'student': student,

#         'tutors': tutors
#     })


# =========================================================
# VIEW CHAT MESSAGES
# =========================================================

# def view_messages(request):

#     student_id = request.session.get('student_id')

#     if not student_id:

#         return redirect('login')

#     student = Student.objects.get(id=student_id)

#     messages_list = Message.objects.filter(
#         student=student
#     ).order_by('-created_at')

#     return render(request, 'view_messages.html', {

#         'student': student,

#         'messages_list': messages_list
#     })


# # =========================================================
# # STUDENT TIMETABLE VIEW
# # =========================================================

# def student_timetable(request):

#     student_id = request.session.get('student_id')

#     if not student_id:

#         return redirect('login')

#     student = Student.objects.get(id=student_id)

#     timetables = Timetable.objects.filter(
#         student=student
#     ).order_by('date')

#     return render(request, 'student_timetable.html', {

#         'student': student,

#         'timetables': timetables
#     })


# =========================================================
# EXAM LEADERBOARD
# =========================================================

# def leaderboard(request):

#     results = ExamResult.objects.all().order_by(
#         '-percentage'
#     )[:10]

#     return render(request, 'leaderboard.html', {

#         'results': results
#     })


# =========================================================
# STUDENT CERTIFICATE VIEW
# =========================================================

# def certificates(request):

#     student_id = request.session.get('student_id')

#     if not student_id:

#         return redirect('login')

#     student = Student.objects.get(id=student_id)

#     performances = Performance.objects.filter(
#         student=student,
#         marks__gte=80
#     )

#     return render(request, 'certificates.html', {

#         'student': student,

#         'performances': performances
#     })

# =========================================================
# EXAM HISTORY
# =========================================================

# def exam_history(request):

#     student_id = request.session.get('student_id')

#     if not student_id:

#         return redirect('login')

#     student = Student.objects.get(id=student_id)

#     results = ExamResult.objects.filter(
#         student=student
#     ).order_by('-created_at')

#     return render(request, 'exam_history.html', {

#         'student': student,

#         'results': results
#     })


# # =========================================================
# # VIEW EXAM RESULT DETAIL
# # =========================================================

# def result_detail(request, result_id):

#     student_id = request.session.get('student_id')

#     if not student_id:

#         return redirect('login')

#     student = Student.objects.get(id=student_id)

#     try:

#         result = ExamResult.objects.get(

#             id=result_id,

#             student=student
#         )

#     except ExamResult.DoesNotExist:

#         messages.error(
#             request,
#             "Result not found"
#         )

#         return redirect('my_exam_results')

#     answers = StudentAnswer.objects.filter(
#         student=student,
#         exam=result.exam
#     )

#     return render(request, 'result_detail.html', {

#         'student': student,

#         'result': result,

#         'answers': answers
#     })


# =========================================================
# UPCOMING EXAMS
# =========================================================

# def upcoming_exams(request):

#     student_id = request.session.get('student_id')

#     if not student_id:

#         return redirect('login')

#     student = Student.objects.get(id=student_id)

#     today = timezone.now().date()

#     exams = Exam.objects.filter(

#         academic_class=student.academic_class,

#         exam_date__gte=today,

#         status='published'

#     ).order_by('exam_date')

#     return render(request, 'upcoming_exams.html', {

#         'student': student,

#         'exams': exams
#     })


# =========================================================
# COMPLETED EXAMS
# =========================================================

# def completed_exams(request):

#     student_id = request.session.get('student_id')

#     if not student_id:

#         return redirect('login')

#     student = Student.objects.get(id=student_id)

#     today = timezone.now().date()

#     exams = Exam.objects.filter(

#         academic_class=student.academic_class,

#         exam_date__lt=today

#     ).order_by('-exam_date')

#     return render(request, 'completed_exams.html', {

#         'student': student,

#         'exams': exams
#     })


# =========================================================
# EXAM ANALYTICS
# =========================================================

# def exam_analytics(request):

#     student_id = request.session.get('student_id')

#     if not student_id:

#         return redirect('login')

#     student = Student.objects.get(id=student_id)

#     results = ExamResult.objects.filter(
#         student=student
#     )

#     total_exams = results.count()

#     average_percentage = 0

#     highest_score = 0

#     lowest_score = 0

#     if total_exams > 0:

#         percentages = [
#             result.percentage for result in results
#         ]

#         average_percentage = (
#             sum(percentages) / total_exams
#         )

#         highest_score = max(percentages)

#         lowest_score = min(percentages)

#     return render(request, 'exam_analytics.html', {

#         'student': student,

#         'results': results,

#         'total_exams': total_exams,

#         'average_percentage': average_percentage,

#         'highest_score': highest_score,

#         'lowest_score': lowest_score
#     })


# # =========================================================
# # STUDENT NOTIFICATIONS
# # =========================================================

# def notifications(request):

#     student_id = request.session.get('student_id')

#     if not student_id:

#         return redirect('login')

#     student = Student.objects.get(id=student_id)

#     upcoming_exam_count = Exam.objects.filter(

#         academic_class=student.academic_class,

#         status='published'

#     ).count()

#     booking_count = Booking.objects.filter(
#         student=student
#     ).count()

#     return render(request, 'notifications.html', {

#         'student': student,

#         'upcoming_exam_count': upcoming_exam_count,

#         'booking_count': booking_count
#     })


# =========================================================
# DELETE ACCOUNT
# =========================================================

def delete_account(request):

    student_id = request.session.get('student_id')

    if not student_id:

        return redirect('login')

    try:

        student = Student.objects.get(id=student_id)

        student.delete()

        request.session.flush()

        messages.success(
            request,
            "Account deleted successfully"
        )

    except Student.DoesNotExist:

        messages.error(
            request,
            "Student not found"
        )

    return redirect('register')


# =========================================================
# SUBJECTS
# =========================================================

# def subjects(request):

#     student_id = request.session.get('student_id')

#     if not student_id:

#         return redirect('login')

#     student = Student.objects.get(id=student_id)

#     subjects = Subject.objects.all().order_by('name')

#     return render(request, 'subjects.html', {

#         'student': student,

#         'subjects': subjects
#     })


# =========================================================
# TOPICS
# =========================================================

# def topics(request, subject_id):

#     student_id = request.session.get('student_id')

#     if not student_id:

#         return redirect('login')

#     student = Student.objects.get(id=student_id)

#     try:

#         subject = Subject.objects.get(id=subject_id)

#     except Subject.DoesNotExist:

#         messages.error(
#             request,
#             "Subject not found"
#         )

#         return redirect('subjects')

#     topics = Topic.objects.filter(
#         subject=subject
#     ).order_by('name')

#     return render(request, 'topics.html', {

#         'student': student,

#         'subject': subject,

#         'topics': topics
#     })


# =========================================================
# QUESTION BANK
# =========================================================

# def question_bank(request, topic_id):

#     student_id = request.session.get('student_id')

#     if not student_id:

#         return redirect('login')

#     student = Student.objects.get(id=student_id)

#     try:

#         topic = Topic.objects.get(id=topic_id)

#     except Topic.DoesNotExist:

#         messages.error(
#             request,
#             "Topic not found"
#         )

#         return redirect('subjects')

#     questions = QuestionBank.objects.filter(
#         topic=topic
#     )

#     return render(request, 'question_bank.html', {

#         'student': student,

#         'topic': topic,

#         'questions': questions
#     })


# =========================================================
# PRACTICE TEST
# =========================================================

# def practice_test(request, topic_id):

#     student_id = request.session.get('student_id')

#     if not student_id:

#         return redirect('login')

#     student = Student.objects.get(id=student_id)

#     try:

#         topic = Topic.objects.get(id=topic_id)

#     except Topic.DoesNotExist:

#         messages.error(
#             request,
#             "Topic not found"
#         )

#         return redirect('subjects')

#     questions = QuestionBank.objects.filter(
#         topic=topic
#     )[:10]

#     score = None

#     total = questions.count()

#     if request.method == "POST":

#         score = 0

#         for question in questions:

#             answer = request.POST.get(
#                 f'question_{question.id}'
#             )

#             if answer:

#                 if answer.strip().lower() == question.correct_answer.strip().lower():

#                     score += 1

#         messages.success(
#             request,
#             "Practice test completed"
#         )

#     return render(request, 'practice_test.html', {

#         'student': student,

#         'topic': topic,

#         'questions': questions,

#         'score': score,

#         'total': total
#     })


# =========================================================
# STUDENT PROGRESS
# =========================================================

# def student_progress(request):

#     student_id = request.session.get('student_id')

#     if not student_id:

#         return redirect('login')

#     student = Student.objects.get(id=student_id)

#     performances = Performance.objects.filter(
#         student=student
#     ).order_by('-id')

#     total_exams = ExamResult.objects.filter(
#         student=student
#     ).count()

#     total_bookings = Booking.objects.filter(
#         student=student
#     ).count()

#     return render(request, 'student_progress.html', {

#         'student': student,

#         'performances': performances,

#         'total_exams': total_exams,

#         'total_bookings': total_bookings
#     })


# =========================================================
# STUDENT SETTINGS
# =========================================================

# def settings(request):

#     student_id = request.session.get('student_id')

#     if not student_id:

#         return redirect('login')

#     student = Student.objects.get(id=student_id)

#     return render(request, 'settings.html', {

#         'student': student
#     })


# =========================================================
# CHANGE PASSWORD
# =========================================================

def change_password(request):

    student_id = request.session.get('student_id')

    if not student_id:

        return redirect('login')

    if request.method == "POST":

        old_password = request.POST.get('old_password')

        new_password = request.POST.get('new_password')

        confirm_password = request.POST.get('confirm_password')

        if new_password != confirm_password:

            messages.error(
                request,
                "Passwords do not match"
            )

            return redirect('change_password')

        messages.success(
            request,
            "Password updated successfully"
        )

        return redirect('settings')

    return render(request, 'change_password.html')


# =========================================================
# STUDENT HELP CENTER
# =========================================================

# def help_center(request):

#     student_id = request.session.get('student_id')

#     if not student_id:

#         return redirect('login')

#     student = Student.objects.get(id=student_id)

#     return render(request, 'help_center.html', {

#         'student': student
#     })


# =========================================================
# CONTACT SUPPORT
# =========================================================

# def contact_support(request):

#     student_id = request.session.get('student_id')

#     if not student_id:

#         return redirect('login')

#     student = Student.objects.get(id=student_id)

#     if request.method == "POST":

#         subject = request.POST.get('subject')

#         message = request.POST.get('message')

#         Message.objects.create(

#             student=student,

#             content=f"{subject} - {message}"
#         )

#         messages.success(
#             request,
#             "Support request submitted"
#         )

#         return redirect('help_center')

#     return render(request, 'contact_support.html', {

#         'student': student
#     })


# =========================================================
# STUDENT ATTENDANCE
# =========================================================

# def attendance(request):

#     student_id = request.session.get('student_id')

#     if not student_id:

#         return redirect('login')

#     student = Student.objects.get(id=student_id)

#     bookings = Booking.objects.filter(
#         student=student
#     ).order_by('-booked_at')

#     total_sessions = bookings.count()

#     completed_sessions = bookings.filter(
#         status='completed'
#     ).count()

#     pending_sessions = bookings.filter(
#         status='pending'
#     ).count()

#     cancelled_sessions = bookings.filter(
#         status='cancelled'
#     ).count()

#     return render(request, 'attendance.html', {

#         'student': student,

#         'bookings': bookings,

#         'total_sessions': total_sessions,

#         'completed_sessions': completed_sessions,

#         'pending_sessions': pending_sessions,

#         'cancelled_sessions': cancelled_sessions
#     })


# =========================================================
# STUDENT REPORT
# =========================================================

# def student_report(request):

#     student_id = request.session.get('student_id')

#     if not student_id:

#         return redirect('login')

#     student = Student.objects.get(id=student_id)

#     performances = Performance.objects.filter(
#         student=student
#     )

#     exam_results = ExamResult.objects.filter(
#         student=student
#     )

#     bookings = Booking.objects.filter(
#         student=student
#     )

#     return render(request, 'student_report.html', {

#         'student': student,

#         'performances': performances,

#         'exam_results': exam_results,

#         'bookings': bookings
#     })


# =========================================================
# DOWNLOAD REPORT
# =========================================================

# def download_report(request):

#     student_id = request.session.get('student_id')

#     if not student_id:

#         return redirect('login')

#     messages.success(
#         request,
#         "Report downloaded successfully"
#     )

#     return redirect('student_report')


# =========================================================
# STUDENT DASHBOARD ANALYTICS
# =========================================================

# def dashboard_analytics(request):

#     student_id = request.session.get('student_id')

#     if not student_id:

#         return redirect('login')

#     student = Student.objects.get(id=student_id)

#     total_exams = ExamResult.objects.filter(
#         student=student
#     ).count()

#     total_resources = Resource.objects.count()

#     total_bookings = Booking.objects.filter(
#         student=student
#     ).count()

#     average_score = 0

#     results = ExamResult.objects.filter(
#         student=student
#     )

#     if results.exists():

#         total_percentage = 0

#         for result in results:

#             total_percentage += result.percentage

#         average_score = total_percentage / results.count()

#     return render(request, 'dashboard_analytics.html', {

#         'student': student,

#         'total_exams': total_exams,

#         'total_resources': total_resources,

#         'total_bookings': total_bookings,

#         'average_score': average_score
#     })


# =========================================================
# ABOUT PAGE
# =========================================================

def about(request):

    return render(request, 'about.html')


# =========================================================
# CONTACT PAGE
# =========================================================

def contact(request):

    return render(request, 'contact.html')


# =========================================================
# STUDENT MODEL QUESTION PAPERS
# =========================================================

# def student_model_papers(request):

#     student_id = request.session.get('student_id')

#     if not student_id:
#         return redirect('student_login')

#     student = Student.objects.get(id=student_id)

#     # SHOW ONLY STUDENT CLASS EXAMS

#     papers = Exam.objects.filter(

#         academic_class=student.academic_class

#     ).order_by('-id')

#     return render(

#         request,

#         'student_model_papers.html',

#         {
#             'student': student,
#             'papers': papers
#         }
#     )


# =========================================================
# TUTOR DASHBOARD
# =========================================================

def tutor_dashboard(request):

    tutor_id = request.session.get('tutor_id')

    if not tutor_id:

        return redirect('tutor_login')

    tutor = Tutor.objects.get(id=tutor_id)

    exams = WeekendExam.objects.filter(
        tutor=tutor
    )

    return render(request, 'tutor_dashboard.html', {

        'tutor': tutor,

        'exams': exams
    })


# =========================================================
# SLOT STATUS UPDATE
# =========================================================

def update_slot_status():

    today = date.today()

    Slot.objects.filter(
        date__lt=today
    ).update(status='completed')

    Booking.objects.filter(
        slot__date__lt=today
    ).update(status='completed')


# =========================================================
# AVAILABLE SLOTS
# =========================================================

def available_slots(request):

    update_slot_status()

    student_id = request.session.get('student_id')

    if not student_id:

        return redirect('login')

    student = Student.objects.get(id=student_id)

    slots = Slot.objects.filter(

        role=student.training_type,

        status='available',

        date__gte=date.today()

    ).order_by('date')

    return render(request, 'available_slots.html', {

        'slots': slots
    })


# =========================================================
# BOOK SLOT
# =========================================================

def book_slot(request, slot_id):

    student_id = request.session.get('student_id')

    if not student_id:

        return redirect('login')

    student = Student.objects.get(id=student_id)

    slot = Slot.objects.get(id=slot_id)

    already_booked = Booking.objects.filter(

        student=student,

        slot=slot

    ).exists()

    if already_booked:

        messages.error(
            request,
            "Already booked"
        )

        return redirect('available_slots')

    Booking.objects.create(

        student=student,

        slot=slot,

        status='pending'
    )

    slot.status = 'pending'

    slot.save()

    messages.success(
        request,
        "Booking successful"
    )

    return redirect('my_bookings')


# =========================================================
# MY BOOKINGS
# =========================================================

def my_bookings(request):

    student_id = request.session.get('student_id')

    if not student_id:

        return redirect('login')

    student = Student.objects.get(id=student_id)

    bookings = Booking.objects.filter(
        student=student
    ).order_by('-booked_at')

    return render(request, 'my_bookings.html', {

        'bookings': bookings
    })


# =========================================================
# CANCEL BOOKING
# =========================================================

def cancel_booking(request, booking_id):

    booking = Booking.objects.get(id=booking_id)

    booking.status = 'cancelled'

    booking.save()

    slot = booking.slot

    slot.status = 'available'

    slot.save()

    messages.success(
        request,
        "Booking cancelled"
    )

    return redirect('my_bookings')


# =========================================================
# LOGOUT
# =========================================================

def logout_student(request):

    if 'student_id' in request.session:

        del request.session['student_id']

    messages.success(
        request,
        "Logged out successfully"
    )

    return redirect('login')


# =========================================================
# SEARCH RESOURCES
# # =========================================================

# def search_resources(request):

#     query = request.GET.get('q')

#     resources = Resource.objects.all()

#     if query:

#         resources = resources.filter(

#             Q(title__icontains=query) |
#             Q(subject__icontains=query)

#         )

#     return render(request, 'search_resources.html', {

#         'query': query,

#         'resources': resources
#     })


# # =========================================================
# # GOALS
# # =========================================================

# def goals(request):

#     student_id = request.session.get('student_id')

#     if not student_id:

#         return redirect('login')

#     student = Student.objects.get(id=student_id)

#     goals = Goal.objects.filter(
#         student=student
#     ).order_by('-id')

#     return render(request, 'goals.html', {

#         'student': student,

#         'goals': goals
#     })


# # =========================================================
# # ADD GOAL
# # =========================================================

# def add_goal(request):

#     student_id = request.session.get('student_id')

#     if not student_id:

#         return redirect('login')

#     student = Student.objects.get(id=student_id)

#     if request.method == "POST":

#         title = request.POST.get('title')

#         target_date = request.POST.get('target_date')

#         status = request.POST.get('status')

#         Goal.objects.create(

#             student=student,

#             title=title,

#             target_date=target_date,

#             status=status
#         )

#         messages.success(
#             request,
#             "Goal added successfully"
#         )

#         return redirect('goals')

#     return render(request, 'add_goal.html', {

#         'student': student
#     })


# # =========================================================
# # DELETE GOAL
# # =========================================================

# def delete_goal(request, goal_id):

#     student_id = request.session.get('student_id')

#     if not student_id:

#         return redirect('login')

#     try:

#         goal = Goal.objects.get(id=goal_id)

#         goal.delete()

#         messages.success(
#             request,
#             "Goal deleted successfully"
#         )

#     except Goal.DoesNotExist:

#         messages.error(
#             request,
#             "Goal not found"
#         )

#     return redirect('goals')


# # =========================================================
# # STUDENT CHAT MESSAGE
# # =========================================================

# def send_message(request):

#     student_id = request.session.get('student_id')

#     if not student_id:

#         return redirect('login')

#     student = Student.objects.get(id=student_id)

#     tutors = Tutor.objects.all()

#     if request.method == "POST":

#         tutor_id = request.POST.get('tutor')

#         content = request.POST.get('content')

#         tutor = Tutor.objects.get(id=tutor_id)

#         Message.objects.create(

#             student=student,

#             tutor=tutor,

#             content=content
#         )

#         messages.success(
#             request,
#             "Message sent successfully"
#         )

#         return redirect('chat')

#     return render(request, 'send_message.html', {

#         'student': student,

#         'tutors': tutors
#     })


# # =========================================================
# # VIEW CHAT MESSAGES
# # =========================================================

# def view_messages(request):

#     student_id = request.session.get('student_id')

#     if not student_id:

#         return redirect('login')

#     student = Student.objects.get(id=student_id)

#     messages_list = Message.objects.filter(
#         student=student
#     ).order_by('-created_at')

#     return render(request, 'view_messages.html', {

#         'student': student,

#         'messages_list': messages_list
#     })


# # =========================================================
# # STUDENT TIMETABLE VIEW
# # =========================================================

# def student_timetable(request):

#     student_id = request.session.get('student_id')

#     if not student_id:

#         return redirect('login')

#     student = Student.objects.get(id=student_id)

#     timetables = Timetable.objects.filter(
#         student=student
#     ).order_by('date')

#     return render(request, 'student_timetable.html', {

#         'student': student,

#         'timetables': timetables
#     })


# =========================================================
# EXAM LEADERBOARD
# =========================================================

# def leaderboard(request):

#     results = ExamResult.objects.all().order_by(
#         '-percentage'
#     )[:10]

#     return render(request, 'leaderboard.html', {

#         'results': results
#     })


# =========================================================
# STUDENT CERTIFICATE VIEW
# =========================================================

# def certificates(request):

#     student_id = request.session.get('student_id')

#     if not student_id:

#         return redirect('login')

#     student = Student.objects.get(id=student_id)

#     performances = Performance.objects.filter(
#         student=student,
#         marks__gte=80
#     )

#     return render(request, 'certificates.html', {

#         'student': student,

#         'performances': performances
#     })

# # =========================================================
# # EXAM HISTORY
# # =========================================================

# def exam_history(request):

#     student_id = request.session.get('student_id')

#     if not student_id:

#         return redirect('login')

#     student = Student.objects.get(id=student_id)

#     results = ExamResult.objects.filter(
#         student=student
#     ).order_by('-created_at')

#     return render(request, 'exam_history.html', {

#         'student': student,

#         'results': results
#     })


# # =========================================================
# # VIEW EXAM RESULT DETAIL
# # =========================================================

# def result_detail(request, result_id):

#     student_id = request.session.get('student_id')

#     if not student_id:

#         return redirect('login')

#     student = Student.objects.get(id=student_id)

#     try:

#         result = ExamResult.objects.get(

#             id=result_id,

#             student=student
#         )

#     except ExamResult.DoesNotExist:

#         messages.error(
#             request,
#             "Result not found"
#         )

#         return redirect('my_exam_results')

#     answers = StudentAnswer.objects.filter(
#         student=student,
#         exam=result.exam
#     )

#     return render(request, 'result_detail.html', {

#         'student': student,

#         'result': result,

#         'answers': answers
#     })


# # =========================================================
# # UPCOMING EXAMS
# # =========================================================

# def upcoming_exams(request):

#     student_id = request.session.get('student_id')

#     if not student_id:

#         return redirect('login')

#     student = Student.objects.get(id=student_id)

#     today = timezone.now().date()

#     exams = Exam.objects.filter(

#         academic_class=student.academic_class,

#         exam_date__gte=today,

#         status='published'

#     ).order_by('exam_date')

#     return render(request, 'upcoming_exams.html', {

#         'student': student,

#         'exams': exams
#     })


# # =========================================================
# # COMPLETED EXAMS
# # =========================================================

# def completed_exams(request):

#     student_id = request.session.get('student_id')

#     if not student_id:

#         return redirect('login')

#     student = Student.objects.get(id=student_id)

#     today = timezone.now().date()

#     exams = Exam.objects.filter(

#         academic_class=student.academic_class,

#         exam_date__lt=today

#     ).order_by('-exam_date')

#     return render(request, 'completed_exams.html', {

#         'student': student,

#         'exams': exams
#     })


# # =========================================================
# # EXAM ANALYTICS
# # =========================================================

# def exam_analytics(request):

#     student_id = request.session.get('student_id')

#     if not student_id:

#         return redirect('login')

#     student = Student.objects.get(id=student_id)

#     results = ExamResult.objects.filter(
#         student=student
#     )

#     total_exams = results.count()

#     average_percentage = 0

#     highest_score = 0

#     lowest_score = 0

#     if total_exams > 0:

#         percentages = [
#             result.percentage for result in results
#         ]

#         average_percentage = (
#             sum(percentages) / total_exams
#         )

#         highest_score = max(percentages)

#         lowest_score = min(percentages)

#     return render(request, 'exam_analytics.html', {

#         'student': student,

#         'results': results,

#         'total_exams': total_exams,

#         'average_percentage': average_percentage,

#         'highest_score': highest_score,

#         'lowest_score': lowest_score
#     })


# =========================================================
# STUDENT NOTIFICATIONS
# =========================================================

def notifications(request):

    student_id = request.session.get('student_id')

    if not student_id:

        return redirect('login')

    student = Student.objects.get(id=student_id)

    upcoming_exam_count = Exam.objects.filter(

        academic_class=student.academic_class,

        status='published'

    ).count()

    booking_count = Booking.objects.filter(
        student=student
    ).count()

    return render(request, 'notifications.html', {

        'student': student,

        'upcoming_exam_count': upcoming_exam_count,

        'booking_count': booking_count
    })


# # =========================================================
# # DELETE ACCOUNT
# # =========================================================

# def delete_account(request):

#     student_id = request.session.get('student_id')

#     if not student_id:

#         return redirect('login')

#     try:

#         student = Student.objects.get(id=student_id)

#         student.delete()

#         request.session.flush()

#         messages.success(
#             request,
#             "Account deleted successfully"
#         )

#     except Student.DoesNotExist:

#         messages.error(
#             request,
#             "Student not found"
#         )

#     return redirect('register')


# # =========================================================
# # SUBJECTS
# # =========================================================

# def subjects(request):

#     student_id = request.session.get('student_id')

#     if not student_id:

#         return redirect('login')

#     student = Student.objects.get(id=student_id)

#     subjects = Subject.objects.all().order_by('name')

#     return render(request, 'subjects.html', {

#         'student': student,

#         'subjects': subjects
#     })


# # =========================================================
# # TOPICS
# # =========================================================

# def topics(request, subject_id):

#     student_id = request.session.get('student_id')

#     if not student_id:

#         return redirect('login')

#     student = Student.objects.get(id=student_id)

#     try:

#         subject = Subject.objects.get(id=subject_id)

#     except Subject.DoesNotExist:

#         messages.error(
#             request,
#             "Subject not found"
#         )

#         return redirect('subjects')

#     topics = Topic.objects.filter(
#         subject=subject
#     ).order_by('name')

#     return render(request, 'topics.html', {

#         'student': student,

#         'subject': subject,

#         'topics': topics
#     })


# # =========================================================
# # QUESTION BANK
# # =========================================================

# def question_bank(request, topic_id):

#     student_id = request.session.get('student_id')

#     if not student_id:

#         return redirect('login')

#     student = Student.objects.get(id=student_id)

#     try:

#         topic = Topic.objects.get(id=topic_id)

#     except Topic.DoesNotExist:

#         messages.error(
#             request,
#             "Topic not found"
#         )

#         return redirect('subjects')

#     questions = QuestionBank.objects.filter(
#         topic=topic
#     )

#     return render(request, 'question_bank.html', {

#         'student': student,

#         'topic': topic,

#         'questions': questions
#     })


# # =========================================================
# # PRACTICE TEST
# # =========================================================

# def practice_test(request, topic_id):

#     student_id = request.session.get('student_id')

#     if not student_id:

#         return redirect('login')

#     student = Student.objects.get(id=student_id)

#     try:

#         topic = Topic.objects.get(id=topic_id)

#     except Topic.DoesNotExist:

#         messages.error(
#             request,
#             "Topic not found"
#         )

#         return redirect('subjects')

#     questions = QuestionBank.objects.filter(
#         topic=topic
#     )[:10]

#     score = None

#     total = questions.count()

#     if request.method == "POST":

#         score = 0

#         for question in questions:

#             answer = request.POST.get(
#                 f'question_{question.id}'
#             )

#             if answer:

#                 if answer.strip().lower() == question.correct_answer.strip().lower():

#                     score += 1

#         messages.success(
#             request,
#             "Practice test completed"
#         )

#     return render(request, 'practice_test.html', {

#         'student': student,

#         'topic': topic,

#         'questions': questions,

#         'score': score,

#         'total': total
#     })


# =========================================================
# STUDENT PROGRESS
# =========================================================

# def student_progress(request):

#     student_id = request.session.get('student_id')

#     if not student_id:

#         return redirect('login')

#     student = Student.objects.get(id=student_id)

#     performances = Performance.objects.filter(
#         student=student
#     ).order_by('-id')

#     total_exams = ExamResult.objects.filter(
#         student=student
#     ).count()

#     total_bookings = Booking.objects.filter(
#         student=student
#     ).count()

#     return render(request, 'student_progress.html', {

#         'student': student,

#         'performances': performances,

#         'total_exams': total_exams,

#         'total_bookings': total_bookings
#     })


# # =========================================================
# # STUDENT SETTINGS
# # =========================================================

# def settings(request):

#     student_id = request.session.get('student_id')

#     if not student_id:

#         return redirect('login')

#     student = Student.objects.get(id=student_id)

#     return render(request, 'settings.html', {

#         'student': student
#     })


# # =========================================================
# # CHANGE PASSWORD
# # =========================================================

# def change_password(request):

#     student_id = request.session.get('student_id')

#     if not student_id:

#         return redirect('login')

#     if request.method == "POST":

#         old_password = request.POST.get('old_password')

#         new_password = request.POST.get('new_password')

#         confirm_password = request.POST.get('confirm_password')

#         if new_password != confirm_password:

#             messages.error(
#                 request,
#                 "Passwords do not match"
#             )

#             return redirect('change_password')

#         messages.success(
#             request,
#             "Password updated successfully"
#         )

#         return redirect('settings')

#     return render(request, 'change_password.html')


# # =========================================================
# # STUDENT HELP CENTER
# # =========================================================

# def help_center(request):

#     student_id = request.session.get('student_id')

#     if not student_id:

#         return redirect('login')

#     student = Student.objects.get(id=student_id)

#     return render(request, 'help_center.html', {

#         'student': student
#     })


# # =========================================================
# # CONTACT SUPPORT
# # =========================================================

# def contact_support(request):

#     student_id = request.session.get('student_id')

#     if not student_id:

#         return redirect('login')

#     student = Student.objects.get(id=student_id)

#     if request.method == "POST":

#         subject = request.POST.get('subject')

#         message = request.POST.get('message')

#         Message.objects.create(

#             student=student,

#             content=f"{subject} - {message}"
#         )

#         messages.success(
#             request,
#             "Support request submitted"
#         )

#         return redirect('help_center')

#     return render(request, 'contact_support.html', {

#         'student': student
#     })


# # =========================================================
# # STUDENT ATTENDANCE
# # =========================================================

# def attendance(request):

#     student_id = request.session.get('student_id')

#     if not student_id:

#         return redirect('login')

#     student = Student.objects.get(id=student_id)

#     bookings = Booking.objects.filter(
#         student=student
#     ).order_by('-booked_at')

#     total_sessions = bookings.count()

#     completed_sessions = bookings.filter(
#         status='completed'
#     ).count()

#     pending_sessions = bookings.filter(
#         status='pending'
#     ).count()

#     cancelled_sessions = bookings.filter(
#         status='cancelled'
#     ).count()

#     return render(request, 'attendance.html', {

#         'student': student,

#         'bookings': bookings,

#         'total_sessions': total_sessions,

#         'completed_sessions': completed_sessions,

#         'pending_sessions': pending_sessions,

#         'cancelled_sessions': cancelled_sessions
#     })


# =========================================================
# STUDENT REPORT
# =========================================================

# def student_report(request):

#     student_id = request.session.get('student_id')

#     if not student_id:

#         return redirect('login')

#     student = Student.objects.get(id=student_id)

#     performances = Performance.objects.filter(
#         student=student
#     )

#     exam_results = ExamResult.objects.filter(
#         student=student
#     )

#     bookings = Booking.objects.filter(
#         student=student
#     )

#     return render(request, 'student_report.html', {

#         'student': student,

#         'performances': performances,

#         'exam_results': exam_results,

#         'bookings': bookings
#     })


# # =========================================================
# # DOWNLOAD REPORT
# # =========================================================

# def download_report(request):

#     student_id = request.session.get('student_id')

#     if not student_id:

#         return redirect('login')

#     messages.success(
#         request,
#         "Report downloaded successfully"
#     )

#     return redirect('student_report')


# # =========================================================
# # STUDENT DASHBOARD ANALYTICS
# # =========================================================

# def dashboard_analytics(request):

#     student_id = request.session.get('student_id')

#     if not student_id:

#         return redirect('login')

#     student = Student.objects.get(id=student_id)

#     total_exams = ExamResult.objects.filter(
#         student=student
#     ).count()

#     total_resources = Resource.objects.count()

#     total_bookings = Booking.objects.filter(
#         student=student
#     ).count()

#     average_score = 0

#     results = ExamResult.objects.filter(
#         student=student
#     )

#     if results.exists():

#         total_percentage = 0

#         for result in results:

#             total_percentage += result.percentage

#         average_score = total_percentage / results.count()

#     return render(request, 'dashboard_analytics.html', {

#         'student': student,

#         'total_exams': total_exams,

#         'total_resources': total_resources,

#         'total_bookings': total_bookings,

#         'average_score': average_score
#     })


# # =========================================================
# # ABOUT PAGE
# # =========================================================

# def about(request):

#     return render(request, 'about.html')


# # =========================================================
# # CONTACT PAGE
# # =========================================================

# def contact(request):

#     return render(request, 'contact.html')


# # =========================================================
# # STUDENT MODEL QUESTION PAPERS
# # =========================================================

# def student_model_papers(request):

#     student_id = request.session.get('student_id')

#     if not student_id:
#         return redirect('student_login')

#     student = Student.objects.get(id=student_id)

#     # SHOW ONLY STUDENT CLASS EXAMS

#     papers = Exam.objects.filter(

#         academic_class=student.academic_class

#     ).order_by('-id')

#     return render(

#         request,

#         'student_model_papers.html',

#         {
#             'student': student,
#             'papers': papers
#         }
#     )




# def student_exam_list(request):

#     student = Student.objects.first()

#     exams = WeekendExam.objects.filter(
#         student=student
#     )

#     return render(
#         request,
#         "student/exam_list.html",
#         {
#             "exams": exams
#         }
#     )







# =========================================================
# STUDENT: EXAM DASHBOARD
# =========================================================

def student_exam_dashboard(request):
    student_id = request.session.get('student_id')

    if not student_id:
        return redirect("student_login")

    student = get_object_or_404(Student, id=student_id)

    exams = WeekendExam.objects.filter(
        is_published=True,
        students=student
    )

    results = ExamResult.objects.filter(
        student=student
    ).order_by("created_at")

    graph_data = []

    for index, result in enumerate(results, start=1):
        graph_data.append({
            "week": f"Week {index}",
            "score": result.percentage
        })

    return render(request, "student_exam_dashboard.html", {
        "student": student,
        "exams": exams,
        "graph_data": graph_data
    })

# =========================================================
# STUDENT: START EXAM
# =========================================================

def start_weekend_exam(request, exam_id):

    student_id = request.session.get('student_id')

    if not student_id:
        return redirect('student_login')

    student = get_object_or_404(Student, id=student_id)

    exam = get_object_or_404(
        WeekendExam,
        id=exam_id,
        is_published=True,
        students=student
    )

    attempt, created = WeekendAttempt.objects.get_or_create(
        exam=exam,
        student=student,
        defaults={"status": "ongoing"}
    )

    questions = exam.questions.all()

    return render(request, "start_weekend_exam.html", {
        "exam": exam,
        "attempt": attempt,
        "questions": questions
    })

# =========================================================
# STUDENT: SUBMIT EXAM
# =========================================================

@transaction.atomic
def submit_weekend_exam(request, exam_id):

    student_id = request.session.get('student_id')

    if not student_id:
        return redirect('student_login')

    student = get_object_or_404(Student, id=student_id)

    exam = get_object_or_404(
        WeekendExam,
        id=exam_id,
        students=student
    )

    attempt, created = WeekendAttempt.objects.get_or_create(
        exam=exam,
        student=student,
        defaults={"status": "ongoing"}
    )

    if attempt.status == "submitted":
        messages.error(request, "Already submitted")
        return redirect("student_answer_sheet", attempt_id=attempt.id)

    # mark submitted
    attempt.status = "submitted"
    attempt.submitted_at = timezone.now()
    attempt.save()

    # SAVE ANSWERS
    for question in exam.questions.all():

        answer_text = request.POST.get(f"question_{question.id}")

        WeekendAnswerSheet.objects.create(
            attempt=attempt,
            question=question,
            student_answer=answer_text
        )

    messages.success(request, "Exam submitted successfully. Waiting for tutor evaluation.")

    return redirect("student_answer_sheet", attempt_id=attempt.id)




def student_answer_sheet(request, attempt_id):

    student_id = request.session.get('student_id')
    student = get_object_or_404(Student, id=student_id)

    attempt = get_object_or_404(
        WeekendAttempt,
        id=attempt_id,
        student=student
    )

    answers = WeekendAnswerSheet.objects.filter(attempt=attempt)

    return render(request, "student_answer_sheet.html", {
        "attempt": attempt,
        "answers": answers
    })


def weekend_result_view(request, result_id):

    result = get_object_or_404(WeekendResult, id=result_id)

    return render(request, "result.html", {
        "result": result
    })




def student_timetable(request):

    student_id = request.session.get("student_id")

    timetables = WeekendTimetable.objects.filter(
        student_id=student_id
    ).order_by("-id")

    return render(
        request,
        "student_timetable.html",
        {
            "timetables": timetables
        }
    )


def student_performance(request):

    student_id = request.session.get("student_id")

    if not student_id:
        return redirect("student_login")

    performances = WeekendPerformance.objects.filter(
        student_id=student_id
    ).order_by("-id")

    return render(
        request,
        "student_performance.html",
        {
            "performances": performances
        }
    )


def student_timetable(request):

    student_id = request.session.get("student_id")

    if not student_id:
        return redirect("student_login")

    timetables = WeekendTimetable.objects.filter(
        student_id=student_id
    ).order_by("-created_at")

    return render(
        request,
        "student_timetable.html",
        {
            "timetables": timetables
        }
    )




def student_knowledge_base(request):

    student_id = request.session.get(
        "student_id"
    )

    student = Student.objects.get(
        id=student_id
    )

    materials = KnowledgeBase.objects.filter(
        assigned_students=student
    )

    return render(
        request,
        "student_knowledge.html",
        {
            "materials": materials
        }
    )



def student_learning_materials(request, id):

    student_id = request.session.get("student_id")

    if not student_id:
        return redirect("student_login")

    student = Student.objects.get(id=student_id)

    knowledge = get_object_or_404(
        KnowledgeBase,
        id=id,
        assigned_students=student
    )

    videos = RecordedClass.objects.filter(
        knowledge=knowledge
    )

    links = LearningLink.objects.filter(
        knowledge=knowledge
    )

    pdfs = PDFMaterial.objects.filter(
        knowledge=knowledge
    )

    return render(
        request,
        "student_learning_materials.html",
        {
            "knowledge": knowledge,
            "videos": videos,
            "links": links,
            "pdfs": pdfs
        }
    )


# =========================================================
# STUDENT: Chat
# =========================================================




# def student_chat_dashboard(request):

#     student_id = request.session.get('student_id')

#     if not student_id:
#         return redirect('student_login')

#     student = Student.objects.get(id=student_id)

#     doubts = DoubtRoom.objects.filter(
#         student=student
#     ).order_by('-created_at')

#     return render(
#         request,
#         'student_chat_dashboard.html',
#         {'doubts': doubts}
#     )



# def create_doubt_room(request):

#     student_id = request.session.get('student_id')

#     if not student_id:
#         return redirect('student_login')

#     student = Student.objects.get(id=student_id)

#     if request.method == "POST":

#         title = request.POST.get('title')
#         description = request.POST.get('description')

#         room = DoubtRoom.objects.create(
#             student=student,
#             tutor=student.academic_tutor,
#             title=title,
#             description=description
#         )

#         return redirect(
#             'chat_room',
#             room_id=room.id
#         )

#     return render(
#         request,
#         'create_doubt_room.html'
#     )




# def chat_room(request, room_id):

#     room = DoubtRoom.objects.get(
#         id=room_id
#     )

#     messages = ChatMessage.objects.filter(
#         room=room
#     ).order_by('sent_at')

#     return render(
#         request,
#         'chat_room.html',
#         {
#             'room': room,
#             'messages': messages
#         }
#     )



# =========================================================
# Parent monitoring 
# =========================================================


def parent_login(request):
    error = None

    if request.method == "POST":
        login_input = request.POST.get("login_input")
        name = request.POST.get("name")

        parent = Parent.objects.filter(
            name=name
        ).filter(
            Q(email=login_input) |
            Q(phone=login_input)
        ).first()

        if not parent:
            error = "Invalid login"
        else:
            request.session["parent_id"] = parent.id
            return redirect("parent_dashboard")

    return render(
        request,
        "parent_login.html",
        {"error": error}
    )



def parent_dashboard(request):
    parent_id = request.session.get("parent_id")

    if not parent_id:
        return redirect("parent_login")

    parent = Parent.objects.get(id=parent_id)
    student = parent.student

    context = {
        "parent": parent,
        "student": student
    }

    return render(
        request,
        "parent_dashboard.html",
        context
    )


def parent_results(request):
    parent_id = request.session.get("parent_id")

    if not parent_id:
        return redirect("parent_login")

    parent = Parent.objects.get(id=parent_id)
    student = parent.student

    results = WeekendResult.objects.filter(
        student=student
    ).order_by("-created_at")

    context = {
        "parent": parent,
        "student": student,
        "results": results
    }

    return render(request, "parent_results.html", context)


def parent_performance(request):
    parent_id = request.session.get("parent_id")

    if not parent_id:
        return redirect("parent_login")

    parent = Parent.objects.get(id=parent_id)
    student = parent.student

    results = WeekendResult.objects.filter(student=student)

    total_exams = results.count()

    average_score = 0
    if total_exams > 0:
        total_marks = sum(result.obtained_marks for result in results)
        average_score = total_marks / total_exams

    context = {
        "parent": parent,
        "student": student,
        "results": results,
        "total_exams": total_exams,
        "average_score": average_score,
    }

    return render(request, "parent_performance.html", context)


def parent_timetable(request):
    parent_id = request.session.get("parent_id")

    if not parent_id:
        return redirect("parent_login")

    parent = Parent.objects.get(id=parent_id)
    student = parent.student

    timetable = WeekendTimetable.objects.filter(
        student=student
    ).order_by("-created_at")

    context = {
        "parent": parent,
        "student": student,
        "timetable": timetable
    }

    return render(request, "parent_timetable.html", context)


def parent_pay_subscription(request):
    parent_id = request.session.get("parent_id")

    if not parent_id:
        return redirect("parent_login")

    parent = Parent.objects.get(id=parent_id)
    student = parent.student

    client = razorpay.Client(
        auth=(
            settings.RAZORPAY_KEY_ID,
            settings.RAZORPAY_KEY_SECRET
        )
    )

    payment = client.order.create({
        "amount": 199 * 100,
        "currency": "INR",
        "payment_capture": 1
    })

    request.session["subscription_student_id"] = student.id

    return render(request, "payment.html", {
        "payment": payment,
        "key": settings.RAZORPAY_KEY_ID
    })


def parent_logout(request):
    if "parent_id" in request.session:
        del request.session["parent_id"]

    return redirect("parent_login")


#===================================================================================
#Chat
#===================================================================================
def student_open_chat(request, tutor_id):
    student_id = request.session.get("student_id")

    if not student_id:
        return redirect("student_login")

    student = get_object_or_404(Student, id=student_id)
    tutor = get_object_or_404(Tutor, id=tutor_id)

    room, created = ChatRoom.objects.get_or_create(
        tutor=tutor,
        student=student
    )

    print(
        "STUDENT CHAT ->",
        "student_id:", student.id,
        "tutor_id:", tutor.id,
        "room_id:", room.id,
    )
    messages = Message.objects.filter(room=room).order_by("sent_at")

    return render(request, "chat_room.html", {
        "room": room,
        "messages": messages,
        "student": student,
        "tutor": tutor,
        "sender_name": student.name
    })



def student_performance_graph(request):
    student_id = request.session.get("student_id")

    if not student_id:
        return redirect("student_login")

    student = get_object_or_404(Student, id=student_id)

    results = WeekendResult.objects.filter(
        student=student
    ).order_by("created_at")

    graph_data = []

    for i, result in enumerate(results, start=1):
        graph_data.append({
            "week": f"Week {i}",
            "score": result.percentage
        })

    return render(request, "student_performance_graph.html", {
        "graph_data": graph_data
    })





def subscription_dashboard(request):
    student_id = request.session.get('student_id')

    if not student_id:
        return redirect('login')

    student = Student.objects.get(id=student_id)

    subscription, created = Subscription.objects.get_or_create(
        student=student
    )

    expired = False

    if subscription.expiry_date:
        expired = subscription.expiry_date < timezone.now().date()

    return render(request, 'subscription_dashboard.html', {
        'student': student,
        'subscription': subscription,
        'expired': expired,
    })


def pay_subscription(request):
    student_id = request.session.get('student_id')

    if not student_id:
        return redirect('login')

    client = razorpay.Client(
        auth=(settings.RAZORPAY_KEY_ID,
              settings.RAZORPAY_KEY_SECRET)
    )

    payment = client.order.create({
        "amount": 399 * 100,
        "currency": "INR",
        "payment_capture": 1
    })

    return render(request, "payment.html", {
        "payment": payment,
        "key": settings.RAZORPAY_KEY_ID
    })

def payment_success(request):

    payment_id = request.GET.get('payment_id')

    # Parent payment flow
    student_id = request.session.get('subscription_student_id')

    # Student payment flow
    if not student_id:
        student_id = request.session.get('student_id')

    if not student_id:
        return redirect('login')

    student = Student.objects.get(id=student_id)

    subscription, created = Subscription.objects.get_or_create(
        student=student
    )

    subscription.razorpay_payment_id = payment_id
    subscription.start_date = timezone.now().date()
    subscription.expiry_date = timezone.now().date() + timedelta(days=30)
    subscription.is_active = True
    subscription.save()

    student.has_subscription = True
    student.save()

    # cleanup parent payment session
    if 'subscription_student_id' in request.session:
        del request.session['subscription_student_id']

    # if parent paid, return to parent dashboard
    if request.session.get('parent_id'):
        return redirect('parent_dashboard')

    return redirect('subscription_dashboard')

def aptitude_page(request):
    student_id = request.session.get('student_id')

    if not student_id:
        return redirect('login')

    student = Student.objects.get(id=student_id)
    subscription = Subscription.objects.get(student=student)

    if subscription.expiry_date < timezone.now().date():
        subscription.is_active = False
        subscription.save()

        student.has_subscription = False
        student.save()

        return redirect('subscription_dashboard')

    return render(request, 'aptitude.html')