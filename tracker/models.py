from django.conf import settings
from django.core.exceptions import ValidationError
from django.db import models


class SleepLog(models.Model):
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="sleep_logs",
    )
    start_time = models.DateTimeField()
    end_time = models.DateTimeField()
    quality = models.PositiveSmallIntegerField(
        choices=[(i, str(i)) for i in range(1, 6)],
        null=True,
        blank=True,
        help_text="Rate your sleep quality from 1 (poor) to 5 (great)",
    )
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-start_time"]

    def clean(self):
        super().clean()
        if self.start_time and self.end_time:
            if self.end_time <= self.start_time:
                raise ValidationError("Wake-up time must be after bedtime.")

    @property
    def duration_hours(self):
        if self.start_time and self.end_time:
            diff = self.end_time - self.start_time
            return round(diff.total_seconds() / 3600, 2)
        return 0

    def __str__(self):
        return f"{self.user.email} — {self.start_time.strftime('%Y-%m-%d')} ({self.duration_hours} hrs)"
