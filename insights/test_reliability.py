import json
from unittest.mock import patch

from django.contrib.auth.models import User
from django.test import TestCase

from .models import CongestionLog, Trip


class RouteApiValidationTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username="route-user", password="test-password-123")
        self.client.force_login(self.user)

    def test_rejects_non_finite_coordinates_before_calling_router(self):
        with patch("insights.views.get_routes") as router:
            response = self.client.post(
                "/api/route/",
                data=json.dumps({
                    "origin_lat": float("nan"),
                    "origin_lng": 78.4,
                    "dest_lat": 17.5,
                    "dest_lng": 78.5,
                }),
                content_type="application/json",
            )
        self.assertEqual(response.status_code, 400)
        router.assert_not_called()

    def test_rejects_out_of_range_coordinates(self):
        response = self.client.post(
            "/api/route/",
            data=json.dumps({
                "origin_lat": 91,
                "origin_lng": 78.4,
                "dest_lat": 17.5,
                "dest_lng": 78.5,
            }),
            content_type="application/json",
        )
        self.assertEqual(response.status_code, 400)

    @patch("insights.views.get_vehicle_multiplier", return_value=1.0)
    @patch("insights.views.get_road_condition_factor", return_value=0.0)
    @patch("insights.views.get_traffic_info", return_value={"factor": 1.0, "level": "light"})
    @patch("insights.views.compute_fastag_toll", side_effect=[
        (180.0, "fastag", []),
        (120.0, "fastag", []),
    ])
    @patch("insights.views.get_routes")
    def test_persists_recommended_alternative_without_creating_fake_observations(
        self, router, toll, traffic, road_factor, multiplier
    ):
        geometry_a = {"type": "LineString", "coordinates": [[78.0, 17.0], [78.1, 17.1]]}
        geometry_b = {"type": "LineString", "coordinates": [[78.0, 17.0], [78.2, 17.2]]}
        router.return_value = {
            "code": "Ok",
            "routes": [
                {"legs": [{"distance": 15000, "duration": 1200}], "geometry": geometry_a},
                {"legs": [{"distance": 10000, "duration": 600}], "geometry": geometry_b},
            ],
        }

        response = self.client.post(
            "/api/route/",
            data=json.dumps({
                "origin_lat": 17.0,
                "origin_lng": 78.0,
                "dest_lat": 17.2,
                "dest_lng": 78.2,
                "origin_name": "Origin",
                "dest_name": "Destination",
                "vehicle": "car",
            }),
            content_type="application/json",
        )

        self.assertEqual(response.status_code, 200)
        payload = response.json()
        self.assertTrue(payload["routes"][1]["recommended"])
        trip = Trip.objects.get(user=self.user)
        self.assertEqual(trip.distance_km, 10.0)
        self.assertEqual(trip.route_geometry, geometry_b)
        self.assertEqual(CongestionLog.objects.count(), 0)


class DatasetRefreshSafetyTests(TestCase):
    def test_failed_fastag_refresh_preserves_existing_snapshot(self):
        from io import StringIO
        from unittest.mock import patch

        from django.core.management import call_command

        from .datasets.fastag import _generate_monthly_data
        from .models import FASTagTransaction, TollPlaza

        plaza = TollPlaza.objects.create(
            plaza_id="KEEP001",
            name="Existing Plaza",
            state="Telangana",
            latitude=17.4,
            longitude=78.4,
        )
        FASTagTransaction.objects.create(
            plaza=plaza,
            fiscal_year="2024-25",
            month="April",
            vehicle_count=100,
            amount_collected="5000.00",
        )

        with patch(
            "insights.management.commands.seed_fastag.fastag.fetch_transactions_csv",
            return_value=[],
        ):
            call_command("seed_fastag", "--force", stdout=StringIO())

        self.assertTrue(TollPlaza.objects.filter(plaza_id="KEEP001").exists())
        self.assertEqual(FASTagTransaction.objects.filter(plaza=plaza).count(), 1)

    def test_synthetic_fastag_fixture_is_reproducible(self):
        from .datasets.fastag import _generate_monthly_data

        first = _generate_monthly_data("Example Plaza", 17.4, 78.4, "Telangana")
        second = _generate_monthly_data("Example Plaza", 17.4, 78.4, "Telangana")
        self.assertEqual(first, second)


class MobilityDashboardTests(TestCase):
    def test_dashboard_requires_authentication(self):
        response = self.client.get("/insights/")
        self.assertEqual(response.status_code, 302)
        self.assertIn("/login/", response.url)

    def test_authenticated_dashboard_renders(self):
        user = User.objects.create_user(username="dashboard-user", password="test-password-123")
        self.client.force_login(user)
        response = self.client.get("/insights/")
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "India mobility intelligence")
        self.assertContains(response, "Prototype data notice")


class RoadConditionApiValidationTests(TestCase):
    def setUp(self):
        user = User.objects.create_user(username="report-user", password="test-password-123")
        self.client.force_login(user)

    def test_invalid_condition_type_is_rejected(self):
        response = self.client.post(
            "/api/road-conditions/report/",
            data=json.dumps({
                "road_name": "Test Road",
                "lat": 17.4,
                "lng": 78.4,
                "condition_type": "made_up_condition",
                "severity": "high",
            }),
            content_type="application/json",
        )
        self.assertEqual(response.status_code, 400)
        from .models import RoadCondition
        self.assertEqual(RoadCondition.objects.count(), 0)

    def test_invalid_coordinates_are_rejected(self):
        response = self.client.post(
            "/api/road-conditions/report/",
            data=json.dumps({
                "road_name": "Test Road",
                "lat": 91,
                "lng": 78.4,
                "condition_type": "pothole",
                "severity": "high",
            }),
            content_type="application/json",
        )
        self.assertEqual(response.status_code, 400)


class ReadApiParameterValidationTests(TestCase):
    def setUp(self):
        user = User.objects.create_user(username="read-api-user", password="test-password-123")
        self.client.force_login(user)

    def test_trip_history_rejects_non_integer_pagination(self):
        response = self.client.get("/api/trips/?page=abc&per_page=5")
        self.assertEqual(response.status_code, 400)

    def test_trip_history_caps_page_size(self):
        response = self.client.get("/api/trips/?page=1&per_page=500")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["per_page"], 100)

    def test_road_condition_search_rejects_invalid_radius(self):
        response = self.client.get("/api/road-conditions/?lat=17.4&lng=78.4&radius=-1")
        self.assertEqual(response.status_code, 400)


    def test_road_condition_radius_is_measured_in_kilometres(self):
        from .models import RoadCondition

        RoadCondition.objects.create(
            road_name="Nearby Road",
            lat=17.401,
            lng=78.4,
            condition_type="pothole",
            severity="medium",
            status="reported",
        )
        response = self.client.get("/api/road-conditions/?lat=17.4&lng=78.4&radius=5")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.json()), 1)


class FastagFiscalYearFilterTests(TestCase):
    def test_calendar_year_filter_matches_fiscal_year_prefix(self):
        from .models import FASTagTransaction, TollPlaza

        user = User.objects.create_user(username="fastag-filter-user", password="test-password-123")
        self.client.force_login(user)
        plaza = TollPlaza.objects.create(
            plaza_id="FY2024-01",
            name="Fiscal Year Test Plaza",
            state="Telangana",
            latitude=17.4,
            longitude=78.4,
        )
        FASTagTransaction.objects.create(
            plaza=plaza,
            fiscal_year="2024-25",
            month="April",
            vehicle_count=123,
            amount_collected="4567.00",
        )
        response = self.client.get("/api/fastag/stats/?year=2024")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["total_volume"], 123)
