from django.urls import path
from . import views

urlpatterns = [
    path("add/", views.add_doctor_profile),
    path("all/", views.get_all_doctor_profiles),
    path("delete/<int:id>/", views.delete_doctor_profile),
    path("update/<int:id>/", views.update_doctor_profile),

    # Doctor Login
    path("login/", views.doctor_login),

    # Simple doctor list for dropdown
    path("doctors/", views.list_doctors),   # ✅ FIXED — this requires the view above

    # Doctor check patient details
    path("details/<int:id>/", views.patient_details),
    path("save-prescription/<int:id>/", views.save_prescription),
    path("download-prescription/<int:appointment_id>/", views.download_prescription),
]
