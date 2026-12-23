from django import forms

from carpools.feedback import MAX_COMMENT, NEGATIVE_KEYS, NEGATIVE_TAGS, POSITIVE_TAGS, split_tags
from carpools.models import Carpool, Rating


class SeatsForm(forms.Form):
    """How many riders fit in the driver's car."""

    seats = forms.IntegerField(
        min_value=1,
        max_value=Carpool.MAX_SEATS,
        widget=forms.NumberInput(
            attrs={"class": "mt-1 w-20 rounded-md border border-slate-300 px-3 py-1.5 text-sm"}
        ),
    )


class RatingForm(forms.ModelForm):
    good = forms.MultipleChoiceField(
        label="What went well?",
        choices=POSITIVE_TAGS,
        required=False,
        widget=forms.CheckboxSelectMultiple,
    )
    bad = forms.MultipleChoiceField(
        label="Anything wrong? (private)",
        choices=NEGATIVE_TAGS,
        required=False,
        widget=forms.CheckboxSelectMultiple,
    )

    class Meta:
        model = Rating
        fields = ["stars", "comment"]
        widgets = {
            "stars": forms.RadioSelect,
            "comment": forms.Textarea(attrs={"rows": 3, "maxlength": MAX_COMMENT}),
        }
        labels = {"comment": "Short comment (optional, private)"}
        help_texts = {"comment": "Only your organization's admins can read this."}

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["stars"].choices = Rating.STARS  # no empty choice
        chosen = split_tags(self.instance.tags) if self.instance.pk else []
        self.fields["good"].initial = [t for t in chosen if t not in NEGATIVE_KEYS]
        self.fields["bad"].initial = [t for t in chosen if t in NEGATIVE_KEYS]

    def clean_comment(self) -> str:
        return " ".join(self.cleaned_data["comment"].split())

    def save(self, commit: bool = True) -> Rating:
        self.instance.tags = ",".join(self.cleaned_data["good"] + self.cleaned_data["bad"])
        return super().save(commit)
