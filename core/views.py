from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import HttpResponse, HttpResponseRedirect
from .models import Student, Course, Enrollment, Attendance, Grade, Assignment, Notification, TimetableEntry
from .forms import StudentRegistrationForm, AssignmentUploadForm, SignUpForm
from django.urls import reverse
import calendar
from datetime import date, datetime
import io
from reportlab.pdfgen import canvas
from django.http import FileResponse
import csv
from django.db import models
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth import login as auth_login


def index(request):
    courses = Course.objects.all()[:8]
    return render(request, 'core/index.html', {'courses': courses})

def signup(request):
    if request.method == 'POST':
        form = UserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            auth_login(request, user)  # Auto-login after registration
            messages.success(request, "Your account has been created successfully!")
            return redirect('login')  # Change 'home' to your dashboard/home page name
        else:
            messages.error(request, "Please correct the errors below.")
    else:
        form = UserCreationForm()
    return render(request, 'core/signup.html', {'form': form})

@login_required
def student_register(request):
    if request.method == 'POST':
        form = StudentRegistrationForm(request.POST, request.FILES)
        if form.is_valid():
            student = form.save()
            messages.success(request, 'Student registered')
            return redirect('core:student_list')
    else:
        form = StudentRegistrationForm()
    return render(request, 'core/student_register.html', {'form': form})

@login_required
def student_list(request):
    students = Student.objects.all()
    return render(request, 'core/student_list.html', {'students': students})

@login_required
def enroll_student(request, student_id):
    student = get_object_or_404(Student, pk=student_id)
    courses = Course.objects.exclude(enrollments__student=student)
    if request.method == 'POST':
        cids = request.POST.getlist('courses')
        for cid in cids:
            course = Course.objects.get(pk=cid)
            Enrollment.objects.get_or_create(student=student, course=course)
        messages.success(request, 'Enrolled successfully')
        return redirect('core:student_detail', student_id=student.id)
    return render(request, 'core/enroll.html', {'student': student, 'courses': courses})

@login_required
def student_detail(request, student_id):
    student = get_object_or_404(Student, pk=student_id)
    enrollments = student.enrollments.select_related('course')
    return render(request, 'core/student_detail.html', {'student': student, 'enrollments': enrollments})

@login_required
def attendance_calendar(request, course_id):
    course = get_object_or_404(Course, pk=course_id)
    today = date.today()
    cal = calendar.monthcalendar(today.year, today.month)
    # Build attendance map per student by date
    enrollments = Enrollment.objects.filter(course=course).select_related('student')
    attend_map = {}
    for e in enrollments:
        attend_map[e.student.id] = {att.date: att.present for att in e.attendances.filter(date__year=today.year, date__month=today.month)}
    if request.method == 'POST':
        # expected POST fields: enrollment_<id>_<YYYY-MM-DD> = on
        for e in enrollments:
            for day in range(1,32):
                try:
                    d = date(today.year, today.month, day)
                except ValueError:
                    continue
                key = f'enrollment_{e.id}_{d.isoformat()}'
                val = request.POST.get(key)
                att, created = Attendance.objects.get_or_create(enrollment=e, date=d, defaults={'present': bool(val)})
                if not created:
                    att.present = bool(val)
                    att.save()
        messages.success(request, 'Attendance saved')
        return redirect('core:attendance_calendar', course_id=course.id)
    return render(request, 'core/attendance_calendar.html', {'course': course, 'cal': cal, 'today': today, 'enrollments': enrollments, 'attend_map': attend_map})

@login_required
def gradebook(request, course_id):
    course = get_object_or_404(Course, pk=course_id)
    enrollments = Enrollment.objects.filter(course=course).select_related('student')
    if request.method == 'POST':
        # create grade for an enrollment
        e_id = request.POST.get('enrollment')
        title = request.POST.get('title')
        score = float(request.POST.get('score') or 0)
        max_score = float(request.POST.get('max_score') or 100)
        enrollment = Enrollment.objects.get(pk=e_id)
        Grade.objects.create(enrollment=enrollment, title=title, score=score, max_score=max_score)
        messages.success(request, 'Grade recorded')
        return redirect('core:gradebook', course_id=course.id)
    return render(request, 'core/gradebook.html', {'course': course, 'enrollments': enrollments})

@login_required
def teacher_dashboard(request):
    # simple analytics: counts and average grades per course
    courses = Course.objects.all()
    analytics = []
    for c in courses:
        enroll_count = Enrollment.objects.filter(course=c).count()
        grades = Grade.objects.filter(enrollment__course=c)
        avg = grades.aggregate(models.Avg('score'))['score__avg'] or 0
        analytics.append({'course': c, 'enroll_count': enroll_count, 'avg_score': avg})
    return render(request, 'core/teacher_dashboard.html', {'analytics': analytics})

@login_required
def timetable_view(request):
    entries = TimetableEntry.objects.select_related('course').order_by('weekday','start_time')
    by_day = {}
    for i in range(7):
        by_day[i] = entries.filter(weekday=i)
    return render(request, 'core/timetable.html', {'by_day': by_day})

@login_required
def upload_assignment(request):
    if request.method == 'POST':
        form = AssignmentUploadForm(request.POST, request.FILES)
        if form.is_valid():
            form.save()
            messages.success(request, 'Assignment uploaded')
            return redirect('core:assignment_list')
    else:
        form = AssignmentUploadForm()
    return render(request, 'core/upload_assignment.html', {'form': form})

@login_required
def assignment_list(request):
    assignments = Assignment.objects.all()
    return render(request, 'core/assignment_list.html', {'assignments': assignments})

@login_required
def notifications(request):
    notes = Notification.objects.filter(recipient=request.user).order_by('-created_at')
    return render(request, 'core/notifications.html', {'notes': notes})

@login_required
def export_students_csv(request):
    # simple CSV export
    response = HttpResponse(content_type='text/csv')
    response['Content-Disposition'] = 'attachment; filename="students.csv"'
    writer = csv.writer(response)
    writer.writerow(['registration_no','first_name','last_name','email'])
    for s in Student.objects.all():
        writer.writerow([s.registration_no, s.first_name, s.last_name, s.email])
    return response

@login_required
def export_course_pdf(request, course_id):
    course = get_object_or_404(Course, pk=course_id)
    buffer = io.BytesIO()
    p = canvas.Canvas(buffer)
    p.drawString(100, 800, f"Course Report: {course.code} - {course.title}")
    y = 760
    enrolls = Enrollment.objects.filter(course=course).select_related('student')
    for e in enrolls:
        p.drawString(80, y, f"{e.student.registration_no} - {e.student.first_name} {e.student.last_name}")
        y -= 20
        if y < 40:
            p.showPage()
            y = 800
    p.save()
    buffer.seek(0)
    return FileResponse(buffer, as_attachment=True, filename=f'{course.code}_report.pdf')
