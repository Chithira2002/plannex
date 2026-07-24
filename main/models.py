from django.db import models
from datetime import date
from django.utils import timezone



# =========================================================
# STUDENT
# =========================================================

class Student(models.Model):

    name = models.CharField(max_length=100)
    email = models.EmailField()
    phone = models.CharField(max_length=15)
    dob = models.DateField()

    is_minor = models.BooleanField(default=False)
    academic_tutor = models.ForeignKey('tutors.Tutor',on_delete=models.SET_NULL,null=True,blank=True)
    academic_class = models.CharField(max_length=100, default="")
    training_type = models.CharField(max_length=100)  
    certificate = models.FileField(upload_to='certificate/',blank=True,null=True)
    parent_name = models.CharField(max_length=100, blank=True, null=True)
    parent_phone = models.CharField(max_length=15, blank=True, null=True)
    parent_email = models.EmailField(blank=True, null=True)

    has_subscription = models.BooleanField(default=False)

    created_at = models.DateTimeField(default=timezone.now)

    def save(self, *args, **kwargs):
        today = date.today()
        age = today.year - self.dob.year - (
            (today.month, today.day) <
            (self.dob.month, self.dob.day)
        )
        self.is_minor = age < 18
        super().save(*args, **kwargs)

    def __str__(self):
        return self.name


# =========================================================
# PARENT
# =========================================================

class Parent(models.Model):
    name = models.CharField(max_length=100)
    email = models.EmailField(unique=True)
    phone = models.CharField(max_length=15)
    student = models.OneToOneField(
        Student,
        on_delete=models.CASCADE,
        related_name="parent_account"
    )

    def __str__(self):
        return f"{self.name} - Parent of {self.student.name}"

# =========================================================
# MESSAGE
# =========================================================

class Message(models.Model):

    sender = models.CharField(max_length=10)
    student = models.ForeignKey(Student, on_delete=models.CASCADE)
    text = models.TextField()
    created_at = models.DateTimeField(default=timezone.now)

    def __str__(self):
        return f"{self.sender} - {self.student.name}"


# =========================================================
# FEEDBACK
# =========================================================

class Feedback(models.Model):

    student = models.ForeignKey(
        Student,
        on_delete=models.CASCADE
    )

    message = models.TextField()

    rating = models.IntegerField()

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
        return f"{self.student.name} - {self.rating}"

# =========================================================
# GOALS
# =========================================================

class Goal(models.Model):

    student = models.ForeignKey(Student, on_delete=models.CASCADE)
    title = models.CharField(max_length=200)
    completed = models.BooleanField(default=False)

    def __str__(self):
        return self.title


# =========================================================
# BOOKING
# =========================================================

class Booking(models.Model):

    STATUS_CHOICES = (
        ('pending', 'Pending'),
        ('approved', 'Approved'),
        ('completed', 'Completed'),
        ('cancelled', 'Cancelled'),
    )

    student = models.ForeignKey(Student, on_delete=models.CASCADE)
    slot = models.ForeignKey('tutors.Slot', on_delete=models.CASCADE)

    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='pending'
    )

    booked_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.student.name} booked {self.slot}"


# =========================================================
# SUBJECT
# =========================================================

class Subject(models.Model):

    name = models.CharField(max_length=100)
    academic = models.CharField(max_length=100)

    def __str__(self):
        return self.name


# =========================================================
# TOPIC
# =========================================================

class Topic(models.Model):

    subject = models.ForeignKey(Subject, on_delete=models.CASCADE)
    name = models.CharField(max_length=100)

    def __str__(self):
        return self.name


# =========================================================
# MODULE
# =========================================================

class Module(models.Model):

    subject = models.CharField(max_length=100)
    module_name = models.CharField(max_length=200)
    academic_class = models.CharField(max_length=100)

    def __str__(self):
        return self.module_name


# =========================================================
# EXAM TYPES 
# =========================================================

class Exam(models.Model):

    EXAM_TYPE_CHOICES = (
        ('weekly', 'Weekly Exam'),
        ('chapter', 'Chapter Exam'),
        ('mock', 'Mock Exam'),
        ('practice', 'Practice Exam'),
        ('revision', 'Revision Exam'),
    )

    STATUS_CHOICES = (
        ('draft', 'Draft'),
        ('published', 'Published'),
        ('completed', 'Completed'),
    )

    tutor = models.ForeignKey(
        'tutors.Tutor',
        on_delete=models.CASCADE
    )
    # students = models.ManyToManyField(Student,blank=True)

    exam_name = models.CharField(max_length=200)

    exam_type = models.CharField(
        max_length=20,
        choices=EXAM_TYPE_CHOICES,
        default='weekly'
    )

    subject = models.CharField(max_length=100)

    academic_class = models.CharField(max_length=100)

    role = models.CharField(max_length=100)

    portion = models.TextField()

    exam_date = models.DateField()

    exam_time = models.TimeField()

    duration = models.IntegerField(default=30)

    total_marks = models.IntegerField(default=10)

    instructions = models.TextField(
        blank=True,
        null=True
    )

    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='published'
    )

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    def __str__(self):

        return self.exam_name


# =========================================================
# QUESTION BANK
# =========================================================

class QuestionBank(models.Model):

    QUESTION_TYPES = (
        ('mcq', 'MCQ'),
        ('2mark', '2 Mark'),
        ('5mark', '5 Mark'),
        ('10mark', '10 Mark'),
    )

    DIFFICULTY_CHOICES = (
        ('easy', 'Easy'),
        ('medium', 'Medium'),
        ('hard', 'Hard'),
    )

    academic = models.CharField(max_length=100)
    role = models.CharField(max_length=100)

    subject = models.ForeignKey(Subject, on_delete=models.CASCADE)
    topic = models.ForeignKey(Topic, on_delete=models.CASCADE)

    question_type = models.CharField(max_length=20, choices=QUESTION_TYPES)
    difficulty = models.CharField(max_length=20, choices=DIFFICULTY_CHOICES)

    question = models.TextField()

    option1 = models.CharField(max_length=255, blank=True, null=True)
    option2 = models.CharField(max_length=255, blank=True, null=True)
    option3 = models.CharField(max_length=255, blank=True, null=True)
    option4 = models.CharField(max_length=255, blank=True, null=True)

    correct_answer = models.TextField()
    marks = models.IntegerField(default=1)

    explanation = models.TextField(blank=True, null=True)

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.question[:50]


# =========================================================
# QUESTION (EXAM PAPERS)
# =========================================================

class Question(models.Model):

    QUESTION_TYPES = (
        ('mcq', 'MCQ'),
        ('2mark', '2 Mark'),
        ('5mark', '5 Mark'),
        ('10mark', '10 Mark'),
        ('text', 'Text'),
    )

    exam = models.ForeignKey(Exam, on_delete=models.CASCADE)

    question = models.TextField()

    option1 = models.CharField(max_length=200, blank=True, null=True)
    option2 = models.CharField(max_length=200, blank=True, null=True)
    option3 = models.CharField(max_length=200, blank=True, null=True)
    option4 = models.CharField(max_length=200, blank=True, null=True)

    correct_answer = models.CharField(max_length=200)
    marks = models.IntegerField(default=1)

    difficulty = models.CharField(max_length=20, default='medium')
    topic = models.CharField(max_length=100, blank=True, null=True)

    is_auto_generated = models.BooleanField(default=False)

    question_type = models.CharField(
        max_length=20,
        choices=QUESTION_TYPES,
        default='mcq'
    )

    def __str__(self):
        return self.question[:50]


# =========================================================
# STUDENT ANSWER
# =========================================================

class StudentAnswer(models.Model):

    student = models.ForeignKey(Student, on_delete=models.CASCADE)
    exam = models.ForeignKey(Exam, on_delete=models.CASCADE)
    question = models.ForeignKey(Question, on_delete=models.CASCADE)

    answer = models.TextField()
    is_correct = models.BooleanField(default=False)
    marks_obtained = models.IntegerField(default=0)

    submitted_at = models.DateTimeField(auto_now_add=True)


# =========================================================
# EXAM RESULT
# =========================================================

class ExamResult(models.Model):

    student = models.ForeignKey(Student, on_delete=models.CASCADE)
    exam = models.ForeignKey(Exam, on_delete=models.CASCADE)

    total_marks = models.IntegerField()
    obtained_marks = models.IntegerField()
    percentage = models.FloatField()

    feedback = models.TextField(blank=True, null=True)

    status = models.CharField(max_length=20, default='completed')
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.student.name} - {self.exam.exam_name}"


class WeekendAnswerSheet(models.Model):

    attempt = models.ForeignKey("tutors.WeekendAttempt", on_delete=models.CASCADE)
    question = models.ForeignKey("tutors.WeekendQuestion", on_delete=models.CASCADE)
    student_answer = models.TextField(blank=True, null=True)

    marks = models.IntegerField(null=True, blank=True)  # tutor gives later
    feedback = models.TextField(null=True, blank=True)

    is_evaluated = models.BooleanField(default=False)


# =========================================================
# Notification
# =========================================================


class Notification(models.Model):
    title = models.CharField(max_length=200)
    message = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.title



class Subscription(models.Model):
    student = models.OneToOneField(
        Student,
        on_delete=models.CASCADE
    )

    plan_name = models.CharField(
        max_length=100,
        default="Monthly Plan"
    )

    amount = models.IntegerField(default=399)

    is_first_subscription = models.BooleanField(default=True)

    start_date = models.DateField(
        null=True,
        blank=True
    )

    expiry_date = models.DateField(
        null=True,
        blank=True
    )

    is_active = models.BooleanField(default=False)

    razorpay_payment_id = models.CharField(
        max_length=200,
        blank=True,
        null=True
    )

    def __str__(self):
        return self.student.name
