from django.contrib import admin
from .models import (
    Patient, Appointment, BookingAppointment,
    ConsultationList, Payment, PrescriptionHistory
)

class PatientAdmin(admin.ModelAdmin):
    list_display = ("id", "name", "email", "phone", "status", "created_at")
    list_filter = ("status",)   # <-- helps viewing rejected

class AppointmentAdmin(admin.ModelAdmin):
    list_display = ("id", "patient", "doctor", "date", "time", "status")

class BookingAppointmentAdmin(admin.ModelAdmin):
    list_display = ("id", "patient_name", "doctor_name", "date", "time")

class ConsultationAdmin(admin.ModelAdmin):
    list_display = ("id", "appointment", "notes")


# --------------------------
# NEW ADMIN FOR PAYMENTS
# --------------------------
class PaymentAdmin(admin.ModelAdmin):
    list_display = ("id", "patient", "amount", "payment_date", "status")
    list_filter = ("status",)

# --------------------------
# NEW ADMIN FOR PRESCRIPTIONS
# --------------------------
class PrescriptionHistoryAdmin(admin.ModelAdmin):
    list_display = ("id", "patient", "doctor", "saved_at")
    search_fields = ("patient__name", "doctor__name")


admin.site.register(Patient, PatientAdmin)
admin.site.register(Appointment, AppointmentAdmin)
admin.site.register(BookingAppointment, BookingAppointmentAdmin)
admin.site.register(ConsultationList, ConsultationAdmin)

# NEW REGISTRATIONS
admin.site.register(Payment, PaymentAdmin)
admin.site.register(PrescriptionHistory, PrescriptionHistoryAdmin)
