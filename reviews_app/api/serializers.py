from rest_framework import serializers

from reviews_app.models import Review


class ReviewSerializer(serializers.ModelSerializer):
    """Validates ratings and keeps the reviewed business stable after creation."""

    rating = serializers.IntegerField(min_value=1, max_value=5)
    description = serializers.CharField()
    created_at = serializers.DateTimeField(
        format="%Y-%m-%dT%H:%M:%SZ",
        read_only=True,
    )
    updated_at = serializers.DateTimeField(
        format="%Y-%m-%dT%H:%M:%SZ",
        read_only=True,
    )

    class Meta:
        model = Review
        fields = [
            "id",
            "business_user",
            "reviewer",
            "rating",
            "description",
            "created_at",
            "updated_at",
        ]
        read_only_fields = ["reviewer", "created_at", "updated_at"]

    def validate(self, data):
        request = self.context.get("request")
        if (
            request
            and request.method in ["PUT", "PATCH"]
            and "business_user" in request.data
        ):
            raise serializers.ValidationError(
                {"business_user": "The reviewed business user cannot be changed."}
            )

        business_user = data.get("business_user")
        if business_user:
            if (
                not hasattr(business_user, "profile")
                or business_user.profile.type != "business"
            ):
                raise serializers.ValidationError(
                    {
                        "business_user": (
                            "Reviews can only be given to users with a business "
                            "profile."
                        )
                    }
                )
            if request and business_user == request.user:
                raise serializers.ValidationError("You cannot review yourself.")

        if request and request.method == "POST" and business_user:
            if Review.objects.filter(
                reviewer=request.user,
                business_user=business_user,
            ).exists():
                raise serializers.ValidationError(
                    "You have already submitted a review for this business user."
                )
        return data
