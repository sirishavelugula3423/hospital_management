from django.urls import path
from . import views

urlpatterns = [
    # Appointment details for frontend payment page
    path("appointment/<int:appointment_id>/", views.appointment_details),

    # Doctor actions
    path("details/<int:id>/", views.patient_details),                  # ✅ FIXED
    path("save-prescription/<int:id>/", views.save_prescription),
    path("download-prescription/<int:appointment_id>/", views.download_prescription),

    # Patient CRUD
    path("patients/", views.list_patients),
    path("patients/add/", views.add_patient),
    path("patients/<int:id>/", views.get_patient),

    # Approve / Reject
    path("patients/<int:id>/approve/", views.approve_patient),
    path("patients/<int:id>/reject/", views.reject_patient),
    path("patients/approved/", views.list_approved_patients),
    path("patients/rejected/", views.list_rejected_patients),

    # Doctor patients & assignments
    path("doctor-patients/<int:doctor_id>/", views.doctor_patients),
    path("assign-doctor/", views.assign_doctor),

    # Appointments
    path("appointments/", views.all_appointments),
    path("appointments/patient/<int:patient_id>/", views.get_patient_appointments),
]
