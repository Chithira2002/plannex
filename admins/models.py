from django.utils import timezone

from django.db import models


class Admin(models.Model):

    name = models.CharField(max_length=100)
    email = models.EmailField(unique=True)
    password = models.CharField(max_length=100)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name
    


class Feedback(models.Model):

    student = models.ForeignKey(
        'main.Student',
        on_delete=models.CASCADE,
        related_name='feedbacks'
    )

    message = models.TextField()

    rating = models.IntegerField(
        default=5
    )

    admin_reply = models.TextField(
        blank=True,
        null=True
    )

    created_at = models.DateTimeField(
        default=timezone.now
    )

    replied_at = models.DateTimeField(
        blank=True,
        null=True
    )

    def __str__(self):
        return f"{self.student.name}"