from datetime import date, datetime
from django.utils import timezone
from django.contrib import messages
from django.shortcuts import get_object_or_404, redirect, render
from main.models import (
    Booking,
    Feedback,
    # ExamResult,
    # Module,
    Student,
    # Question,
    # StudentAnswer,
    WeekendAnswerSheet,
)

from chat.models import ChatRoom, Message

from .models import (
    # Timetable,
    KnowledgeBase,
    LearningLink,
    PDFMaterial,
    RecordedClass,
    Tutor,
    Slot,
    # AvailableExam,
    # Exam,
    # Resource,
    WeekendAttempt,
    WeekendExam,
    WeekendPerformance,
    WeekendQuestion,
    WeekendResult,
    WeekendTimetable,
)

# =========================================================
# AUTH
# =========================================================

# ------------------ Tutor Register ------------------
def tutor_register(request):
    if request.method == "POST":

        name = request.POST.get('name')
        email = request.POST.get('email')
        phone = request.POST.get('phone')
        role = request.POST.get('role')
        academic_class = request.POST.get('academic_class')
        address = request.POST.get('address')
        password = request.POST.get('password')
        certificate = request.FILES.get('certificate')

        if not name:
            return render(request, 'tutor_register.html', {'error': 'Name is required'})

        if len(name) < 3:
            return render(request, 'tutor_register.html', {'error': 'Name must contain minimum 3 letters'})

        if not name.replace(" ", "").isalpha():
            return render(request, 'tutor_register.html', {'error': 'Name must contain only alphabets'})

        if '@' not in email or '.' not in email:
            return render(request, 'tutor_register.html', {'error': 'Enter valid email'})

        if len(phone) != 10 or not phone.isdigit():
            return render(request, 'tutor_register.html', {'error': 'Phone number must contain 10 digits'})

        if len(address) < 5:
            return render(request, 'tutor_register.html', {'error': 'Enter valid address'})

        if len(password) < 4:
            return render(request, 'tutor_register.html', {'error': 'Password must contain minimum 4 characters'})

        if Tutor.objects.filter(email=email).exists():
            return render(request, 'tutor_register.html', {'error': 'Email already exists'})

        Tutor.objects.create(
            name=name,
            email=email,
            phone=phone,
            role=role,
            academic_class=academic_class,
            address=address,
            certificate=certificate,
            password=password
        )

        return redirect('tutor_login')

    return render(request, 'tutor_register.html')


# ------------------ Tutor Login ------------------
def tutor_login(request):
    if request.method == "POST":

        email = request.POST.get('email')
        password = request.POST.get('password')

        tutor = Tutor.objects.filter(email=email, password=password).first()

        if not tutor:
            return render(request, 'tutor_login.html', {'error': 'Invalid Login Details'})

        request.session['tutor_id'] = tutor.id
        return redirect('tutor_dashboard')

    return render(request, 'tutor_login.html')


# ------------------ Tutor Logout ------------------
def tutor_logout(request):
    request.session.flush()
    return redirect('tutor_login')


# =========================================================
# DASHBOARD
# =========================================================

# ------------------ Tutor Dashboard ------------------


def tutor_dashboard(request):
    tutor_id = request.session.get('tutor_id')

    if not tutor_id:
        return redirect('tutor_login')

    tutor = Tutor.objects.get(id=tutor_id)

    exams = WeekendExam.objects.filter(
        tutor=tutor
    ).order_by('-created_at')

    students = Student.objects.all()   # filter later if needed

    return render(request, 'tutor_dashboard.html', {
        'tutor': tutor,
        'exams': exams,
        'students': students,
    })

# =========================================================
# PROFILE
# =========================================================

# ------------------ Tutor Profile ------------------
def tutor_profile(request):
    tutor_id = request.session.get('tutor_id')
    if not tutor_id:
        return redirect('tutor_login')

    tutor = Tutor.objects.get(id=tutor_id)

    return render(request, 'tutor_profile.html', {'tutor': tutor})


# ------------------ Tutor Edit Profile ------------------
def tutor_edit_profile(request):
    tutor_id = request.session.get('tutor_id')
    if not tutor_id:
        return redirect('tutor_login')

    tutor = Tutor.objects.get(id=tutor_id)

    if request.method == "POST":
        tutor.name = request.POST.get('name')
        tutor.email = request.POST.get('email')
        tutor.phone = request.POST.get('phone')
        tutor.save()
        return redirect('tutor_profile')

    return render(request, 'tutor_edit_profile.html', {'tutor': tutor})


# ------------------ Tutor Update ------------------
def tutor_update(request, id):
    tutor = Tutor.objects.get(id=id)

    if request.method == "POST":
        tutor.name = request.POST.get('name')
        tutor.phone = request.POST.get('phone')
        tutor.role = request.POST.get('role')
        tutor.address = request.POST.get('address')

        if request.FILES.get('certificate'):
            tutor.certificate = request.FILES.get('certificate')

        tutor.save()
        return redirect('tutor_dashboard')

    return render(request, 'tutor_update.html', {'tutor': tutor})


# ------------------ Tutor Delete ------------------
def tutor_delete(request, id):
    tutor = Tutor.objects.get(id=id)
    tutor.delete()
    return redirect('tutor_login')


# =========================================================
# Feedback
# =========================================================

def tutor_feedbacks(request):

    tutor_id = request.session.get('tutor_id')

    if not tutor_id:
        return redirect('tutor_login')

    feedbacks = Feedback.objects.select_related(
        'student'
    ).order_by('-created_at')

    return render(
        request,
        'tutor_feedbacks.html',
        {'feedbacks': feedbacks}
    )


# =========================================================
# SLOT MANAGEMENT
# =========================================================

# ------------------ Slot Dashboard ------------------
def slot_dashboard(request):

    tutor_id = request.session.get('tutor_id')
    if not tutor_id:
        return redirect('tutor_login')

    tutor = get_object_or_404(Tutor, id=tutor_id)

    slots = Slot.objects.filter(tutor=tutor).order_by('-date', '-start_time')

    return render(request, 'slot_dashboard.html', {
        'tutor': tutor,
        'slots': slots
    })


# ------------------ Create Slot ------------------
def create_slot(request):

    tutor_id = request.session.get('tutor_id')
    if not tutor_id:
        return redirect('tutor_login')

    tutor = get_object_or_404(Tutor, id=tutor_id)

    if request.method == "POST":

        try:
            slot_date = datetime.strptime(request.POST.get('date'), "%Y-%m-%d").date()
            start_time = datetime.strptime(request.POST.get('start_time'), "%H:%M").time()
            end_time = datetime.strptime(request.POST.get('end_time'), "%H:%M").time()
        except:
            return render(request, 'create_slot.html', {
                'error': 'Invalid date or time format'
            })

        # slot_type = request.POST.get('slot_type')

        # ❌ TIME VALIDATION
        if start_time >= end_time:
            return render(request, 'create_slot.html', {
                'error': 'End time must be greater than start time'
            })

        # ❌ OVERLAP CHECK
        overlap = Slot.objects.filter(
            tutor=tutor,
            date=slot_date,
            start_time__lt=end_time,
            end_time__gt=start_time
        ).exists()

        if overlap:
            return render(request, 'create_slot.html', {
                'error': 'Slot timing overlaps with existing slot'
            })

        # ✅ CREATE SLOT
        Slot.objects.create(
            tutor=tutor,
            role=tutor.role,
            # slot_type=slot_type,
            date=slot_date,
            start_time=start_time,
            end_time=end_time,
            status='available'
        )

        messages.success(request, "Slot created successfully")
        return redirect('slot_list')

    return render(request, 'create_slot.html')


# ------------------ Slot List ------------------
def slot_list(request):

    tutor_id = request.session.get('tutor_id')
    if not tutor_id:
        return redirect('tutor_login')

    tutor = get_object_or_404(Tutor, id=tutor_id)

    slots = Slot.objects.filter(tutor=tutor).order_by('date', 'start_time')

    return render(request, 'slot_list.html', {
        'slots': slots,
        'tutor': tutor
    })


# ------------------ Update Slot Status (MANUAL/CRON) ------------------
def update_slot_status():

    today = date.today()

    # Mark old slots as completed
    Slot.objects.filter(
        date__lt=today
    ).update(status='completed')

    # Mark related bookings as completed
    Booking.objects.filter(
        slot__date__lt=today
    ).update(status='completed')


# =========================================================
# BOOKINGS
# =========================================================

# ------------------ Tutor Bookings ------------------
def tutor_bookings(request):

    tutor_id = request.session.get('tutor_id')
    if not tutor_id:
        return redirect('tutor_login')

    tutor = get_object_or_404(Tutor, id=tutor_id)

    bookings = Booking.objects.filter(slot__tutor=tutor).order_by('-booked_at')

    return render(request, 'tutor_bookings.html', {
        'bookings': bookings,
        'tutor': tutor
    })


# ------------------ Approve Booking ------------------
def approve_booking(request, booking_id):

    booking = get_object_or_404(Booking, id=booking_id)

    booking.status = 'approved'
    booking.save()

    slot = booking.slot
    slot.status = 'booked'
    slot.save()

    messages.success(request, "Booking approved successfully")
    return redirect('tutor_bookings')


# ------------------ Complete Booking ------------------
def complete_booking(request, booking_id):

    booking = get_object_or_404(Booking, id=booking_id)

    booking.status = 'completed'
    booking.save()

    slot = booking.slot
    slot.status = 'completed'
    slot.save()

    messages.success(request, "Booking completed successfully")
    return redirect('tutor_bookings')


# ------------------ Cancel Booking ------------------
def cancel_booking(request, booking_id):

    booking = get_object_or_404(Booking, id=booking_id)

    booking.status = 'cancelled'
    booking.save()

    slot = booking.slot
    slot.status = 'available'
    slot.save()

    messages.success(request, "Booking cancelled successfully")
    return redirect('tutor_bookings')


# # =========================================================
# # EXAM CENTER
# # =========================================================

# def exam_center(request):
#     tutor_id = request.session.get('tutor_id')
#     if not tutor_id:
#         return redirect('tutor_login')

#     tutor = Tutor.objects.get(id=tutor_id)

#     exams = Exam.objects.filter(tutor=tutor)

#     return render(request, 'exam_dashboard.html', {
#         'tutor': tutor,
#         'exams': exams
#     })


# # ------------------ Exam Types ------------------
# def exam_types(request):
#     tutor_id = request.session.get('tutor_id')
#     if not tutor_id:
#         return redirect('tutor_login')

#     return render(request, 'exam_types.html')


# # ------------------ Performance Dashboard ------------------
# def performance_dashboard(request):
#     tutor_id = request.session.get('tutor_id')
#     if not tutor_id:
#         return redirect('tutor_login')

#     return render(request, 'performance_dashboard.html')

# # =========================================================
# # create exams
# # =========================================================

# def create_exam(request):
#     tutor_id = request.session.get('tutor_id')
#     if not tutor_id:
#         return redirect('tutor_login')

#     tutor = get_object_or_404(Tutor, id=tutor_id)

#     students = Student.objects.all()

#     if request.method == "POST":

#         exam_name = request.POST.get("exam_name")
#         subject = request.POST.get("subject")
#         total_marks = request.POST.get("total_marks") or 0

#         # IMPORTANT: create exam FIRST
#         exam = Exam.objects.create(
#             tutor=tutor,
#             exam_name=exam_name,
#             subject=subject,
#             total_marks=total_marks,
#             status='draft'
#         )

#         # FIXED STUDENT HANDLING (ONLY IDS)
#         student_ids = request.POST.getlist("students")

#         clean_ids = [sid for sid in student_ids if str(sid).isdigit()]

#         if clean_ids:
#             exam.students.set(Student.objects.filter(id__in=clean_ids))

#         return redirect('add_questions', exam.id)

#     return render(request, "create_exam.html", {
#         "students": students
#     })

# # ------------------ Edit Exam ------------------
# def edit_exam(request, id):

#     tutor_id = request.session.get('tutor_id')
#     if not tutor_id:
#         return redirect('tutor_login')

#     exam = get_object_or_404(Exam, id=id)

#     if request.method == "POST":

#         exam.exam_name = request.POST.get('exam_name')
#         exam.total_marks = request.POST.get('total_marks')
#         exam.exam_type = request.POST.get('exam_type')
#         exam.subject = request.POST.get('subject')
#         exam.academic_class = request.POST.get('academic_class')

#         exam.save()

#         return redirect('exam_list')

#     return render(request, 'edit_exam.html', {
#         'exam': exam
#     })


# # ------------------ Delete Exam ------------------
# def delete_exam(request, id):

#     tutor_id = request.session.get('tutor_id')
#     if not tutor_id:
#         return redirect('tutor_login')

#     exam = get_object_or_404(Exam, id=id)

#     if request.method == "POST":
#         exam.delete()
#         return redirect('exam_list')

#     return render(request, 'confirm_delete_exam.html', {
#         'exam': exam
#     })


# def create_available_exam(request):
#     return render(request, "create_available_exam.html")


# # =========================================================
# # EXAM LIST
# # =========================================================

# def exam_list(request):

#     tutor_id = request.session.get('tutor_id')

#     if not tutor_id:
#         return redirect('tutor_login')

#     tutor = Tutor.objects.get(id=tutor_id)

#     exams = Exam.objects.filter(
#         tutor=tutor
#     ).order_by('-id')

#     return render(request, 'exam_list.html', {

#         'tutor': tutor,

#         'exams': exams
#     })


# # =========================================================
# # QUESTIONS
# # =========================================================

# def add_questions(request, exam_id):
#     tutor_id = request.session.get('tutor_id')
#     if not tutor_id:
#         return redirect('tutor_login')

#     exam = get_object_or_404(Exam, id=exam_id)

#     if request.method == "POST":
#         Question.objects.create(
#             exam=exam,
#             question_text=request.POST.get('question_text'),
#             option1=request.POST.get('option1'),
#             option2=request.POST.get('option2'),
#             option3=request.POST.get('option3'),
#             option4=request.POST.get('option4'),
#             correct_answer=request.POST.get('correct_answer')
#         )
#         return redirect('exam_list')

#     return render(request, 'add_question.html', {'exam': exam})


# def question_list(request, exam_id):
#     tutor_id = request.session.get('tutor_id')
#     if not tutor_id:
#         return redirect('tutor_login')

#     exam = get_object_or_404(Exam, id=exam_id)

#     questions = Question.objects.filter(exam=exam)

#     return render(request, 'question_list.html', {
#         'exam': exam,
#         'questions': questions
#     })


# def delete_question(request, id):
#     tutor_id = request.session.get('tutor_id')
#     if not tutor_id:
#         return redirect('tutor_login')

#     question = get_object_or_404(Question, id=id)
#     exam_id = question.exam.id
#     question.delete()

#     return redirect('question_list', exam_id=exam_id)


# # =========================================================
# # MODEL PAPERS
# # =========================================================

# def create_model_paper(request):
#     tutor_id = request.session.get('tutor_id')
#     if not tutor_id:
#         return redirect('tutor_login')

#     tutor = Tutor.objects.get(id=tutor_id)

#     if request.method == "POST":
#         Exam.objects.create(
#             tutor=tutor,
#             exam_type='weekly',
#             exam_name=request.POST.get('exam_name'),
#             subject=request.POST.get('subject'),
#             academic_class=request.POST.get('academic_class'),
#             exam_date=date.today(),
#             exam_time='10:00',
#             total_marks=100,
#             question_paper=request.FILES.get('question_paper'),
#         )
#         return redirect('model_paper_list')

#     return render(request, 'create_model_paper.html')


# def model_paper_list(request):
#     tutor_id = request.session.get('tutor_id')
#     if not tutor_id:
#         return redirect('tutor_login')

#     tutor = Tutor.objects.get(id=tutor_id)

#     papers = Exam.objects.filter(tutor=tutor).order_by('-id')

#     return render(request, 'model_paper_list.html', {'papers': papers})


# # =========================================================
# # STUDENT RESULTS
# # =========================================================
# def student_results(request):
#     tutor_id = request.session.get('tutor_id')
#     if not tutor_id:
#         return redirect('tutor_login')

#     tutor = Tutor.objects.get(id=tutor_id)

#     exams = Exam.objects.filter(tutor=tutor).order_by('-id')

#     return render(request, 'student_results.html', {
#         'tutor': tutor,
#         'exams': exams
#     })


# # =========================================================
# # RESOURCE DASHBOARD
# # =========================================================
# def resource_dashboard(request):

#     tutor_id = request.session.get('tutor_id')
#     if not tutor_id:
#         return redirect('tutor_login')

#     tutor = get_object_or_404(Tutor, id=tutor_id)

#     resources = Resource.objects.filter(tutor=tutor).order_by('-created_at')

#     return render(request, 'resource_dashboard.html', {
#         'tutor': tutor,
#         'resources': resources
#     })


# # =========================================================
# # CREATE RESOURCE (FIXED + VALIDATED)
# # =========================================================
# def create_resource(request):

#     tutor_id = request.session.get('tutor_id')
#     if not tutor_id:
#         return redirect('tutor_login')

#     tutor = get_object_or_404(Tutor, id=tutor_id)

#     students = Student.objects.all()

#     if request.method == "POST":

#         title = request.POST.get('title')
#         academic_class = request.POST.get('academic_class')
#         resource_type = request.POST.get('resource_type')

#         external_link = request.POST.get('external_link')
#         file = request.FILES.get('file')
#         image = request.FILES.get('image')
#         video = request.FILES.get('video')

#         # -----------------------------
#         # BASIC VALIDATION
#         # -----------------------------
#         if not title:
#             messages.error(request, "Title is required")
#             return redirect('create_resource')

#         if not academic_class:
#             messages.error(request, "Academic class is required")
#             return redirect('create_resource')

#         valid_types = ['video', 'pdf', 'image', 'youtube', 'link']

#         if resource_type not in valid_types:
#             messages.error(request, "Invalid resource type")
#             return redirect('create_resource')

#         # -----------------------------
#         # TYPE-BASED VALIDATION
#         # -----------------------------
#         if resource_type == 'pdf' and not file:
#             messages.error(request, "PDF file is required")
#             return redirect('create_resource')

#         if resource_type == 'image' and not image:
#             messages.error(request, "Image is required")
#             return redirect('create_resource')

#         if resource_type == 'video' and not video:
#             messages.error(request, "Video file is required")
#             return redirect('create_resource')

#         if resource_type in ['youtube', 'link'] and not external_link:
#             messages.error(request, "External link is required")
#             return redirect('create_resource')

#         # -----------------------------
#         # CREATE RESOURCE
#         # -----------------------------
#         resource = Resource.objects.create(
#             tutor=tutor,
#             title=title,
#             academic_class=academic_class,
#             resource_type=resource_type,
#             file=file,
#             image=image,
#             video=video,
#             external_link=external_link
#         )

#         # -----------------------------
#         # ASSIGN STUDENTS (MULTI SELECT)
#         # -----------------------------
#         student_ids = request.POST.getlist('students')

#         if student_ids:
#             resource.students.set(student_ids)

#         messages.success(request, "Resource created successfully")
#         return redirect('resource_dashboard')

#     return render(request, 'create_resource.html', {
#         'students': students
#     })


# # =========================================================
# # DELETE RESOURCE (SAFE FIXED)
# # =========================================================
# def delete_resource(request, id):

#     tutor_id = request.session.get('tutor_id')
#     if not tutor_id:
#         return redirect('tutor_login')

#     tutor = get_object_or_404(Tutor, id=tutor_id)

#     resource = get_object_or_404(Resource, id=id, tutor=tutor)

#     resource.delete()

#     messages.success(request, "Resource deleted successfully")

#     return redirect('resource_dashboard')




# =========================================================
# TUTOR: EXAM Dashboard
# =========================================================

def exam_dashboard(request):

    tutor_id = request.session.get('tutor_id')

    if not tutor_id:
        return redirect('tutor_login')

    tutor = get_object_or_404(Tutor, id=tutor_id)

    exams = WeekendExam.objects.filter(
        tutor=tutor
    ).order_by('-id')

    performances = WeekendPerformance.objects.select_related(
        "student",
        "exam"
    ).order_by("-id")

    timetables = WeekendTimetable.objects.select_related(
        "student",
        "exam"
    ).order_by("-id")

    return render(request, "exam_dashboard.html", {
        "exams": exams,
        "performances": performances,
        "timetables": timetables,
    })

# =========================================================
# TUTOR: CREATE EXAM
# =========================================================


def create_weekend_exam(request):

    tutor_id = request.session.get('tutor_id')

    if not tutor_id:
        return redirect('tutor_login')

    tutor = get_object_or_404(Tutor, id=tutor_id)

    if request.method == "POST":

        exam = WeekendExam.objects.create(
            tutor=tutor,
            title=request.POST.get("title"),
            subject=request.POST.get("subject"),
            # academic_class=request.POST.get("academic_class"),
        )

        # Selected students from checkboxes
        # student_ids = request.POST.getlist("students")

        # exam.students.set(student_ids)
        student_ids = request.POST.getlist("students")

        print("Selected Student IDs:", student_ids)

        exam.students.set(student_ids)

        messages.success(request, "Weekend Exam Created Successfully")

        return redirect("add_weekend_question", exam.id)

    students = Student.objects.all().order_by("name")

    return render(
        request,
        "create_weekend_exam.html",
        {
            "students": students
        }
    )

# =========================================================
# TUTOR: ADD QUESTIONS (LIMIT = 10)
# =========================================================

def add_weekend_question(request, exam_id):

    exam = get_object_or_404(WeekendExam, id=exam_id)

    if exam.questions.count() >= 10:
        messages.error(request, "Only 10 questions allowed")
        return redirect("exam_dashboard")

    if request.method == "POST":

        WeekendQuestion.objects.create(
            exam=exam,
            question_text=request.POST.get("question_text")
        )

        messages.success(request, "Question Added Successfully")

        return redirect("add_weekend_question", exam.id)

    return render(request, "add_weekend_question.html", {
        "exam": exam
    })




# =========================================================
# TUTOR: EDIT QUESTION
# =========================================================

def edit_weekend_question(request, question_id):
    question = get_object_or_404(WeekendQuestion, id=question_id)

    if request.method == "POST":
        question.question_text = request.POST["question_text"]
        question.option_a = request.POST["option_a"]
        question.option_b = request.POST["option_b"]
        question.option_c = request.POST["option_c"]
        question.option_d = request.POST["option_d"]
        question.correct_answer = request.POST["correct_answer"]
        question.save()

        messages.success(request, "Question updated")
        return redirect("exam_dashboard")

    return render(request, "edit_question.html", {"question": question})


# =========================================================
# TUTOR: DELETE QUESTION
# =========================================================

def delete_weekend_question(request, question_id):
    question = get_object_or_404(WeekendQuestion, id=question_id)
    exam_id = question.exam.id
    question.delete()

    messages.success(request, "Question deleted")
    return redirect("add_weekend_question", exam_id)


# =========================================================
# TUTOR: PUBLISH EXAM
# =========================================================

def publish_weekend_exam(request, exam_id):
    exam = get_object_or_404(WeekendExam, id=exam_id)

    if exam.questions.count() != 10:
        messages.error(request, "You must add exactly 10 questions")
        return redirect("exam_dashboard")

    exam.is_published = True
    exam.save()

    messages.success(request, "Exam published successfully")
    return redirect("exam_dashboard")



def tutor_evaluate_exam(request, exam_id):
    exam = get_object_or_404(WeekendExam, id=exam_id)

    sheets = WeekendAnswerSheet.objects.filter(attempt__exam=exam)

    return render(request, "tutor_evaluate.html", {
        "exam": exam,
        "sheets": sheets
    })

def save_marks(request, exam_id):

    sheets = WeekendAnswerSheet.objects.filter(
        attempt__exam_id=exam_id
    )

    for sheet in sheets:
        marks = request.POST.get(f"marks_{sheet.id}")
        sheet.marks = int(marks) if marks else 0
        sheet.is_evaluated = True
        sheet.save()

    return redirect("finalize_exam", exam_id=exam_id)




def finalize_exam(request, exam_id):

    exam = get_object_or_404(WeekendExam, id=exam_id)

    attempts = WeekendAttempt.objects.filter(
        exam=exam,
        status="submitted"
    )

    result_obj = None

    for attempt in attempts:

        sheets = WeekendAnswerSheet.objects.filter(
            attempt=attempt
        )

        total = sum(sheet.marks or 0 for sheet in sheets)

        total_marks = exam.questions.count() * 10

        percentage = (
            (total / total_marks) * 100
            if total_marks else 0
        )

        # RESULT
        result_obj, created = WeekendResult.objects.update_or_create(
            attempt=attempt,
            defaults={
                "student": attempt.student,
                "exam": exam,
                "total_marks": total_marks,
                "obtained_marks": total,
                "percentage": percentage,
            }
        )

        # UPDATE ATTEMPT
        attempt.score = total
        attempt.percentage = percentage
        attempt.status = "evaluated"
        attempt.save()

        # PERFORMANCE
        WeekendPerformance.objects.create(
            student=attempt.student,
            exam=exam,
            accuracy=percentage,
            strong_topics=(
                "Good Performance"
                if percentage >= 70
                else "Needs More Practice"
            ),
            weak_topics=(
                "Weak Concepts"
                if percentage < 50
                else "None"
            )
        )

        # TIMETABLE
        WeekendTimetable.objects.create(
            student=attempt.student,
            exam=exam,
            title=f"Revision - {exam.subject}",
            priority=(
                "high"
                if percentage < 50
                else "normal"
            )
        )

    messages.success(request, "Evaluation completed successfully")

    if result_obj:
        return redirect(
            "student_result",
            result_id=result_obj.id
        )

    return redirect("exam_dashboard")


def exam_answer_sheets(request, exam_id):

    exam = get_object_or_404(WeekendExam, id=exam_id)

    attempts = WeekendAttempt.objects.filter(exam=exam)

    return render(request, "exam_answer_sheets.html", {
        "exam": exam,
        "attempts": attempts
    })


def attempt_sheet(request, attempt_id):

    attempt = get_object_or_404(
        WeekendAttempt,
        id=attempt_id
    )

    answers = WeekendAnswerSheet.objects.filter(
        attempt=attempt
    )

    return render(request, "attempt_sheet.html", {
        "attempt": attempt,
        "answers": answers
    })

def weekend_result_view(request, result_id):

    result = get_object_or_404(
        WeekendResult,
        id=result_id
    )

    return render(
        request,
        "result.html",
        {
            "result": result
        }
    )



def timetable_list(request):

    timetables = WeekendTimetable.objects.all().order_by("-id")

    return render(
        request,
        "timetable_list.html",
        {
            "timetables": timetables
        }
    )


def edit_timetable(request, timetable_id):

    timetable = get_object_or_404(
        WeekendTimetable,
        id=timetable_id
    )

    if request.method == "POST":

        timetable.title = request.POST.get("title")
        timetable.priority = request.POST.get("priority")

        timetable.save()

        messages.success(
            request,
            "Timetable updated successfully"
        )

        return redirect("exam_dashboard")

    return render(
        request,
        "edit_timetable.html",
        {
            "timetable": timetable
        }
    )


def delete_timetable(request, timetable_id):

    timetable = get_object_or_404(
        WeekendTimetable,
        id=timetable_id
    )

    timetable.delete()

    messages.success(
        request,
        "Timetable deleted successfully"
    )

    return redirect("exam_dashboard")


def edit_performance(request, performance_id):

    performance = get_object_or_404(
        WeekendPerformance,
        id=performance_id
    )

    if request.method == "POST":

        performance.accuracy = request.POST.get("accuracy")
        performance.strong_topics = request.POST.get("strong_topics")
        performance.weak_topics = request.POST.get("weak_topics")

        performance.save()

        messages.success(
            request,
            "Performance updated successfully"
        )

        return redirect("exam_dashboard")

    return render(
        request,
        "edit_performance.html",
        {
            "performance": performance
        }
    )

def delete_performance(request, performance_id):

    performance = get_object_or_404(
        WeekendPerformance,
        id=performance_id
    )

    performance.delete()

    messages.success(
        request,
        "Performance deleted successfully"
    )

    return redirect("exam_dashboard")




def knowledge_base(request):

    tutor_id = request.session.get("tutor_id")

    if not tutor_id:
        return redirect("tutor_login")

    tutor = Tutor.objects.get(id=tutor_id)

    students = Student.objects.all()

    materials = KnowledgeBase.objects.filter(
        tutor=tutor
    )

    if request.method == "POST":

        kb = KnowledgeBase.objects.create(

            tutor=tutor,
            title=request.POST.get("title")

        )

        student_ids = request.POST.getlist(
            "students"
        )

        kb.assigned_students.set(student_ids)

        return redirect(
            "knowledge_base"
        )

    return render(
        request,
        "knowledge_base.html",
        {
            "materials": materials,
            "students": students
        }
    )



def learning_materials(request, id):

    knowledge = KnowledgeBase.objects.get(id=id)

    context = {

        "knowledge": knowledge,
        "videos": knowledge.videos.all(),
        "links": knowledge.links.all(),
        "pdfs": knowledge.pdfs.all()

    }

    return render(
        request,
        "learning_materials.html",
        context
    )



def add_video(request, id):

    knowledge = KnowledgeBase.objects.get(id=id)

    if request.method == "POST":

        RecordedClass.objects.create(

            knowledge=knowledge,
            title=request.POST.get("title"),
            video=request.FILES.get("video")

        )

        return redirect(
            "learning_materials",
            id=id
        )

    return render(
        request,
        "add_video.html",
        {
            "knowledge": knowledge
        }
    )



def add_link(request, id):

    knowledge = KnowledgeBase.objects.get(id=id)

    if request.method == "POST":

        LearningLink.objects.create(

            knowledge=knowledge,
            title=request.POST.get("title"),
            url=request.POST.get("url")

        )

        return redirect(
            "learning_materials",
            id=id
        )

    return render(
        request,
        "add_link.html",
        {
            "knowledge": knowledge
        }
    )


def add_pdf(request, id):

    knowledge = KnowledgeBase.objects.get(id=id)

    if request.method == "POST":

        PDFMaterial.objects.create(

            knowledge=knowledge,
            title=request.POST.get("title"),
            pdf=request.FILES.get("pdf")

        )

        return redirect(
            "learning_materials",
            id=id
        )

    return render(
        request,
        "add_pdf.html",
        {
            "knowledge": knowledge
        }
    )

# =========================================================
# TUTOR: Chat
# =========================================================

def open_chat(request, student_id):
    tutor_id = request.session.get('tutor_id')

    if not tutor_id:
        return redirect('tutor_login')

    tutor = get_object_or_404(Tutor, id=tutor_id)
    student = get_object_or_404(Student, id=student_id)

    room, created = ChatRoom.objects.get_or_create(
        tutor=tutor,
        student=student
    )
    print(
        "TUTOR CHAT ->",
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
        "sender_name": tutor.name
    })




def tutor_student_performance(request):
    tutor_id = request.session.get("tutor_id")

    if not tutor_id:
        return redirect("tutor_login")

    tutor = Tutor.objects.get(id=tutor_id)

    students = Student.objects.filter(academic_tutor=tutor)

    student_data = []

    for student in students:
        results = WeekendResult.objects.filter(
            student=student
        ).order_by("created_at")

        timetables = WeekendTimetable.objects.filter(
            student=student
        )

        labels = []
        scores = []

        week = 1

        for result in results:
            labels.append(f"Week {week}")
            scores.append(result.percentage)
            week += 1

        print("Student:", student.name)
        print("Labels:", labels)
        print("Scores:", scores)

        student_data.append({
            "student": student,
            "results": results,
            "timetables": timetables,
            "labels": labels,
            "scores": scores
        })

    print(student_data)

    return render(
        request,
        "tutor_student_performance.html",
        {"student_data": student_data}
    )