from rest_framework import serializers

from offers_app.models import Offer, OfferDetail


class OfferDetailSerializer(serializers.ModelSerializer):
    """Returns compact links to offer detail tiers."""

    url = serializers.SerializerMethodField()

    class Meta:
        model = OfferDetail
        fields = ["id", "url"]

    def get_url(self, obj):
        request = self.context.get("request")
        view = self.context.get("view")
        path = f"/api/offerdetails/{obj.id}/"
        if view and view.__class__.__name__ == "OfferDetailView" and request:
            return request.build_absolute_uri(path)
        return path


class OfferDetailCreateSerializer(serializers.ModelSerializer):
    """Validates and serializes one offer tier."""

    class Meta:
        model = OfferDetail
        fields = [
            "id",
            "title",
            "revisions",
            "delivery_time_in_days",
            "price",
            "features",
            "offer_type",
        ]

    def validate_price(self, value):
        if value < 0:
            raise serializers.ValidationError("Price must not be negative.")
        return value

    def validate_delivery_time_in_days(self, value):
        if value < 1:
            raise serializers.ValidationError("Delivery time must be at least one day.")
        return value

    def validate_revisions(self, value):
        if value < -1:
            raise serializers.ValidationError("Revisions must be -1 or greater.")
        return value

    def validate_features(self, value):
        if not isinstance(value, list) or not value:
            raise serializers.ValidationError("At least one feature is required.")
        return value

    def to_representation(self, instance):
        data = super().to_representation(instance)
        data["price"] = int(float(data["price"])) if data.get("price") else 0
        data["revisions"] = int(data.get("revisions", 0))
        data["delivery_time_in_days"] = int(data.get("delivery_time_in_days", 0))
        return data


class OfferSerializer(serializers.ModelSerializer):
    """Serializes offers with calculated price and delivery-time metadata."""

    min_price = serializers.IntegerField(read_only=True)
    min_delivery_time = serializers.IntegerField(read_only=True)
    user_details = serializers.SerializerMethodField()
    details = OfferDetailSerializer(many=True, read_only=True)
    created_at = serializers.DateTimeField(
        format="%Y-%m-%dT%H:%M:%SZ",
        read_only=True,
    )
    updated_at = serializers.DateTimeField(
        format="%Y-%m-%dT%H:%M:%SZ",
        read_only=True,
    )
    image = serializers.SerializerMethodField()

    class Meta:
        model = Offer
        fields = [
            "id",
            "user",
            "title",
            "image",
            "description",
            "created_at",
            "updated_at",
            "details",
            "min_price",
            "min_delivery_time",
            "user_details",
        ]

    def get_user_details(self, obj):
        return {
            "first_name": obj.user.first_name,
            "last_name": obj.user.last_name,
            "username": obj.user.username,
        }

    def get_image(self, obj):
        if obj.image:
            return self.context["request"].build_absolute_uri(obj.image.url)
        return ""

    def to_representation(self, instance):
        representation = super().to_representation(instance)
        view = self.context.get("view")
        if view and view.__class__.__name__ == "OfferDetailView":
            representation.pop("user_details", None)
        return representation


class OfferCreateSerializer(serializers.ModelSerializer):
    """Creates offers with the required basic, standard, and premium tiers."""

    details = OfferDetailCreateSerializer(many=True)

    class Meta:
        model = Offer
        fields = ["id", "title", "image", "description", "details"]

    def validate_details(self, value):
        if len(value) != 3:
            raise serializers.ValidationError(
                "An offer must contain exactly 3 details (Basic, Standard, Premium)."
            )
        expected_types = {"basic", "standard", "premium"}
        submitted_types = {detail.get("offer_type") for detail in value}
        if submitted_types != expected_types:
            raise serializers.ValidationError(
                "Offer details must contain exactly one basic, one standard, and "
                "one premium tier."
            )
        return value

    def create(self, validated_data):
        details_data = validated_data.pop("details")
        offer = Offer.objects.create(**validated_data)
        for detail_data in details_data:
            OfferDetail.objects.create(offer=offer, **detail_data)
        return offer


class OfferUpdateSerializer(serializers.ModelSerializer):
    """Updates offer data and existing nested tiers."""

    details = OfferDetailCreateSerializer(many=True, required=False)

    class Meta:
        model = Offer
        fields = ["title", "image", "description", "details"]

    def update(self, instance, validated_data):
        details_data = validated_data.pop("details", None)
        for attr, value in validated_data.items():
            setattr(instance, attr, value)
        instance.save()

        if details_data is not None:
            for detail_item in details_data:
                detail_instance = OfferDetail.objects.filter(
                    offer=instance,
                    offer_type=detail_item.get("offer_type"),
                ).first()
                if detail_instance:
                    for attr, value in detail_item.items():
                        setattr(detail_instance, attr, value)
                    detail_instance.save()
        return instance
