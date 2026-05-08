from django.contrib import admin
from . import models

# Register your models here.
admin.site.register(models.EmergencyContact)
admin.site.register(models.DisasterType)
admin.site.register(models.Checklist)
admin.site.register(models.RescueTeam)
admin.site.register(models.UserProfile)
admin.site.register(models.EmergencyRequest)
admin.site.register(models.EmergencyAssign)
admin.site.register(models.Camp)
admin.site.register(models.Notification)
admin.site.register(models.MissingPerson)
