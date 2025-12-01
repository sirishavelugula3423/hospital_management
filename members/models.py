from django.db import models
from doctorprofile.models import DoctorProfile


class Patient(models.Model):
    name = models.CharField(max_length=100)
    email = models.EmailField()
    phone = models.CharField(max_length=20)
    location = models.CharField(max_length=100)
    description = models.TextField()
    blood_group = models.CharField(max_length=10)
    age = models.IntegerField()
    report = models.FileField(upload_to="reports/", null=True, blank=True)
    status = models.CharField(max_length=20, default="PENDING")
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name


class Appointment(models.Model):
    patient = models.ForeignKey(Patient, on_delete=models.CASCADE)
    doctor = models.ForeignKey(DoctorProfile, on_delete=models.CASCADE)
    date = models.DateField()
    time = models.TimeField()
    status = models.CharField(max_length=20, default="assigned")


    prescription = models.TextField(null=True, blank=True)   # <-- keep this

    def __str__(self):
        # defensive: doctor/name existance
        doctor_name = getattr(self.doctor, "name", "Unknown")
        patient_name = getattr(self.patient, "name", "Unknown")
        return f"{patient_name} - {doctor_name}"


class BookingAppointment(models.Model):
    patient_name = models.CharField(max_length=100)
    doctor_name = models.CharField(max_length=100)
    date = models.DateField()
    time = models.TimeField()

    def __str__(self):
        return self.patient_name


class ConsultationList(models.Model):
    appointment = models.ForeignKey(Appointment, on_delete=models.CASCADE)
    notes = models.TextField()

    def __str__(self):
        return f"Consultation - {self.appointment.id}"

class Payment(models.Model):
    patient = models.ForeignKey(Patient, on_delete=models.CASCADE)
    appointment = models.ForeignKey(Appointment, on_delete=models.CASCADE, null=True, blank=True)
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    payment_date = models.DateTimeField(auto_now_add=True)
    status = models.CharField(max_length=20, default="PAID")

    def __str__(self):
        return f"{self.patient.name} - ₹{self.amount}"

class PrescriptionHistory(models.Model):
    appointment = models.ForeignKey(Appointment, on_delete=models.CASCADE)
    patient = models.ForeignKey(Patient, on_delete=models.CASCADE)
    doctor = models.ForeignKey(DoctorProfile, on_delete=models.CASCADE)

    prescription_text = models.TextField()
    saved_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Prescription History - {self.patient.name}"

