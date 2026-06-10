from django.contrib.auth.models import User
from django.db.models import Q
from django.shortcuts import get_object_or_404
from rest_framework import generics, status, viewsets
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from offers_app.models import OfferDetail
from orders_app.models import Order

from .permissions import IsAdminUser, IsBusinessOwner, IsCustomerUser
from .serializers import OrderSerializer


class OrderViewSet(viewsets.ModelViewSet):
    """Manages order creation, visibility, and status updates."""

    queryset = Order.objects.all()
    serializer_class = OrderSerializer

    def get_permissions(self):
        if self.action == "create":
            return [IsCustomerUser()]
        if self.action in ["partial_update", "update"]:
            return [IsBusinessOwner()]
        if self.action == "destroy":
            return [IsAdminUser()]
        return [IsAuthenticated()]

    def get_queryset(self):
        user = self.request.user
        return Order.objects.filter(
            Q(customer_user=user) | Q(business_user=user)
        ).order_by("-created_at")

    def create(self, request):
        offer_detail = get_object_or_404(
            OfferDetail, pk=request.data.get("offer_detail_id")
        )
        order = Order.objects.create(
            customer_user=request.user,
            business_user=offer_detail.offer.user,
            title=offer_detail.title,
            revisions=offer_detail.revisions,
            delivery_time_in_days=offer_detail.delivery_time_in_days,
            price=offer_detail.price,
            features=offer_detail.features,
            offer_type=offer_detail.offer_type,
            status="in_progress",
        )
        return Response(self.get_serializer(order).data, status=status.HTTP_201_CREATED)

    def partial_update(self, request, *args, **kwargs):
        instance = self.get_object()
        if set(request.data.keys()) != {"status"}:
            return Response(
                {"detail": "Only the 'status' field can be updated."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        serializer = self.get_serializer(instance, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data, status=status.HTTP_200_OK)

    def update(self, request, *args, **kwargs):
        return self.partial_update(request, *args, **kwargs)


class OrderCountView(generics.GenericAPIView):
    """Returns the number of active orders for a business user."""

    permission_classes = [IsAuthenticated]

    def get(self, request, business_user_id):
        business_user = get_object_or_404(User, id=business_user_id)
        count = Order.objects.filter(
            business_user=business_user,
            status="in_progress",
        ).count()
        return Response({"order_count": count}, status=status.HTTP_200_OK)


class CompletedOrderCountView(generics.GenericAPIView):
    """Returns the number of completed orders for a business user."""

    permission_classes = [IsAuthenticated]

    def get(self, request, business_user_id):
        business_user = get_object_or_404(User, id=business_user_id)
        if (
            not hasattr(business_user, "profile")
            or business_user.profile.type != "business"
        ):
            return Response(
                {"detail": "Kein Geschaeftsnutzer mit dieser ID gefunden."},
                status=status.HTTP_404_NOT_FOUND,
            )
        count = Order.objects.filter(
            business_user=business_user,
            status="completed",
        ).count()
        return Response({"completed_order_count": count}, status=status.HTTP_200_OK)
