from rest_framework.decorators import api_view
from rest_framework.response import Response
from django.contrib.auth.hashers import check_password
from django.shortcuts import get_object_or_404
from django.http import FileResponse

from .models import DoctorProfile
from .serializers import DoctorProfileSerializer
from members.models import Appointment
from fpdf import FPDF
import os


# ----------------------------
# PDF GENERATOR
# ----------------------------
def generate_prescription_pdf(prescription, patient, doctor, date, time):
    pdf = FPDF()
    pdf.add_page()
    pdf.set_font("Arial", size=12)

    pdf.cell(0, 10, f"Patient: {patient}", ln=True)
    pdf.cell(0, 10, f"Doctor: {doctor}", ln=True)
    pdf.cell(0, 10, f"Date: {date}", ln=True)
    pdf.cell(0, 10, f"Time: {time}", ln=True)
    pdf.ln(10)
    pdf.multi_cell(0, 10, f"Prescription:\n{prescription}")

    folder = "media/prescriptions"
    os.makedirs(folder, exist_ok=True)

    file_path = f"{folder}/{patient}_prescription.pdf"
    pdf.output(file_path)

    return file_path


# ----------------------------
# ADD DOCTOR
# ----------------------------
@api_view(["POST"])
def add_doctor_profile(request):
    serializer = DoctorProfileSerializer(data=request.data)
    if serializer.is_valid():
        serializer.save()
        return Response({"message": "Doctor added successfully!"}, status=201)
    return Response(serializer.errors, status=400)


# ----------------------------
# LIST DOCTORS
# ----------------------------
@api_view(["GET"])
def get_all_doctor_profiles(request):
    doctors = DoctorProfile.objects.all().order_by("id")
    serializer = DoctorProfileSerializer(doctors, many=True)
    return Response(serializer.data)


# ----------------------------
# DELETE DOCTOR
# ----------------------------
@api_view(["DELETE"])
def delete_doctor_profile(request, id):
    doctor = get_object_or_404(DoctorProfile, id=id)
    doctor.delete()
    return Response({"message": "Doctor deleted"})


# ----------------------------
# UPDATE DOCTOR
# ----------------------------
@api_view(["PUT"])
def update_doctor_profile(request, id):
    doctor = get_object_or_404(DoctorProfile, id=id)
    serializer = DoctorProfileSerializer(doctor, data=request.data, partial=True)
    if serializer.is_valid():
        serializer.save()
        return Response({"message": "Updated", "data": serializer.data})
    return Response(serializer.errors, status=400)


# ----------------------------
# DOCTOR LOGIN
# ----------------------------
@api_view(["POST"])
def doctor_login(request):
    email = request.data.get("email")
    password = request.data.get("password")

    if not email or not password:
        return Response({"error": "Email and password required"}, status=400)

    try:
        doctor = DoctorProfile.objects.get(email=email)
    except DoctorProfile.DoesNotExist:
        return Response({"error": "Invalid email or password"}, status=400)

    # 🔥 CORRECT WAY: check hashed password
    from django.contrib.auth.hashers import check_password
    if not check_password(password, doctor.password):
        return Response({"error": "Invalid email or password"}, status=400)

    return Response({
        "doctor_id": doctor.id,
        "doctor_name": doctor.name,
    }, status=200)


# ----------------------------
# DOCTOR ASSIGNED PATIENTS
# ----------------------------
@api_view(["GET"])
def doctor_patients(request, id):
    appts = Appointment.objects.filter(doctor_id=id).select_related("patient")

    data = [
        {
            "appointment_id": a.id,
            "patient_name": a.patient.name,
            "problem": a.patient.description,
            "date": str(a.date),
            "time": str(a.time),
            "status": a.status,
        }
        for a in appts
    ]
    return Response(data)

@api_view(["GET"])
def list_doctors(request):
    docs = DoctorProfile.objects.all().order_by("id")
    data = [{"id": d.id, "name": d.name, "specialization": d.specialization} for d in docs]
    return Response(data)



# ----------------------------
# PATIENT DETAILS (Doctor View)
# ----------------------------
@api_view(["GET"])
def patient_details(request, id):
    appointment = get_object_or_404(Appointment, id=id)
    patient = appointment.patient

    return Response({
        "name": patient.name,
        "age": patient.age,
        "problem": patient.description,
        "date": str(appointment.date),
        "time": str(appointment.time),
        "report": patient.report.url if patient.report else None,
    })


# ----------------------------
# SAVE PRESCRIPTION
# ----------------------------
@api_view(["POST"])
def save_prescription(request, id):
    appointment = get_object_or_404(Appointment, id=id)
    prescription_text = request.data.get("prescription", "")

    appointment.prescription = prescription_text
    appointment.status = "completed"
    appointment.save()

    return Response({"message": "Prescription saved"})


# ----------------------------
# DOWNLOAD PRESCRIPTION
# ----------------------------
@api_view(["GET"])
def download_prescription(request, appointment_id):
    appointment = get_object_or_404(Appointment, id=appointment_id)

    if not appointment.prescription:
        return Response({"error": "No prescription found"}, status=400)

    file_path = generate_prescription_pdf(
        appointment.prescription,
        appointment.patient.name,
        appointment.doctor.name,
        appointment.date,
        appointment.time,
    )

    return FileResponse(
        open(file_path, "rb"),
        as_attachment=True,
        filename=f"{appointment.patient.name}_prescription.pdf"
    )
