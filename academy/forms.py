from django import forms
from django.contrib.auth import get_user_model
from django.contrib.auth.forms import UserCreationForm

from .models import ContactMessage, LessonProgress


class ContactMessageForm(forms.ModelForm):
    class Meta:
        model = ContactMessage
        fields = ("first_name", "last_name", "email", "phone", "message")
        widgets = {
            "first_name": forms.TextInput(attrs={"autocomplete": "given-name"}),
            "last_name": forms.TextInput(attrs={"autocomplete": "family-name"}),
            "email": forms.EmailInput(attrs={"autocomplete": "email"}),
            "phone": forms.TelInput(attrs={"autocomplete": "tel"}),
            "message": forms.Textarea(attrs={"rows": 5}),
        }


User = get_user_model()


class SignUpForm(UserCreationForm):
    first_name = forms.CharField(max_length=150, required=False)
    last_name = forms.CharField(max_length=150, required=False)
    email = forms.EmailField(max_length=254)

    class Meta(UserCreationForm.Meta):
        model = User
        fields = ("first_name", "last_name", "username", "email")

    def clean_email(self):
        email = self.cleaned_data["email"].strip().lower()
        if User.objects.filter(email__iexact=email).exists():
            raise forms.ValidationError("An account with this email address already exists.")
        return email


class PersonalNotesForm(forms.ModelForm):
    class Meta:
        model = LessonProgress
        fields = ("personal_notes",)
        widgets = {
            "personal_notes": forms.Textarea(
                attrs={
                    "rows": 8,
                    "maxlength": 10000,
                    "placeholder": "Write notes, questions, or reminders for this lesson...",
                }
            )
        }
