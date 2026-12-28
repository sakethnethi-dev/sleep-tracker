from django.contrib.auth.forms import UserCreationForm
from .models import UserData


class RegistrationForm(UserCreationForm):
    class Meta(UserCreationForm.Meta):
        model = UserData
        fields = ["email"]
