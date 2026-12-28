import json
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render
from .forms import SleepLogForm
from .models import SleepLog


@login_required
def home(request):
    if request.method == "POST":
        form = SleepLogForm(request.POST, user=request.user)
        if form.is_valid():
            log = form.save(commit=False)
            log.user = request.user
            log.save()
            return redirect("home")
    else:
        form = SleepLogForm(user=request.user)

    logs = SleepLog.objects.filter(user=request.user)
    total_logs = logs.count()
    avg_hours = (
        round(sum(log.duration_hours for log in logs) / total_logs, 2)
        if total_logs > 0
        else 0
    )

    # Chart data: last 14 logs, reversed so oldest is on the left
    recent_logs = list(logs[:14])[::-1]
    chart_labels = [log.start_time.strftime("%b %d") for log in recent_logs]
    chart_data = [log.duration_hours for log in recent_logs]

    context = {
        "form": form,
        "logs": logs,
        "total_logs": total_logs,
        "avg_hours": avg_hours,
        "chart_labels": json.dumps(chart_labels),
        "chart_data": json.dumps(chart_data),
    }
    return render(request, "tracker/home.html", context)


@login_required
def delete_log(request, log_id):
    if request.method == "POST":
        log = get_object_or_404(SleepLog, id=log_id, user=request.user)
        log.delete()
    return redirect("home")
