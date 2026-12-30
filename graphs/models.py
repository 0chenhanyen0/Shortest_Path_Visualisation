from django.db import models

# Create your models here.


class Station(models.Model):
    station_name = models.CharField(max_length=150)
    zone = models.CharField(max_length=20, blank=True)
    station_id = models.CharField(max_length=11)
    latitude = models.FloatField()
    longitude = models.FloatField()
    is_interchange = models.BooleanField(default=False)

    def __str__(self):
        return self.name


class Connection(models.Model):
    source = models.ForeignKey(
        Station, on_delete=models.CASCADE, related_name="outgoing_connections"
    )

    target = models.ForeignKey(
        Station, on_delete=models.CASCADE, related_name="incoming_connections"
    )

    distance = models.FloatField()
    line = models.CharField(max_length=100)

    def __str__(self):
        return f"{self.source} -> {self.target}"
