from django import forms

from organizations.models import Campus

INPUT = "mt-1 block w-full rounded-md border border-slate-300 px-3 py-2 text-sm"


class CampusForm(forms.ModelForm):
    class Meta:
        model = Campus
        fields = ["name", "address", "postal_code", "lat", "lng"]
        labels = {"lat": "Latitude", "lng": "Longitude"}
        help_texts = {
            "name": "",
            "address": "",
            "postal_code": "For example M1C 1A4.",
            "lat": "For example 43.783900. Right-click the campus in an online map to copy it.",
            "lng": "For example -79.187400.",
        }

    def __init__(self, *args, organization, **kwargs):
        super().__init__(*args, **kwargs)
        self.instance.organization = organization
        for field in self.fields.values():
            field.widget.attrs["class"] = INPUT

    def clean_name(self) -> str:
        name = " ".join(self.cleaned_data["name"].split())
        same = Campus.objects.filter(organization=self.instance.organization, name__iexact=name)
        if same.exclude(pk=self.instance.pk).exists():
            raise forms.ValidationError("You already have a campus with this name.")
        return name

    def _limit(self, name: str, low: int, high: int):
        value = self.cleaned_data[name]
        if not low <= value <= high:
            raise forms.ValidationError(f"Enter a number between {low} and {high}.")
        return value

    def clean_lat(self):
        return self._limit("lat", 41, 84)  # Canada, south to north

    def clean_lng(self):
        return self._limit("lng", -142, -52)  # Canada, west to east
