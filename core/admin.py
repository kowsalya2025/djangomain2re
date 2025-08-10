from django.contrib import admin
from .models import Student, Course, Enrollment, Attendance, Grade, Assignment, Notification, TimetableEntry

@admin.register(Student)
class StudentAdmin(admin.ModelAdmin):
    list_display = ('registration_no', 'first_name', 'last_name', 'email')
    search_fields = ('registration_no', 'first_name', 'last_name', 'email')

@admin.register(Course)
class CourseAdmin(admin.ModelAdmin):
    list_display = ('code', 'title', 'credits')
    search_fields = ('code', 'title')

admin.site.register(Enrollment)
admin.site.register(Attendance)
admin.site.register(Grade)
admin.site.register(Assignment)
admin.site.register(Notification)
admin.site.register(TimetableEntry)
