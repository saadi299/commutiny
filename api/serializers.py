from django.core.exceptions import ValidationError as ModelValidationError
from rest_framework import serializers

from accounts.models import MemberProfile
from organizations.models import Campus
from timetables.models import ClassBlock


class CampusSerializer(serializers.ModelSerializer):
    class Meta:
        model = Campus
        fields = ["id", "name"]


class MeSerializer(serializers.ModelSerializer):
    """The member's own profile."""

    email = serializers.EmailField(source="user.email")
    organization = serializers.CharField(source="organization.name")
    campus = CampusSerializer()

    class Meta:
        model = MemberProfile
        fields = [
            "id",
            "first_name",
            "email",
            "organization",
            "campus",
            "role",
            "postal_area",
            "is_verified",
        ]
        read_only_fields = fields


class ClassBlockSerializer(serializers.ModelSerializer):
    """One of the member's classes. Follows the same rules as the website's form."""

    class Meta:
        model = ClassBlock
        fields = ["id", "course_code", "weekday", "start_time", "end_time", "campus"]
        extra_kwargs = {"campus": {"required": False}}

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        member = self.context["request"].member
        self.fields["campus"].queryset = Campus.objects.filter(organization=member.organization)

    def validate_course_code(self, value: str) -> str:
        return " ".join(value.split()).upper()

    def validate(self, data: dict) -> dict:
        member = self.context["request"].member
        block = self.instance or ClassBlock(profile=member, campus=member.campus)
        for name, value in data.items():
            setattr(block, name, value)
        if block.campus_id is None:
            raise serializers.ValidationError({"campus": "Choose a campus."})
        try:
            block.clean()
        except ModelValidationError as exc:
            raise serializers.ValidationError(exc.message_dict) from exc
        data.setdefault("campus", block.campus)
        return data


class MatchSerializer(serializers.Serializer):
    """A match, with the same limited details as the Matches page."""

    id = serializers.IntegerField(source="profile.pk")
    first_name = serializers.CharField(source="profile.first_name")
    role = serializers.CharField(source="profile.role")
    postal_area = serializers.CharField(source="profile.postal_area")
    campus = CampusSerializer(source="profile.campus")
    score = serializers.IntegerField()
    distance_km = serializers.SerializerMethodField()
    shared_days = serializers.ListField(child=serializers.IntegerField())
    rating = serializers.SerializerMethodField()

    def get_distance_km(self, match) -> int | None:
        return None if match.distance_km is None else round(match.distance_km)

    def get_rating(self, match) -> dict | None:
        return match.rating and {"average": match.rating[0], "count": match.rating[1]}
