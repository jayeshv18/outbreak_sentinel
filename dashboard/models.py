from django.db import models

class OutbreakEvent(models.Model):
    headline = models.TextField()
    location = models.CharField(max_length=255)
    lat = models.FloatField()
    lng = models.FloatField()
    keywords = models.CharField(max_length=500, blank=True, null=True)
    date_detected = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.location} - {self.headline[:30]}"
