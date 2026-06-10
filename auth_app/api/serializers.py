from django.contrib.auth.models import User
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError as DjangoValidationError
from django.db import transaction
from rest_framework import serializers


class RegistrationSerializer(serializers.ModelSerializer):
    """Validates registration data and creates a user with a matching profile type."""

    repeated_password = serializers.CharField(write_only=True)
    type = serializers.ChoiceField(choices=["customer", "business"], write_only=True)

    class Meta:
        model = User
        fields = ["username", "email", "password", "repeated_password", "type"]
        extra_kwargs = {"password": {"write_only": True}}

    def validate(self, data):
        """Check password confirmation, email uniqueness, and password strength."""

        if data["password"] != data["repeated_password"]:
            raise serializers.ValidationError(
                {"password": "Passwoerter stimmen nicht ueberein."}
            )
        if User.objects.filter(email=data["email"]).exists():
            raise serializers.ValidationError(
                {"email": "Diese E-Mail wird bereits verwendet."}
            )
        try:
            validate_password(data["password"])
        except DjangoValidationError as exc:
            raise serializers.ValidationError({"password": exc.messages})
        return data

    def create(self, validated_data):
        """Create the user and store the selected role on the generated profile."""

        with transaction.atomic():
            user_type = validated_data.pop("type")
            validated_data.pop("repeated_password")
            user = User.objects.create_user(**validated_data)
            user.profile.type = user_type
            user.profile.save()
            return user
