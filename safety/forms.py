from django import forms

from safety.models import Report

INPUT = "mt-1 block w-full rounded-md border border-slate-300 px-3 py-2 text-sm"


class ReportForm(forms.ModelForm):
    also_block = forms.BooleanField(required=False, label="Also block this person")

    class Meta:
        model = Report
        fields = ["reason", "details"]
        labels = {"reason": "What happened?", "details": "Details (optional)"}
        widgets = {
            "reason": forms.Select(attrs={"class": INPUT}),
            "details": forms.Textarea(attrs={"class": INPUT, "rows": 4}),
        }
