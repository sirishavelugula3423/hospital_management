from django.urls import path
from . import views

urlpatterns = [
    # Admin
    path("admin/login/", views.login_admin),

    # Patients
    path("patients/", views.list_patients),
    path("patients/add/", views.add_patient),
    path("patients/<int:id>/", views.get_patient),

    # Approve/Reject
    path("patients/<int:id>/approve/", views.approve_patient),
    path("patients/<int:id>/reject/", views.reject_patient),

    # Approved/Rejected
    path("patients/approved/", views.approved_patients),
    path("patients/rejected/", views.rejected_patients),

    # Doctors
    path("doctors/", views.list_doctors),
    path("doctors/add/", views.add_doctor),

    # Assign Doctor  ✔ FIXED
    path("assign-doctor/", views.assign_doctor),

    # Patient Appointments
    path("appointments/patient/<int:patient_id>/", views.get_patient_appointments),

        path("appointments/add/", views.add_booking_appointment),
    path("appointments/all/", views.list_booking_appointments),
    path("doctors/add/", views.add_doctor),
# Booking appointments
path("booking/add/", views.add_booking_appointment),
path("booking/all/", views.list_booking_appointments),
path("appointments/", views.list_all_appointments),


]
