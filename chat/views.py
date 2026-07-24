from django.http import HttpResponse
from django.shortcuts import render, redirect, get_object_or_404
from .models import ChatRoom, Message
from .forms import MessageForm
from tutors.models import Tutor
from main.models import Student



def open_chat(request, student_id):
    tutor_id = request.session.get('tutor_id')

    if not tutor_id:
        return redirect('tutor_login')

    tutor = get_object_or_404(Tutor, id=tutor_id)
    student = get_object_or_404(Student, id=student_id)

    if tutor.academic_class != student.academic_class:
        return HttpResponse("Access Denied")

    room, created = ChatRoom.objects.get_or_create(
        tutor=tutor,
        student=student
    )

    messages = Message.objects.filter(room=room).order_by("sent_at")

    if request.method == "POST":
        form = MessageForm(request.POST)
        if form.is_valid():
            msg = form.save(commit=False)
            msg.room = room

         
            msg.sender_name = tutor.name

            msg.save()
            return redirect("open_chat", student_id=student.id)
    else:
        form = MessageForm()

    return render(request, "chat_room.html", {
        "room": room,
        "messages": messages,
        "form": form,
        "student": student,
        "tutor": tutor,
        "sender_name": tutor.name
    })



def student_chat_list(request):
    tutor_id = request.session.get('tutor_id')

    if not tutor_id:
        return redirect('tutor_login')

    tutor = get_object_or_404(Tutor, id=tutor_id)

    students = Student.objects.filter(
        academic_class=tutor.academic_class
    )

    return render(request, "student_list.html", {
        "students": students
    })




def student_open_chat(request, tutor_id):
    student_id = request.session.get("student_id")

    if not student_id:
        return redirect("student_login")

    student = get_object_or_404(Student, id=student_id)
    tutor = get_object_or_404(Tutor, id=tutor_id)

    if tutor.academic_class != student.academic_class:
        return HttpResponse("Access Denied")

    room, created = ChatRoom.objects.get_or_create(
        tutor=tutor,
        student=student
    )

    messages = Message.objects.filter(room=room).order_by("sent_at")

    if request.method == "POST":
        form = MessageForm(request.POST)

        if form.is_valid():
            msg = form.save(commit=False)
            msg.room = room
            msg.sender_name = student.name
            msg.save()

            return redirect("student_open_chat", tutor_id=tutor.id)

    else:
        form = MessageForm()

    return render(request, "chat_room.html", {
        "room": room,
        "messages": messages,
        "student": student,
        "tutor": tutor,
        "form": form,
        "sender_name": student.name
    })




def tutor_list(request):
    student_id = request.session.get("student_id")

    if not student_id:
        return redirect("student_login")

    student = get_object_or_404(Student, id=student_id)

    tutors = Tutor.objects.filter(
        academic_class=student.academic_class
    )

    return render(request, "tutor_list.html", {
        "tutors": tutors
    })



# Add to your views.py

from channels.layers import get_channel_layer
from asgiref.sync import async_to_sync
from django.db.models.signals import post_save
from django.dispatch import receiver

@receiver(post_save, sender=Message)
def notify_new_message(sender, instance, created, **kwargs):
    """Send notification when a new message is created"""
    if created:
        channel_layer = get_channel_layer()
        room_id = instance.room.id
        
        # Send notification to the room group
        async_to_sync(channel_layer.group_send)(
            f'chat_{room_id}',
            {
                'type': 'chat_message',
                'message': instance.message,
                'sender_name': instance.sender_name,
            }
        )