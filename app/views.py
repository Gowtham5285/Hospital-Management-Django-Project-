from datetime import timedelta, date as date_cls
from django.contrib.auth import authenticate
from django.utils.timezone import now
from django.contrib.auth.models import User
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework import status

from rest_framework_simplejwt.tokens import RefreshToken

from .models import Patient, Doctor, Appointment, UserProfile, Notification

from django.shortcuts import render
from rest_framework_simplejwt.tokens import AccessToken
from datetime import timedelta

@api_view(["POST"])
@permission_classes([AllowAny])
def guest_login_api(request):
    token = AccessToken()
    token["role"] = "guest"
    token.set_exp(lifetime=timedelta(minutes=30))

    return Response({
        "access": str(token),
        "role": "guest"
    })


@api_view(["GET"])
@permission_classes([IsAuthenticated])
def patient_appointments_api(request):

    if request.user.userprofile.role != "patient":
        return Response(
            {"error": "Only patients can view their appointments"},
            status=status.HTTP_403_FORBIDDEN
        )

    try:
        patient = Patient.objects.get(user=request.user)
    except Patient.DoesNotExist:
        return Response(
            {"error": "Patient profile not found"},
            status=status.HTTP_400_BAD_REQUEST
        )

    appointments = Appointment.objects.filter(
        patient=patient
    ).order_by("-date", "-time")

    data = [
        {
            "id": a.id,
            "doctor": a.doctor.user.username,
            "specialization": a.doctor.specialization,
            "date": a.date,
            "time": a.time.strftime("%H:%M"),
            "status": (
                "Cancelled by Doctor"
                if a.is_cancelled and a.cancelled_by == "doctor"
                else "Active"
            )
        }
        for a in appointments
    ]

    return Response(data, status=status.HTTP_200_OK)


def patient_book_page(request):
    return render(request, "patient/book_appointment.html")

@api_view(["GET"])
@permission_classes([IsAuthenticated])
def doctor_list_api(request):

    print("USER:", request.user)  # debug

    try:
        role = request.user.userprofile.role
    except Exception as e:
        return Response(
            {"error": "UserProfile missing"},
            status=403
        )

    if role not in ["patient", "doctor"]:
        return Response(status=403)

    doctors = Doctor.objects.select_related("user").all()

    return Response([
        {
            "id": d.id,
            "name": d.user.username,
            "specialization": d.specialization
        }
        for d in doctors
    ])



@api_view(["POST"])
@permission_classes([AllowAny])
def register_api(request):
    username = request.data.get("username")
    email = request.data.get("email")
    password = request.data.get("password")
    role = request.data.get("role")

    if not all([username, email, password, role]):
        return Response(
            {"error": "username, email, password and role are required"},
            status=status.HTTP_400_BAD_REQUEST
        )

    if role not in ["patient", "doctor"]:
        return Response(
            {"error": "role must be patient or doctor"},
            status=status.HTTP_400_BAD_REQUEST
        )

    if User.objects.filter(username=username).exists():
        return Response(
            {"error": "Username already exists"},
            status=status.HTTP_400_BAD_REQUEST
        )

    if User.objects.filter(email=email).exists():
        return Response(
            {"error": "Email already exists"},
            status=status.HTTP_400_BAD_REQUEST
        )

    user = User.objects.create_user(
        username=username,
        email=email,
        password=password
    )

    UserProfile.objects.create(
        user=user,
        role=role
    )

    if role == "patient":
        Patient.objects.create(user=user)

    if role == "doctor":
        Doctor.objects.create(user=user, specialization="General")

    return Response(
        {"message": "User registered successfully"},
        status=status.HTTP_201_CREATED
    )


def login_page(request):
    return render(request, "auth/login.html")

def register_page(request):
    return render(request, "auth/register.html")



@api_view(["POST"])
@permission_classes([AllowAny])
def login_api(request):
    username = request.data.get("username")
    password = request.data.get("password")

    if not username or not password:
        return Response(
            {"error": "Username and password required"},
            status=status.HTTP_400_BAD_REQUEST
        )

    user = authenticate(username=username, password=password)

    if not user:
        return Response(
            {"error": "Invalid credentials"},
            status=status.HTTP_401_UNAUTHORIZED
        )

    refresh = RefreshToken.for_user(user)

    return Response({
        "access": str(refresh.access_token),
        "refresh": str(refresh),
        "role": user.userprofile.role
    })


@api_view(["POST"])
@permission_classes([IsAuthenticated])
def book_appointment_api(request):

    # 🚫 BLOCK GUEST USERS (ADD THIS)
    if request.auth and request.auth.get("role") == "guest":
        return Response(
            {"error": "Guest users cannot book appointments"},
            status=status.HTTP_403_FORBIDDEN
        )

    # existing check (keep as is)
    if request.user.userprofile.role != "patient":
        return Response(
            {"error": "Only patients can book appointments"},
            status=status.HTTP_403_FORBIDDEN
        )

    try:
        patient = Patient.objects.get(user=request.user)
    except Patient.DoesNotExist:
        return Response(
            {"error": "Patient profile not found"},
            status=status.HTTP_400_BAD_REQUEST
        )

    doctor_id = request.data.get("doctor_id")
    date_str = request.data.get("date")
    time = request.data.get("time")

    if not all([doctor_id, date_str, time]):
        return Response(
            {"error": "doctor_id, date and time are required"},
            status=status.HTTP_400_BAD_REQUEST
        )

    try:
        doctor = Doctor.objects.get(id=doctor_id)
    except Doctor.DoesNotExist:
        return Response(
            {"error": "Invalid doctor selected"},
            status=status.HTTP_400_BAD_REQUEST
        )

    try:
        appointment_date = date_cls.fromisoformat(date_str)
    except ValueError:
        return Response(
            {"error": "Invalid date format (YYYY-MM-DD)"},
            status=status.HTTP_400_BAD_REQUEST
        )

    if appointment_date < now().date():
        return Response(
            {"error": "Cannot book appointment in the past"},
            status=status.HTTP_400_BAD_REQUEST
        )

    # 🗓 weekly consecutive booking check
    today = appointment_date
    week_start = today - timedelta(days=today.weekday())
    week_end = week_start + timedelta(days=6)

    weekly_appointments = Appointment.objects.filter(
        patient=patient,
        date__range=[week_start, week_end],
        is_cancelled=False
    ).order_by("date")

    dates = sorted({a.date for a in weekly_appointments} | {appointment_date})

    consecutive = max_consecutive = 1
    for i in range(1, len(dates)):
        if (dates[i] - dates[i - 1]).days == 1:
            consecutive += 1
            max_consecutive = max(max_consecutive, consecutive)
        else:
            consecutive = 1

    if max_consecutive > 3:
        return Response(
            {"error": "You cannot book more than 3 consecutive days in a week"},
            status=status.HTTP_400_BAD_REQUEST
        )

    # ⏰ doctor slot conflict check
    if Appointment.objects.filter(
        doctor=doctor,
        date=appointment_date,
        time=time,
        is_cancelled=False
    ).exists():
        return Response(
            {"error": "Doctor already has an appointment at this time"},
            status=status.HTTP_400_BAD_REQUEST
        )

    Appointment.objects.create(
        patient=patient,
        doctor=doctor,
        date=appointment_date,
        time=time
    )

    return Response(
        {"message": "Appointment booked successfully"},
        status=status.HTTP_201_CREATED
    )

@api_view(["GET"])
@permission_classes([IsAuthenticated])
def doctor_appointments_api(request):

    if request.user.userprofile.role != "doctor":
        return Response(
            {"error": "Only doctors can view appointments"},
            status=status.HTTP_403_FORBIDDEN
        )

    try:
        doctor = Doctor.objects.get(user=request.user)
    except Doctor.DoesNotExist:
        return Response(
            {"error": "Doctor profile not found"},
            status=status.HTTP_400_BAD_REQUEST
        )

    appointments = Appointment.objects.filter(
        doctor=doctor,
        is_cancelled=False
    ).order_by("date", "time")

    data = [
        {
            "id": a.id,
            "patient": a.patient.user.username,
            "date": a.date,
            "time": a.time
        }
        for a in appointments
    ]

    return Response(data)


from django.utils.timezone import now

@api_view(["DELETE"])
@permission_classes([IsAuthenticated])
def delete_appointment_api(request, pk):

    # 🚫 BLOCK GUEST USERS (ADD THIS FIRST)
    if request.auth and request.auth.get("role") == "guest":
        return Response(
            {"error": "Guest users cannot cancel appointments"},
            status=status.HTTP_403_FORBIDDEN
        )

    # existing doctor role check
    if request.user.userprofile.role != "doctor":
        return Response(
            {"error": "Only doctors can cancel appointments"},
            status=status.HTTP_403_FORBIDDEN
        )

    try:
        appointment = Appointment.objects.get(pk=pk)
    except Appointment.DoesNotExist:
        return Response(
            {"error": "Appointment not found"},
            status=status.HTTP_404_NOT_FOUND
        )

    if appointment.doctor.user != request.user:
        return Response(
            {"error": "You can cancel only your appointments"},
            status=status.HTTP_403_FORBIDDEN
        )

    # ✅ Cancel appointment
    appointment.is_cancelled = True
    appointment.cancelled_by = "doctor"
    appointment.cancelled_at = now()
    appointment.save()

    # 🔔 Patient acknowledgement
    Notification.objects.create(
        patient=appointment.patient,
        message=(
            f"Your appointment with Dr. {appointment.doctor.user.username} "
            f"on {appointment.date} at {appointment.time.strftime('%H:%M')} "
            f"was cancelled by the doctor."
        )
    )

    return Response(
        {"message": "Appointment cancelled successfully & patient notified"},
        status=status.HTTP_200_OK
    )

def patient_dashboard(request):
    return render(request, "patient/dashboard.html")

def doctor_dashboard(request):
    return render(request, "doctor/dashboard.html")

@api_view(["GET"])
@permission_classes([IsAuthenticated])
def patient_notifications_api(request):

    if request.user.userprofile.role != "patient":
        return Response(
            {"error": "Only patients can view notifications"},
            status=status.HTTP_403_FORBIDDEN
        )

    patient = Patient.objects.get(user=request.user)

    notifications = Notification.objects.filter(
        patient=patient
    ).order_by("-created_at")

    data = [
        {
            "id": n.id,
            "message": n.message,
            "is_read": n.is_read,
            "created_at": n.created_at,
        }
        for n in notifications
    ]

    return Response(data)
