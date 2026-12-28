from datetime import datetime, timedelta
from django import forms
from django.core.exceptions import ValidationError
from django.utils import timezone
from .models import SleepLog


class SleepLogForm(forms.ModelForm):
    sleep_date = forms.DateField(widget=forms.DateInput(attrs={"type": "date"}))
    bedtime = forms.TimeField(widget=forms.TimeInput(attrs={"type": "time"}))
    wake_time = forms.TimeField(widget=forms.TimeInput(attrs={"type": "time"}))

    class Meta:
        model = SleepLog
        fields = ["quality", "notes"]

    def __init__(self, *args, user=None, **kwargs):
        super().__init__(*args, **kwargs)
        self.user = user

    def clean(self):
        cleaned_data = super().clean()
        date = cleaned_data.get("sleep_date")
        bedtime = cleaned_data.get("bedtime")
        wake_time = cleaned_data.get("wake_time")

        if date and bedtime and wake_time:
            start_dt = datetime.combine(date, bedtime)
            end_dt = datetime.combine(date, wake_time)

            # If wake time is earlier than or equal to bedtime, it crossed midnight
            if wake_time <= bedtime:
                end_dt += timedelta(days=1)

            start_aware = timezone.make_aware(start_dt)
            end_aware = timezone.make_aware(end_dt)

            # Store these so save() doesn't have to recalculate them
            cleaned_data["start_time"] = start_aware
            cleaned_data["end_time"] = end_aware

            if self.user:
                overlapping = SleepLog.objects.filter(
                    user=self.user,
                    start_time__lt=end_aware,
                    end_time__gt=start_aware,
                )
                # Exclude the current log if we are editing it later
                if self.instance.pk:
                    overlapping = overlapping.exclude(pk=self.instance.pk)

                if overlapping.exists():
                    raise ValidationError(
                        "This sleep log overlaps with an existing entry."
                    )

        return cleaned_data

    def save(self, commit=True):
        log = super().save(commit=False)
        log.start_time = self.cleaned_data["start_time"]
        log.end_time = self.cleaned_data["end_time"]
        if commit:
            log.save()
        return log