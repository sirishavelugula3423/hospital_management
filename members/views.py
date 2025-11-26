from rest_framework.decorators import api_view
from rest_framework.response import Response
from rest_framework import status, viewsets

from .models import (
    Patient, Doctor, Appointment,
    BookingAppointment, ConsultationList
)

from .serializers import (
    PatientSerializer,
    DoctorSerializer,
    AppointmentSerializer,
    BookingAppointmentSerializer,
    ConsultationListSerializer,
)


# ---------------------------
# ADMIN LOGIN
# ---------------------------
@api_view(["POST"])
def login_admin(request):
    email = request.data.get("email")
    password = request.data.get("password")

    if email == "admin@gmail.com" and password == "123456":
        return Response({"message": "Login Successful"}, status=200)

    return Response({"error": "Invalid Credentials"}, status=400)


# ---------------------------
# ADD PATIENT
# ---------------------------
@api_view(["POST"])
def add_patient(request):
    data = request.data.copy()

    if "report" in request.FILES:
        data["report"] = request.FILES["report"]

    serializer = PatientSerializer(data=data)

    if serializer.is_valid():
        serializer.save()
        return Response(serializer.data, status=201)

    return Response(serializer.errors, status=400)


# ---------------------------
# LIST PATIENTS
# ---------------------------
@api_view(["GET"])
def list_patients(request):
    pts = Patient.objects.all().order_by("-created_at")
    return Response(PatientSerializer(pts, many=True).data)


# ---------------------------
# GET SINGLE PATIENT
# ---------------------------
@api_view(["GET"])
def get_patient(request, id):
    try:
        p = Patient.objects.get(id=id)
        return Response(PatientSerializer(p).data)
    except Patient.DoesNotExist:
        return Response({"error": "Patient not found"}, status=404)


# ---------------------------
# APPROVE / REJECT PATIENT
# ---------------------------
@api_view(["POST"])
def approve_patient(request, id):
    try:
        p = Patient.objects.get(id=id)
        p.status = "APPROVED"
        p.save()
        return Response({"message": "Patient Approved"})
    except Patient.DoesNotExist:
        return Response({"error": "Patient not found"}, status=404)


@api_view(["POST"])
def reject_patient(request, id):
    try:
        p = Patient.objects.get(id=id)
        p.status = "REJECTED"
        p.save()
        return Response({"message": "Patient Rejected"})
    except Patient.DoesNotExist:
        return Response({"error": "Patient not found"}, status=404)


# ---------------------------
# APPROVED / REJECTED LIST
# ---------------------------
@api_view(["GET"])
def approved_patients(request):
    pts = Patient.objects.filter(status="APPROVED")
    return Response(PatientSerializer(pts, many=True).data)


@api_view(["GET"])
def rejected_patients(request):
    pts = Patient.objects.filter(status="REJECTED")
    return Response(PatientSerializer(pts, many=True).data)


# ---------------------------
# DOCTORS LIST + ADD
# ---------------------------
@api_view(["GET"])
def list_doctors(request):
    docs = Doctor.objects.all()
    return Response(DoctorSerializer(docs, many=True).data)


@api_view(["POST"])
def add_doctor(request):
    ser = DoctorSerializer(data=request.data)
    if ser.is_valid():
        ser.save()
        return Response(ser.data, status=201)
    return Response(ser.errors, status=400)


# ---------------------------
# ASSIGN DOCTOR
# ---------------------------
@api_view(["POST"])
def assign_doctor(request):
    p_id = request.data.get("patient_id")
    d_id = request.data.get("doctor_id")
    date = request.data.get("date")
    time = request.data.get("time")
    reason = request.data.get("reason", "General Checkup")

    if not (p_id and d_id and date and time):
        return Response({"error": "Missing fields"}, status=400)

    try:
        patient = Patient.objects.get(id=p_id)
        doctor = Doctor.objects.get(id=d_id)
    except:
        return Response({"error": "Invalid patient or doctor"}, status=404)

    appt = Appointment.objects.create(
        patient=patient,
        doctor=doctor,
        date=date,
        time=time,
        reason=reason,
        status="pending",
    )

    return Response(AppointmentSerializer(appt).data, status=201)


# ---------------------------
# LIST ALL APPOINTMENTS
# ---------------------------
@api_view(["GET"])
def list_all_appointments(request):
    appts = Appointment.objects.all().order_by("-created_at")
    return Response(AppointmentSerializer(appts, many=True).data)


# ---------------------------
# LIST APPOINTMENTS OF 1 PATIENT
# ---------------------------
@api_view(["GET"])
def get_patient_appointments(request, patient_id):
    appts = Appointment.objects.filter(patient_id=patient_id)
    return Response(AppointmentSerializer(appts, many=True).data)


# ---------------------------
# BOOKING
# ---------------------------
@api_view(["POST"])
def add_booking_appointment(request):
    ser = BookingAppointmentSerializer(data=request.data)
    if ser.is_valid():
        ser.save()
        return Response(ser.data, status=201)
    return Response(ser.errors, status=400)


@api_view(["GET"])
def list_booking_appointments(request):
    appts = BookingAppointment.objects.all().order_by("-created_at")
    return Response(BookingAppointmentSerializer(appts, many=True).data)


#consulation 
@api_view(["GET"])
def list_all_appointments(request):
    appts = BookingAppointment.objects.all().order_by("-created_at")
    return Response(BookingAppointmentSerializer(appts, many=True).data)
