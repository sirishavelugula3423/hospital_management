from django.db import models

class DoctorProfile(models.Model):
    doctor_id = models.CharField(max_length=50, unique=True)
    name = models.CharField(max_length=100)
    specialization = models.CharField(max_length=100)

    email = models.EmailField(unique=True)
    password = models.CharField(max_length=255)

    age = models.IntegerField()
    phone = models.CharField(max_length=20)

    profile = models.ImageField(upload_to="doctor_profiles/", blank=True, null=True)

    def __str__(self):
        return self.name
