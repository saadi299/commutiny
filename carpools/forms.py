from django import forms

from carpools.models import Carpool


class SeatsForm(forms.Form):
    """How many riders fit in the driver's car."""

    seats = forms.IntegerField(
        min_value=1,
        max_value=Carpool.MAX_SEATS,
        widget=forms.NumberInput(
            attrs={"class": "mt-1 w-20 rounded-md border border-slate-300 px-3 py-1.5 text-sm"}
        ),
    )
