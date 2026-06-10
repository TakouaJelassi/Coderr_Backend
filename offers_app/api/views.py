from django.db.models import Min
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework import filters, generics
from rest_framework.exceptions import PermissionDenied
from rest_framework.permissions import AllowAny, IsAuthenticated

from offers_app.api.filters import OfferFilter
from offers_app.models import Offer, OfferDetail

from .paginations import DefaultPagination
from .permissions import IsBusinessProfileOrReadOnly, IsOwnerOrReadOnly
from .serializers import (
    OfferCreateSerializer,
    OfferDetailCreateSerializer,
    OfferSerializer,
    OfferUpdateSerializer,
)


class OfferListCreateView(generics.ListCreateAPIView):
    """Lists public offers and restricts offer creation to business users."""

    pagination_class = DefaultPagination
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    search_fields = ["title", "description"]
    ordering_fields = ["updated_at", "min_price"]
    filterset_class = OfferFilter

    def get_permissions(self):
        if self.request.method == "POST":
            return [IsAuthenticated(), IsBusinessProfileOrReadOnly()]
        return [AllowAny()]

    def get_serializer_class(self):
        if self.request.method == "POST":
            return OfferCreateSerializer
        return OfferSerializer

    def get_queryset(self):
        return Offer.objects.annotate(
            min_price=Min("details__price"),
            min_delivery_time=Min("details__delivery_time_in_days"),
        ).order_by("-updated_at")

    def perform_create(self, serializer):
        if (
            not hasattr(self.request.user, "profile")
            or self.request.user.profile.type != "business"
        ):
            raise PermissionDenied("Nur Business-Profile duerfen Angebote erstellen.")
        serializer.save(user=self.request.user)


class OfferDetailView(generics.RetrieveUpdateDestroyAPIView):
    """Retrieves offers and restricts write access to the offer owner."""

    queryset = Offer.objects.annotate(
        min_price=Min("details__price"),
        min_delivery_time=Min("details__delivery_time_in_days"),
    ).all()

    def get_serializer_class(self):
        if self.request.method in ["PUT", "PATCH"]:
            return OfferUpdateSerializer
        return OfferSerializer

    def get_permissions(self):
        if self.request.method in ["PUT", "PATCH", "DELETE"]:
            return [IsAuthenticated(), IsOwnerOrReadOnly()]
        return [IsAuthenticated()]


class OfferDetailRetrieveView(generics.RetrieveAPIView):
    """Returns full data for a single offer tier."""

    queryset = OfferDetail.objects.all()
    serializer_class = OfferDetailCreateSerializer
    permission_classes = [IsAuthenticated]
