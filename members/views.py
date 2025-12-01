# members/views.py
from rest_framework.decorators import api_view, parser_classes
from rest_framework.response import Response
from rest_framework.parsers import MultiPartParser, FormParser
from django.http import FileResponse
from django.shortcuts import get_object_or_404
from django.core.mail import send_mail
from django.conf import settings

import os
from fpdf import FPDF

from .models import Patient, Appointment
from .serializers import PatientSerializer, AppointmentSerializer

from doctorprofile.models import DoctorProfile
from .models import Appointment, PrescriptionHistory



# -------------------------
# PDF helper (prescription)
# -------------------------
def generate_prescription_pdf(prescription, patient_name, doctor_name, date, time):
    pdf = FPDF()
    pdf.add_page()
    pdf.set_font("Arial", size=12)

    pdf.cell(0, 10, f"Patient: {patient_name}", ln=True)
    pdf.cell(0, 10, f"Doctor: {doctor_name}", ln=True)
    pdf.cell(0, 10, f"Date: {date}", ln=True)
    pdf.cell(0, 10, f"Time: {time}", ln=True)
    pdf.ln(10)
    pdf.multi_cell(0, 10, f"Prescription:\n{prescription}")

    folder = "media/prescriptions"
    os.makedirs(folder, exist_ok=True)

    # make filename safe-ish
    safe_name = "".join(c for c in patient_name if c.isalnum() or c in (" ", "_")).rstrip()
    file_path = os.path.join(folder, f"{safe_name}_prescription.pdf")
    pdf.output(file_path)

    return file_path


# -------------------------
# PATIENT CRUD
# -------------------------
@api_view(["POST"])
@parser_classes([MultiPartParser, FormParser])
def add_patient(request):
    data = request.data.copy()
    if "report" in request.FILES:
        data["report"] = request.FILES["report"]

    serializer = PatientSerializer(data=data)
    if serializer.is_valid():
        serializer.save()
        return Response(serializer.data, status=201)
    return Response(serializer.errors, status=400)


@api_view(["GET"])
def list_patients(request):
    patients = Patient.objects.all().order_by("-created_at")
    return Response(PatientSerializer(patients, many=True).data)


@api_view(["GET"])
def get_patient(request, id):
    p = get_object_or_404(Patient, id=id)
    return Response(PatientSerializer(p).data)


# -------------------------
# APPROVE / REJECT PATIENT
# -------------------------
@api_view(["POST"])
def approve_patient(request, id):
    patient = get_object_or_404(Patient, id=id)
    patient.status = "APPROVED"
    patient.save()

    # optional: send email
    try:
        send_mail(
            subject="Appointment Approved",
            message=f"Hello {patient.name},\n\nYour appointment has been approved.\n\nThank you.",
            from_email=settings.DEFAULT_FROM_EMAIL if hasattr(settings, "DEFAULT_FROM_EMAIL") else "noreply@example.com",
            recipient_list=[patient.email] if patient.email else [],
            fail_silently=True,
        )
    except Exception:
        pass

    return Response({"message": "Patient approved & email sent"})


@api_view(["POST"])
def reject_patient(request, id):
    patient = get_object_or_404(Patient, id=id)
    patient.status = "REJECTED"
    patient.save()

    try:
        send_mail(
            subject="Appointment Cancelled",
            message=f"Hello {patient.name},\n\nYour appointment has been cancelled.\n\nThank you.",
            from_email=settings.DEFAULT_FROM_EMAIL if hasattr(settings, "DEFAULT_FROM_EMAIL") else "noreply@example.com",
            recipient_list=[patient.email] if patient.email else [],
            fail_silently=True,
        )
    except Exception:
        pass

    return Response({"message": "Patient rejected & email sent"})


@api_view(["GET"])
def list_approved_patients(request):
    pts = Patient.objects.filter(status="APPROVED")
    return Response(PatientSerializer(pts, many=True).data)


@api_view(["GET"])
def list_rejected_patients(request):
    pts = Patient.objects.filter(status="REJECTED")
    return Response(PatientSerializer(pts, many=True).data)


# -------------------------
# ASSIGN DOCTOR / APPOINTMENT
# -------------------------
@api_view(["POST"])
def assign_doctor(request):
    patient_id = request.data.get("patient_id")
    doctor_id = request.data.get("doctor_id")
    date = request.data.get("date")
    time = request.data.get("time")

    if not patient_id or not doctor_id or not date or not time:
        return Response({"error": "Missing fields"}, status=400)

    patient = get_object_or_404(Patient, id=patient_id)
    doctor = get_object_or_404(DoctorProfile, id=doctor_id)

    appt = Appointment.objects.create(
        patient=patient,
        doctor=doctor,
        date=date,
        time=time,
        status="assigned",
    )

    # return appt id so front-end can navigate to it
    return Response({"message": "Doctor assigned successfully", "appointment_id": appt.id}, status=201)


# -------------------------
# APPOINTMENTS
# -------------------------
@api_view(["GET"])
def all_appointments(request):
    appts = Appointment.objects.all().order_by("-id")
    return Response(AppointmentSerializer(appts, many=True).data)


@api_view(["GET"])
def get_patient_appointments(request, patient_id):
    appts = Appointment.objects.filter(patient_id=patient_id).order_by("-id")
    return Response(AppointmentSerializer(appts, many=True).data)


# -------------------------
# DOCTOR SIDE: assigned patients list
# -------------------------
@api_view(["GET"])
def doctor_patients(request, doctor_id):
    appts = Appointment.objects.filter(doctor_id=doctor_id).select_related("patient")
    data = [
        {
            "appointment_id": a.id,
            "patient_name": a.patient.name,
            "patient_phone": a.patient.phone,
            "problem": a.patient.description,
            "date": str(a.date),
            "time": str(a.time),
            "status": a.status,
        }
        for a in appts
    ]
    return Response(data)


# -------------------------
# PATIENT DETAILS (for doctor) - expects appointment id
# -------------------------
@api_view(["GET"])
def patient_details(request, id):
    appointment = get_object_or_404(Appointment, id=id)
    patient = appointment.patient

    data = {
        "name": patient.name,
        "age": patient.age,
        "problem": patient.description,
        "date": str(appointment.date),
        "time": str(appointment.time),
        "report": patient.report.url if getattr(patient, "report", None) else None,
        "prescription": appointment.prescription if appointment.prescription else "",
    }
    return Response(data)
    
@api_view(["GET"])
def appointment_details(request, appointment_id):
    appointment = get_object_or_404(Appointment, id=appointment_id)
    patient = appointment.patient

    data = {
        "appointment_id": appointment.id,
        "name": patient.name,
        "age": patient.age,
        "problem": patient.description,
        "date": str(appointment.date),
        "time": str(appointment.time),
        "report": patient.report.url if getattr(patient, "report", None) else None,
        "prescription": appointment.prescription if appointment.prescription else "",
    }
    return Response(data)




@api_view(["POST"])
def save_prescription(request, id):
    appointment = get_object_or_404(Appointment, id=id)
    prescription_text = request.data.get("prescription", "")

    appointment.prescription = prescription_text
    appointment.status = "completed"
    appointment.save()

    # Save history
    PrescriptionHistory.objects.create(
        appointment=appointment,
        patient=appointment.patient,
        doctor=appointment.doctor,
        prescription_text=prescription_text,
    )

    return Response({"message": "Prescription saved"})


# -------------------------
# DOWNLOAD PRESCRIPTION (appointment id)
# -------------------------
@api_view(["GET"])
def download_prescription(request, appointment_id):
    appointment = get_object_or_404(Appointment, id=appointment_id)

    if not appointment.prescription:
        return Response({"error": "No prescription found"}, status=400)

    file_path = generate_prescription_pdf(
        appointment.prescription,
        appointment.patient.name,
        appointment.doctor.name,
        str(appointment.date),
        str(appointment.time),
    )

    if not os.path.exists(file_path):
        return Response({"error": "File generation failed"}, status=500)

    return FileResponse(open(file_path, "rb"), as_attachment=True, filename=f"{appointment.patient.name}_prescription.pdf")


# -------------------------
# SIMPLE ADMIN LOGIN
# -------------------------
@api_view(["POST"])
def login_admin(request):
    if request.data.get("email") == "admin@gmail.com" and request.data.get("password") == "123456":
        return Response({"message": "Login Successful"})
    return Response({"error": "Invalid Credentials"}, status=400)



