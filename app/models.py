from django.db import models
from django.contrib.auth.models import User


# 🔹 User Role Mapping
class UserProfile(models.Model):
    ROLE_CHOICES = (
        ('patient', 'Patient'),
        ('doctor', 'Doctor'),
    )

    user = models.OneToOneField(User, on_delete=models.CASCADE)
    role = models.CharField(max_length=10, choices=ROLE_CHOICES)

    def __str__(self):
        return f"{self.user.username} - {self.role}"


# 🔹 Doctor Model
class Doctor(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    specialization = models.CharField(max_length=100)

    def __str__(self):
        return f"Dr. {self.user.username}"


# 🔹 Patient Model
class Patient(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)

    def __str__(self):
        return self.user.username


class Appointment(models.Model):
    patient = models.ForeignKey(Patient, on_delete=models.CASCADE)
    doctor = models.ForeignKey(Doctor, on_delete=models.CASCADE)
    date = models.DateField()
    time = models.TimeField()

    is_cancelled = models.BooleanField(default=False)

    # 🔥 ADD THESE TWO FIELDS
    cancelled_by = models.CharField(
        max_length=10,
        choices=[
            ("doctor", "Doctor"),
            ("patient", "Patient"),
        ],
        null=True,
        blank=True
    )
    cancelled_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        unique_together = ['doctor', 'date', 'time']
        ordering = ['date', 'time']

    def __str__(self):
        return f"{self.patient} → {self.doctor} ({self.date} {self.time})"

# models.py
class Notification(models.Model):
    patient = models.ForeignKey(Patient, on_delete=models.CASCADE)
    message = models.TextField()
    is_read = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Notification for {self.patient.user.username}"

