# ---------- core/models.py ----------
from django.db import models
from django.contrib.auth import get_user_model
from django.utils import timezone

User = get_user_model()

class Student(models.Model):
    user = models.OneToOneField(User, null=True, blank=True, on_delete=models.SET_NULL)
    first_name = models.CharField(max_length=100)
    last_name = models.CharField(max_length=100)
    email = models.EmailField()
    registration_no = models.CharField(max_length=50, unique=True)
    profile_pic = models.ImageField(upload_to='students/', null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.registration_no} - {self.first_name} {self.last_name}"

class Course(models.Model):
    code = models.CharField(max_length=20, unique=True)
    title = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    credits = models.PositiveSmallIntegerField(default=3)

    def __str__(self):
        return f"{self.code} - {self.title}"

class Enrollment(models.Model):
    student = models.ForeignKey(Student, related_name='enrollments', on_delete=models.CASCADE)
    course = models.ForeignKey(Course, related_name='enrollments', on_delete=models.CASCADE)
    enrolled_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('student', 'course')

    def __str__(self):
        return f"{self.student} in {self.course}"

class Attendance(models.Model):
    enrollment = models.ForeignKey(Enrollment, related_name='attendances', on_delete=models.CASCADE)
    date = models.DateField()
    present = models.BooleanField(default=False)
    timestamp = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('enrollment', 'date')

    def __str__(self):
        return f"{self.enrollment} - {self.date} - {'P' if self.present else 'A'}"

class Grade(models.Model):
    enrollment = models.ForeignKey(Enrollment, related_name='grades', on_delete=models.CASCADE)
    title = models.CharField(max_length=200)
    score = models.FloatField()  # out of 100
    max_score = models.FloatField(default=100)
    created_at = models.DateTimeField(auto_now_add=True)

    def percentage(self):
        return (self.score / self.max_score) * 100 if self.max_score else 0

    def __str__(self):
        return f"{self.enrollment} - {self.title}: {self.score}/{self.max_score}"

class Assignment(models.Model):
    course = models.ForeignKey(Course, related_name='assignments', on_delete=models.CASCADE)
    title = models.CharField(max_length=255)
    description = models.TextField(blank=True)
    file = models.FileField(upload_to='assignments/')
    due_date = models.DateField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.course.code} - {self.title}"

class Notification(models.Model):
    recipient = models.ForeignKey(User, related_name='notifications', on_delete=models.CASCADE)
    message = models.TextField()
    link = models.CharField(max_length=255, blank=True)
    is_read = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"To {self.recipient}: {self.message[:40]}"

class TimetableEntry(models.Model):
    course = models.ForeignKey(Course, on_delete=models.CASCADE)
    weekday = models.PositiveSmallIntegerField(choices=[(i, d) for i, d in enumerate(['Mon','Tue','Wed','Thu','Fri','Sat','Sun'])])
    start_time = models.TimeField()
    end_time = models.TimeField()
    location = models.CharField(max_length=200, blank=True)

    def __str__(self):
        return f"{self.course.code} on {self.weekday} {self.start_time}-{self.end_time}"

