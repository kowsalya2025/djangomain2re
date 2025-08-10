from django.urls import path
from django.contrib.auth import views as auth_views
from . import views

app_name = 'core'

urlpatterns = [
    path('', views.index, name='index'),

    # Authentication
    path('signup/', views.signup, name='signup'),
    path('login/', auth_views.LoginView.as_view(template_name='core/login.html'), name='login'),
    path('logout/', auth_views.LogoutView.as_view(next_page='core:login'), name='logout'),

    # Student management
    path('students/register/', views.student_register, name='student_register'),
    path('students/', views.student_list, name='student_list'),
    path('students/<int:student_id>/', views.student_detail, name='student_detail'),
    path('students/<int:student_id>/enroll/', views.enroll_student, name='enroll_student'),

    # Course management
    path('courses/<int:course_id>/attendance/', views.attendance_calendar, name='attendance_calendar'),
    path('courses/<int:course_id>/gradebook/', views.gradebook, name='gradebook'),

    # Teacher
    path('teacher/dashboard/', views.teacher_dashboard, name='teacher_dashboard'),

    # Timetable
    path('timetable/', views.timetable_view, name='timetable'),

    # Assignments
    path('assignments/upload/', views.upload_assignment, name='upload_assignment'),
    path('assignments/', views.assignment_list, name='assignment_list'),

    # Notifications
    path('notifications/', views.notifications, name='notifications'),

    # Export
    path('export/students/csv/', views.export_students_csv, name='export_students_csv'),
    path('export/course/<int:course_id>/pdf/', views.export_course_pdf, name='export_course_pdf'),
]
