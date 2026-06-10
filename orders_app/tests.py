from django.contrib.auth.models import User
from django.test import override_settings
from rest_framework import status
from rest_framework.test import APITestCase

from offers_app.models import Offer, OfferDetail
from orders_app.models import Order
from reviews_app.models import Review


@override_settings(SECURE_SSL_REDIRECT=False)
class SecurityRegressionTests(APITestCase):
    def setUp(self):
        self.customer = self.create_user("customer", "customer")
        self.business = self.create_user("business", "business")
        self.other_business = self.create_user("other-business", "business")

        self.offer = Offer.objects.create(
            user=self.business,
            title="Safe offer",
            description="Original description",
        )
        self.offer_detail = OfferDetail.objects.create(
            offer=self.offer,
            title="Basic package",
            revisions=1,
            delivery_time_in_days=3,
            price=100,
            features=["Feature one"],
            offer_type="basic",
        )
        self.order = Order.objects.create(
            customer_user=self.customer,
            business_user=self.business,
            title=self.offer_detail.title,
            revisions=self.offer_detail.revisions,
            delivery_time_in_days=self.offer_detail.delivery_time_in_days,
            price=self.offer_detail.price,
            features=self.offer_detail.features,
            offer_type=self.offer_detail.offer_type,
        )

    def create_user(self, username, profile_type):
        user = User.objects.create_user(username=username, password="testpass123")
        user.profile.type = profile_type
        user.profile.save()
        return user

    def test_anonymous_offer_create_is_rejected_without_server_error(self):
        response = self.client.post("/api/offers/", {}, format="json")
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_customer_cannot_create_offer(self):
        self.client.force_authenticate(self.customer)
        response = self.client.post(
            "/api/offers/",
            {
                "title": "Customer offer",
                "description": "Should not be allowed",
                "details": [],
            },
            format="json",
        )
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_order_put_cannot_change_snapshot_fields(self):
        self.client.force_authenticate(self.business)
        response = self.client.put(
            f"/api/orders/{self.order.id}/",
            {"status": "completed", "title": "Tampered title"},
            format="json",
        )
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.order.refresh_from_db()
        self.assertEqual(self.order.title, "Basic package")
        self.assertEqual(self.order.status, "in_progress")

    def test_other_business_cannot_update_order_status(self):
        self.client.force_authenticate(self.other_business)
        response = self.client.patch(
            f"/api/orders/{self.order.id}/",
            {"status": "completed"},
            format="json",
        )
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)
        self.order.refresh_from_db()
        self.assertEqual(self.order.status, "in_progress")

    def test_review_business_user_cannot_be_changed_after_create(self):
        review = Review.objects.create(
            business_user=self.business,
            reviewer=self.customer,
            rating=5,
            description="Great work",
        )
        self.client.force_authenticate(self.customer)
        response = self.client.patch(
            f"/api/reviews/{review.id}/",
            {"business_user": self.other_business.id},
            format="json",
        )
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        review.refresh_from_db()
        self.assertEqual(review.business_user, self.business)
