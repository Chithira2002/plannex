from django.http import JsonResponse
from django.utils import timezone

from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.contrib.auth.hashers import make_password, check_password

from main.models import Student
from .models import Admin
from .models import Feedback
from tutors.models import Tutor

from main.models import Notification
from asgiref.sync import async_to_sync
from channels.layers import get_channel_layer

from django.contrib.admin.views.decorators import staff_member_required

# =========================================================
# ADMIN REGISTER
# =========================================================

def admin_register(request):

    if request.method == "POST":

        name = request.POST.get('name')
        email = request.POST.get('email')
        password = request.POST.get('password')
        confirm_password = request.POST.get('confirm_password')

        # VALIDATION
        if password != confirm_password:
            messages.error(request, "Passwords do not match")
            return redirect('admin_register')

        # CHECK EMAIL EXISTS
        if Admin.objects.filter(email=email).exists():
            messages.error(request, "Email already exists")
            return redirect('admin_register')

        # CREATE ADMIN
        admin = Admin.objects.create(
            name=name,
            email=email,
            password=make_password(password)
        )

        messages.success(request, "Admin registered successfully")
        return redirect('admin_login')

    return render(request, 'admin_register.html')


# =========================================================
# ADMIN LOGIN
# =========================================================

def admin_login(request):

    # ALREADY LOGGED IN

    if request.session.get('admin_id'):

        return redirect('admin_dashboard')

    if request.method == "POST":

        email = request.POST.get('email')
        password = request.POST.get('password')

        # VALIDATION

        if not email or not password:

            messages.error(
                request,
                "Email and password required",
                extra_tags='admin'
            )

            return redirect('admin_login')

        # CHECK ADMIN

        admin = Admin.objects.filter(email=email).first()

        if not admin:

            messages.error(
                request,
                "Admin does not exist",
                extra_tags='admin'
            )

            return redirect('admin_login')

        # CHECK PASSWORD

        if not check_password(password, admin.password):

            messages.error(
                request,
                "Invalid password",
                extra_tags='admin'
            )

            return redirect('admin_login')

        # CREATE SESSION

        request.session['admin_id'] = admin.id
        request.session['admin_name'] = admin.name

        messages.success(
            request,
            "Login successful",
            extra_tags='admin'
        )

        return redirect('admin_dashboard')

    return render(request, 'admin_login.html')


# =========================================================
# ADMIN DASHBOARD
# =========================================================

def admin_dashboard(request):

    # SESSION CHECK
    if 'admin_id' not in request.session:
        return redirect('admin_login')

    # COUNTS
    total_students = Student.objects.count()
    total_tutors = Tutor.objects.count()

    verified_tutors = Tutor.objects.filter(
        is_verified=True
    ).count()

    pending_tutors = Tutor.objects.filter(
        is_verified=False
    ).count()

    context = {

        'admin_name': request.session.get('admin_name'),

        'total_students': total_students,
        'total_tutors': total_tutors,

        'verified_tutors': verified_tutors,
        'pending_tutors': pending_tutors,
    }

    return render(request, 'admin_dashboard.html', context)


# =========================================================
# ADMIN LOGOUT
# =========================================================

def admin_logout(request):

    request.session.flush()

    messages.success(request, "Logged out successfully")

    return redirect('admin_login')



# =========================
# MANAGE TUTORS
# =========================

def manage_tutors(request):

    tutors = Tutor.objects.all()

    context = {

        'tutors': tutors,
        'total_tutors': tutors.count(),
        'approved_tutors': tutors.filter(is_verified=True).count(),
        'pending_tutors': tutors.filter(is_verified=False).count(),

    }

    return render(request, 'manage_tutor.html', context)


# =========================
# APPROVE TUTOR
# =========================

def approve_tutor(request, tutor_id):

    tutor = get_object_or_404(Tutor, id=tutor_id)

    tutor.is_verified = True

    tutor.save()

    return redirect('manage_tutors')


# =========================
# REJECT TUTOR
# =========================

def reject_tutor(request, tutor_id):

    tutor = get_object_or_404(Tutor, id=tutor_id)

    tutor.is_verified = False

    tutor.save()

    return redirect('manage_tutors')


# =========================
# DELETE TUTOR
# =========================

def delete_tutor(request, tutor_id):

    tutor = get_object_or_404(Tutor, id=tutor_id)

    tutor.delete()

    return redirect('manage_tutors')

# =========================================================
# MANAGE STUDENTS
# =========================================================

def manage_students(request):

    if 'admin_id' not in request.session:
        return redirect('admin_login')

    students = Student.objects.all().order_by('-id')

    context = {
        'students': students
    }

    return render(request, 'manage_student.html', context)


# =========================================================
# REMOVE STUDENT (INACTIVE BUTTON)
# =========================================================

def student_detail(request, student_id):
    student = Student.objects.get(id=student_id)
    return render(request, 'student_detail.html', {'student': student})

def block_student(request, student_id):
    student = Student.objects.get(id=student_id)
    student.is_active = not student.is_active  # Toggle status
    student.save()
    return redirect('manage_students')

def activate_student(request, student_id):
    student = get_object_or_404(Student, id=student_id)
    student.is_active = True
    student.save()
    return redirect('manage_students')


# =========================================================
# Feedback Dashboard
# =========================================================

from main.models import Feedback

def feedback_dashboard(request):

    admin_id = request.session.get('admin_id')

    if not admin_id:
        return redirect('admin_login')

    total_feedbacks = Feedback.objects.count()

    replied_feedbacks = Feedback.objects.exclude(
        admin_reply__isnull=True
    ).exclude(
        admin_reply=''
    ).count()

    pending_feedbacks = total_feedbacks - replied_feedbacks

    return render(
        request,
        'feedback_dashboard.html',
        {
            'total_feedbacks': total_feedbacks,
            'replied_feedbacks': replied_feedbacks,
            'pending_feedbacks': pending_feedbacks,
        }
    )


# =========================================================
# View Feedback & Reviews
# =========================================================

def view_feedbacks(request):

    print("VIEW CALLED")

    from main.models import Feedback

    print("COUNT =", Feedback.objects.count())

    feedbacks = Feedback.objects.all()

    return render(
        request,
        "view_feedbacks.html",
        {
            "feedbacks": feedbacks
        }
    )

# =========================================================
# Feedback Reply List
# =========================================================

def reply_feedback_list(request):

    admin_id = request.session.get('admin_id')

    if not admin_id:
        return redirect('admin_login')

    feedbacks = Feedback.objects.all()

    print("REPLY COUNT =", feedbacks.count())

    return render(
        request,
        'reply_feedback_list.html',
        {
            'feedbacks': feedbacks
        }
    )


# =========================================================
# Reply Feedback
# =========================================================


def reply_feedback(request, feedback_id):

    admin_id = request.session.get('admin_id')

    if not admin_id:
        return redirect('admin_login')

    feedback = get_object_or_404(
        Feedback,
        id=feedback_id
    )

    if request.method == "POST":

        feedback.admin_reply = request.POST.get(
            'admin_reply'
        )

        feedback.replied_at = timezone.now()

        feedback.save()

        return redirect(
            'reply_feedback_list'
        )

    return render(
        request,
        'reply_feedback.html',
        {
            'feedback': feedback
        }
    )



# =========================================================
# Notification
# =========================================================

def send_notification(request):
    if request.method == "POST":
        title = request.POST.get("title")
        message = request.POST.get("message")

        # Save in DB
        Notification.objects.create(
            title=title,
            message=message
        )

        # Get websocket layer
        channel_layer = get_channel_layer()

        # Send to all connected students
        async_to_sync(channel_layer.group_send)(
            "notifications",
            {
                "type": "send_notification",
                "message": message
            }
        )

        return redirect("admin_dashboard")

    return render(request, "send_notification.html")



@staff_member_required
def get_tutor_details(request, tutor_id):
    """Get tutor details for modal view"""
    
    tutor = get_object_or_404(Tutor, id=tutor_id)
    
    data = {
        'id': tutor.id,
        'name': tutor.name,
        'email': tutor.email,
        'phone': tutor.phone or 'N/A',
        'is_verified': tutor.is_verified,
        'joined_date': tutor.created_at.strftime('%b %d, %Y') if tutor.created_at else 'N/A',
        'qualification': tutor.qualification or 'N/A',
        'subject': tutor.subject or 'N/A',
        'experience': tutor.experience or 'N/A',
    }
    
    return JsonResponse(data)