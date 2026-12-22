"""Forms for joining and managing a Commutiny account."""

import re

from django import forms
from django.contrib.auth import get_user_model, password_validation
from django.contrib.auth.forms import AuthenticationForm, PasswordResetForm, SetPasswordForm
from django.urls import reverse
from django.utils.html import format_html
from rest_framework.authtoken.models import Token

from accounts.interests import MAX_HOBBIES, MAX_HOBBY_LENGTH, hobby_list
from accounts.models import MemberProfile
from organizations.models import Campus
from organizations.services import organization_for_email

INPUT = "mt-1 block w-full rounded-md border border-slate-300 px-3 py-2 text-sm"


class SignUpForm(forms.Form):
    """Sign up with an organization email; the domain decides the organization."""

    first_name = forms.CharField(max_length=150, widget=forms.TextInput(attrs={"class": INPUT}))
    email = forms.EmailField(widget=forms.EmailInput(attrs={"class": INPUT}))
    password1 = forms.CharField(
        label="Password", strip=False, widget=forms.PasswordInput(attrs={"class": INPUT})
    )
    password2 = forms.CharField(
        label="Confirm password", strip=False, widget=forms.PasswordInput(attrs={"class": INPUT})
    )

    def clean_email(self) -> str:
        email = self.cleaned_data["email"].strip().lower()
        organization = organization_for_email(email)
        if organization is None:
            raise forms.ValidationError(
                format_html(
                    'This email domain is not supported yet. See the <a class="underline" '
                    'href="{}">supported organizations</a>.',
                    reverse("organizations:list"),
                )
            )
        if get_user_model().objects.filter(username__iexact=email).exists():
            raise forms.ValidationError("An account with this email already exists.")
        self.organization = organization
        return email

    def clean(self):
        cleaned = super().clean()
        p1, p2 = cleaned.get("password1"), cleaned.get("password2")
        if p1 and p2 and p1 != p2:
            self.add_error("password2", "The two passwords do not match.")
        elif p1:
            user = get_user_model()(
                username=cleaned.get("email", ""), first_name=cleaned.get("first_name", "")
            )
            try:
                password_validation.validate_password(p1, user)
            except forms.ValidationError as exc:
                self.add_error("password1", exc)
        return cleaned


class EmailLoginForm(AuthenticationForm):
    """Log in with your email address (stored lower-case as the username)."""

    def __init__(self, request=None, *args, **kwargs):
        super().__init__(request, *args, **kwargs)
        self.fields["username"].label = "Email"
        self.fields["username"].widget.attrs.update({"class": INPUT, "autocomplete": "email"})
        self.fields["password"].widget.attrs.update({"class": INPUT})

    def clean_username(self) -> str:
        return self.cleaned_data["username"].strip().lower()


class EmailPasswordResetForm(PasswordResetForm):
    """Ask for a reset link. The email is matched case-insensitively by Django."""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["email"].widget.attrs.update({"class": INPUT})

    def clean_email(self) -> str:
        return self.cleaned_data["email"].strip().lower()


class StyledSetPasswordForm(SetPasswordForm):
    """Choose a new password from a reset link, with the site's input styling."""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            field.widget.attrs.update({"class": INPUT})

    def save(self, commit=True):
        """A new password also ends any API access key, in case someone else had it."""
        user = super().save(commit)
        Token.objects.filter(user=user).delete()
        return user


class ProfileForm(forms.ModelForm):
    """Edit campus, role and home postal code. Campuses are limited to the own organization."""

    class Meta:
        model = MemberProfile
        fields = [
            "campus",
            "role",
            "home_postal_code",
            "phone",
            "program",
            "department",
            "hobbies",
            "cross_org",
        ]
        labels = {
            "home_postal_code": "Home postal code",
            "phone": "Phone (optional)",
            "program": "Program (optional)",
            "department": "Department or faculty (optional)",
            "hobbies": "Hobbies and interests (optional)",
        }
        help_texts = {
            "home_postal_code": "Only the first three characters are shown to others.",
            "phone": "Shown only to the driver or riders you share a carpool with.",
            "program": "For example Software Engineering. Shown to your matches.",
            "hobbies": f"Up to {MAX_HOBBIES}, separated by commas: hiking, chess, jazz.",
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["campus"].queryset = Campus.objects.filter(
            organization=self.instance.organization
        ).order_by("name")
        self.fields["campus"].required = True
        self.fields["home_postal_code"].required = True
        self.fields["phone"].widget.attrs.update({"type": "tel", "autocomplete": "tel"})
        if self.instance.organization.allow_cross_org:
            self.fields["cross_org"].widget.attrs["class"] = "mt-2 block h-4 w-4"
        else:
            del self.fields["cross_org"]
        for field in self.fields.values():
            field.widget.attrs.setdefault("class", INPUT)

    def clean_hobbies(self) -> str:
        hobbies = hobby_list(self.cleaned_data["hobbies"])
        if len(hobbies) > MAX_HOBBIES:
            raise forms.ValidationError(f"List up to {MAX_HOBBIES} hobbies.")
        if any(len(h) > MAX_HOBBY_LENGTH for h in hobbies):
            raise forms.ValidationError(f"Keep each hobby under {MAX_HOBBY_LENGTH} characters.")
        return ", ".join(hobbies)

    def clean_program(self) -> str:
        return " ".join(self.cleaned_data["program"].split())

    def clean_department(self) -> str:
        return " ".join(self.cleaned_data["department"].split())

    def clean_phone(self) -> str:
        """Accept any usual way of writing a Canadian number; store "416 555 0123"."""
        phone = self.cleaned_data["phone"].strip()
        if not phone:
            return ""
        digits = re.sub(r"[\s().+-]", "", phone)
        if len(digits) == 11 and digits.startswith("1"):
            digits = digits[1:]
        if not re.fullmatch(r"[2-9][0-9]{9}", digits):
            raise forms.ValidationError("Enter a 10-digit phone number, such as 416 555 0123.")
        return f"{digits[:3]} {digits[3:6]} {digits[6:]}"


class DeleteAccountForm(forms.Form):
    """Confirm account deletion by typing DELETE."""

    confirmation = forms.CharField(
        label='Type "DELETE" to confirm',
        widget=forms.TextInput(attrs={"class": INPUT, "placeholder": "DELETE"}),
    )

    def __init__(self, *args, **kwargs):
        user = kwargs.pop("user", None)
        if args and not hasattr(args[0], "getlist"):
            user = args[0]
            args = args[1:]
        self.user = user
        super().__init__(*args, **kwargs)

    def clean_confirmation(self) -> str:
        confirmation = self.cleaned_data.get("confirmation", "").strip()
        if confirmation != "DELETE":
            raise forms.ValidationError("Please type DELETE to confirm.")
        return confirmation
