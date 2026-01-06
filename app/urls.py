from django.urls import path
from rest_framework_simplejwt.views import TokenRefreshView
from .views import (
    login_page,
    register_page,
    login_api,
    register_api,
    doctor_list_api,
    patient_book_page,
    patient_dashboard,
    doctor_dashboard,
    book_appointment_api,
    doctor_appointments_api,
    delete_appointment_api,
    patient_appointments_api,
    patient_notifications_api,
    guest_login_api
)

urlpatterns = [
    path("", login_page),
    path("api/guest-login/", guest_login_api),
    path("api/patient/appointments/", patient_appointments_api),
    path("api/patient/notifications/", patient_notifications_api),
    path("login/", login_page),
    path("register/", register_page),
    path("patient/book/", patient_book_page),
    path("patient/dashboard/", patient_dashboard),
    path("doctor/dashboard/", doctor_dashboard),

    # auth APIs
    path("api/login/", login_api),
    path("api/register/", register_api),

    # JWT refresh (IMPORTANT)
    path("api/token/refresh/", TokenRefreshView.as_view()),

    # app APIs
    path("api/doctors/", doctor_list_api),
    path("api/patient/book/", book_appointment_api),
    path("api/doctor/appointments/", doctor_appointments_api),
    path("api/doctor/appointments/<int:pk>/delete/", delete_appointment_api),
]
