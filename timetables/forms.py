from django import forms

from organizations.models import Campus
from timetables.csv_import import MAX_BYTES
from timetables.models import ClassBlock

INPUT = "mt-1 block w-full rounded-md border border-slate-300 px-3 py-2 text-sm"


class ClassBlockForm(forms.ModelForm):
    """Add or edit one of your classes. Campuses are limited to your organization."""

    class Meta:
        model = ClassBlock
        fields = ["course_code", "weekday", "start_time", "end_time", "campus"]
        labels = {"course_code": "Course code", "start_time": "Starts", "end_time": "Ends"}
        widgets = {
            "start_time": forms.TimeInput(attrs={"type": "time"}, format="%H:%M"),
            "end_time": forms.TimeInput(attrs={"type": "time"}, format="%H:%M"),
        }

    def __init__(self, *args, member, **kwargs):
        super().__init__(*args, **kwargs)
        self.instance.profile = member
        self.fields["campus"].queryset = Campus.objects.filter(
            organization=member.organization
        ).order_by("name")
        if not self.instance.pk and member.campus_id:
            self.fields["campus"].initial = member.campus_id
        for field in self.fields.values():
            field.widget.attrs.setdefault("class", INPUT)

    def clean_course_code(self) -> str:
        return " ".join(self.cleaned_data["course_code"].split()).upper()


class CopyDayForm(forms.Form):
    """Pick a day that has classes and the days to copy them onto."""

    from_weekday = forms.TypedChoiceField(label="Copy classes from", coerce=int)
    to_weekdays = forms.TypedMultipleChoiceField(
        label="Onto these days",
        choices=ClassBlock.WEEKDAYS,
        coerce=int,
        widget=forms.CheckboxSelectMultiple,
    )

    def __init__(self, *args, member, **kwargs):
        super().__init__(*args, **kwargs)
        days = sorted(
            set(ClassBlock.objects.filter(profile=member).values_list("weekday", flat=True))
        )
        names = dict(ClassBlock.WEEKDAYS)
        self.fields["from_weekday"].choices = [(d, names[d]) for d in days]
        self.fields["from_weekday"].widget.attrs["class"] = INPUT

    def clean(self):
        cleaned = super().clean()
        source, targets = cleaned.get("from_weekday"), cleaned.get("to_weekdays") or []
        if source is not None and targets and set(targets) == {source}:
            self.add_error("to_weekdays", "Choose at least one other day.")
        return cleaned


class ImportForm(forms.Form):
    file = forms.FileField(
        label="CSV file",
        widget=forms.ClearableFileInput(attrs={"class": INPUT, "accept": ".csv,text/csv"}),
    )

    def clean_file(self):
        file = self.cleaned_data["file"]
        if file.size > MAX_BYTES:
            raise forms.ValidationError("This file is too large for a timetable.")
        return file
