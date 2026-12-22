from django import forms

from accounts.models import MemberProfile
from matching.models import MatchingPreference
from timetables.models import ClassBlock

INPUT = "mt-1 block w-full rounded-md border border-slate-300 px-3 py-2 text-sm"


class MatchFilterForm(forms.Form):
    """Narrow the Matches page (sent in the address, so a filtered page can be bookmarked)."""

    day = forms.TypedChoiceField(
        label="Shared day",
        required=False,
        coerce=int,
        empty_value=None,
        choices=[("", "Any day"), *ClassBlock.WEEKDAYS],
    )
    max_km = forms.TypedChoiceField(
        label="Distance",
        required=False,
        coerce=int,
        empty_value=None,
        choices=[("", "Any distance")]
        + [(km, f"Within {label}") for km, label in MatchingPreference.DISTANCE_CHOICES],
    )
    role = forms.ChoiceField(
        label="They are a",
        required=False,
        choices=[
            ("", "Rider or driver"),
            (MemberProfile.ROLE_DRIVER, "Can drive"),
            (MemberProfile.ROLE_RIDER, "Can ride"),
        ],
    )

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            field.widget.attrs["class"] = INPUT

    def filters(self) -> dict:
        """The chosen filters; values that make no sense are ignored."""
        self.is_valid()
        return {k: v for k, v in self.cleaned_data.items() if v not in (None, "")}


class MatchingPreferenceForm(forms.ModelForm):
    class Meta:
        model = MatchingPreference
        fields = ["max_distance_km", "tolerance_minutes", "min_shared_days"]
        labels = {
            "max_distance_km": "Longest distance between homes",
            "tolerance_minutes": "How far apart can your times be?",
            "min_shared_days": "Shared days per week",
        }
        help_texts = {
            "max_distance_km": "People whose location is unknown are hidden when you set a limit.",
            "tolerance_minutes": "Applies to both arriving and leaving.",
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["max_distance_km"].choices = [
            ("", "Any distance"),
            *MatchingPreference.DISTANCE_CHOICES,
        ]
        for field in self.fields.values():
            field.widget.attrs["class"] = INPUT
