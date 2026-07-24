from django.db import models
from django.utils import timezone


class Tutor(models.Model):
    name = models.CharField(max_length=100,)
    email = models.EmailField(unique=True)
    phone = models.CharField(max_length=15)
    role = models.CharField(max_length=100)
    academic_class = models.CharField(max_length=100, default="")
    address = models.TextField(blank=True, null=True)
    is_verified = models.BooleanField(default=False)
    certificate = models.FileField(upload_to='certificates/', blank=True, null=True)
    status = models.CharField(max_length=20, default="Pending")
    password = models.CharField(max_length=100)
    created_at = models.DateTimeField(default=timezone.now)

    def __str__(self):
        return self.name



class Slot(models.Model):
    tutor = models.ForeignKey(Tutor, on_delete=models.CASCADE)
    role = models.CharField(max_length=100)
    date = models.DateField()
    start_time = models.TimeField()
    end_time = models.TimeField()
    status = models.CharField(max_length=20, default="available")

    def __str__(self):
        return f"{self.role} - {self.date}"
    



# =========================================================
# WEEKEND EXAM (MAIN EXAM ENTITY)
# =========================================================

class WeekendExam(models.Model):

    tutor = models.ForeignKey("tutors.Tutor", on_delete=models.CASCADE, related_name="weekend_exams")
    # students = models.ManyToManyField(Student,blank=True,related_name="weekend_exams")
    students = models.ManyToManyField("main.Student",blank=True,related_name="weekend_exams")
    title = models.CharField(max_length=200)
    subject = models.CharField(max_length=100, null=True, blank=True)
    # academic_class = models.CharField(max_length=100)
    total_marks = models.IntegerField(default=10)  # fixed = 10 questions
    # start_time = models.DateTimeField(null=True, blank=True)
    # end_time = models.DateTimeField(null=True, blank=True)
    # duration_minutes = models.IntegerField(default=60)
    is_published = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.title


# =========================================================
# QUESTIONS (ONLY 10 ALLOWED LOGIC HANDLED IN VIEW)
# =========================================================
class WeekendQuestion(models.Model):
    exam = models.ForeignKey(WeekendExam, on_delete=models.CASCADE, related_name="questions")
    question_text = models.TextField()
    marks = models.IntegerField(default=1)

# =========================================================
# EXAM ATTEMPT (STUDENT SUBMISSION)
# =========================================================

class WeekendAttempt(models.Model):
    exam = models.ForeignKey(
        WeekendExam,
        on_delete=models.CASCADE,
        related_name="attempts"
    )
    student = models.ForeignKey("main.Student", on_delete=models.CASCADE)
    started_at = models.DateTimeField(auto_now_add=True)
    submitted_at = models.DateTimeField(null=True, blank=True)
    score = models.IntegerField(default=0)
    total = models.IntegerField(default=10)
    percentage = models.FloatField(default=0.0)
    status = models.CharField(max_length=20, default="ongoing")

    def __str__(self):
        return f"{self.student} - {self.exam}"


# =========================================================
# ANSWERS (AUTO MARKING SUPPORT)
# =========================================================

class WeekendAnswer(models.Model):

    attempt = models.ForeignKey("tutors.WeekendAttempt", on_delete=models.CASCADE)
    question = models.ForeignKey("tutors.WeekendQuestion", on_delete=models.CASCADE)
    selected_option = models.CharField(max_length=1)  # A/B/C/D

    is_correct = models.BooleanField(default=False)

    marks_obtained = models.IntegerField(default=0)


# =========================================================
# RESULT (FINAL OUTPUT AFTER SUBMIT)
# =========================================================

class WeekendResult(models.Model):

    attempt = models.ForeignKey( 
        WeekendAttempt,
        on_delete=models.CASCADE,
        null=True,
        blank=True
    )

    student = models.ForeignKey("main.Student", on_delete=models.CASCADE)
    exam = models.ForeignKey(WeekendExam, on_delete=models.CASCADE)

    total_marks = models.IntegerField(default=10)
    obtained_marks = models.IntegerField(default=0)

    percentage = models.FloatField(default=0.0)

    grade = models.CharField(max_length=10, blank=True, null=True)

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.student} - {self.exam}"


# =========================================================
# PERFORMANCE (AUTO GENERATED)
# =========================================================

class WeekendPerformance(models.Model):

    student = models.ForeignKey("main.Student", on_delete=models.CASCADE)

    exam = models.ForeignKey(WeekendExam, on_delete=models.CASCADE)

    weak_topics = models.TextField(blank=True, null=True)
    strong_topics = models.TextField(blank=True, null=True)

    accuracy = models.FloatField(default=0.0)

    created_at = models.DateTimeField(auto_now_add=True)


# =========================================================
# AUTO TIMETABLE GENERATION (BASED ON RESULT)
# =========================================================

class WeekendTimetable(models.Model):

    student = models.ForeignKey("main.Student", on_delete=models.CASCADE)

    exam = models.ForeignKey(WeekendExam, on_delete=models.CASCADE)

    title = models.CharField(max_length=200)

    # date = models.DateField()

    # start_time = models.TimeField(null=True, blank=True)
    # end_time = models.TimeField(null=True, blank=True)

    priority = models.CharField(
        max_length=20,
        default="normal"
    )  # low / normal / high based on result

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.title
    

# =========================================================
# resources 
# =========================================================


class KnowledgeBase(models.Model):

    tutor = models.ForeignKey(
        Tutor,
        on_delete=models.CASCADE
    )

    title = models.CharField(max_length=200)

    assigned_students = models.ManyToManyField(
        "main.Student",
        blank=True
    )

    created_at = models.DateTimeField(default=timezone.now)

    def __str__(self):
        return self.title


class RecordedClass(models.Model):
    knowledge = models.ForeignKey(
        KnowledgeBase,
        on_delete=models.CASCADE,
        related_name="videos"
    )

    title = models.CharField(max_length=200)
    video = models.FileField(
        upload_to="recorded_classes/"
    )

    created_at = models.DateTimeField(default=timezone.now)


class LearningLink(models.Model):
    knowledge = models.ForeignKey(
        KnowledgeBase,
        on_delete=models.CASCADE,
        related_name="links"
    )

    title = models.CharField(max_length=200)
    url = models.URLField()

    created_at = models.DateTimeField(default=timezone.now)


class PDFMaterial(models.Model):
    knowledge = models.ForeignKey(
        KnowledgeBase,
        on_delete=models.CASCADE,
        related_name="pdfs"
    )

    title = models.CharField(max_length=200)

    pdf = models.FileField(
        upload_to="pdf_materials/"
    )

    created_at = models.DateTimeField(default=timezone.now)

# =========================================================
# Chat
# =========================================================
