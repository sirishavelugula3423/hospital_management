from django.contrib import admin
from .models import DoctorProfile

@admin.register(DoctorProfile)
class DoctorProfileAdmin(admin.ModelAdmin):
    list_display = ("doctor_id", "name", "specialization", "email", "phone", "age")
    search_fields = ("doctor_id", "name", "email", "specialization")
