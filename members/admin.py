from django.contrib import admin
from .models import Patient, Doctor, Appointment


# -------------------- PATIENT ADMIN --------------------
class PatientAdmin(admin.ModelAdmin):
    list_display = ("id", "name", "email", "phone", "location", "blood_group", "age", "created_at")
    search_fields = ("name", "email", "phone")
    list_filter = ("blood_group", "location")
    ordering = ("-created_at",)


# -------------------- DOCTOR ADMIN --------------------
class DoctorAdmin(admin.ModelAdmin):
    list_display = ("id", "name", "specialization", "email", "phone")
    search_fields = ("name", "specialization")


# -------------------- APPOINTMENT ADMIN --------------------
class AppointmentAdmin(admin.ModelAdmin):
    list_display = ("id", "patient", "doctor", "date", "time", "status")
    list_filter = ("status", "date")
    search_fields = ("patient__name", "doctor__name")
    ordering = ("-date", "-time")


# Register models
admin.site.register(Patient, PatientAdmin)
admin.site.register(Doctor, DoctorAdmin)
admin.site.register(Appointment, AppointmentAdmin)
