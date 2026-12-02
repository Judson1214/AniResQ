from unittest.mock import patch
from fastapi.testclient import TestClient

from main import app
from auth import get_current_user, get_optional_user
from tests.fake_supabase import FakeSupabaseClient


CITIZEN_ID = "11111111-1111-1111-1111-111111111111"
OTHER_USER_ID = "22222222-2222-2222-2222-222222222222"
VET_1_ID = "33333333-3333-3333-3333-333333333331"
VET_2_ID = "33333333-3333-3333-3333-333333333332"
ADMIN_ID = "55555555-5555-5555-5555-555555555555"
ANIMAL_ID = "aaaaaaaa-aaaa-aaaa-aaaa-aaaaaaaaaaaa"


def _make_fake_db():
    return FakeSupabaseClient({
        "users": [
            {
                "id": CITIZEN_ID,
                "display_name": "Jane Citizen",
                "email": "citizen@test.com",
                "role": "CITIZEN",
                "is_disabled": False,
            },
            {
                "id": VET_1_ID,
                "display_name": "Dr. Far Vet",
                "email": "farvet@test.com",
                "role": "VET",
                "phone": "9999999991",
                "address": "100 Far Road",
                "bio": "General veterinary practice",
                "latitude": 13.50,
                "longitude": 80.50,
                "service_radius_km": 25,
                "is_disabled": False,
            },
            {
                "id": VET_2_ID,
                "display_name": "Dr. Near Vet",
                "email": "nearvet@test.com",
                "role": "VET",
                "phone": "9999999992",
                "address": "10 Near Street",
                "bio": "Emergency trauma care",
                "latitude": 13.08,
                "longitude": 80.27,
                "service_radius_km": 15,
                "is_disabled": False,
            },
            {
                "id": ADMIN_ID,
                "display_name": "System Admin",
                "email": "admin@test.com",
                "role": "ADMIN",
                "is_disabled": False,
            },
        ],
        "animals": [
            {
                "id": ANIMAL_ID,
                "name": "Bruno",
                "species": "DOG",
                "health_status": "INJURED",
                "adoption_status": "NOT_READY",
            }
        ],
        "vet_appointments": [],
        "notifications": [],
        "audit_logs": [],
    })


def test_get_accredited_vets_directory_and_haversine_sorting():
    fake = _make_fake_db()
    app.dependency_overrides[get_optional_user] = lambda: None
    try:
        with patch("routers.appointments.supabase", fake):
            client = TestClient(app)

            # Without coordinates
            res = client.get("/api/appointments/vets")
            assert res.status_code == 200
            vets = res.json()
            assert len(vets) == 2
            assert all(v["distanceKm"] is None for v in vets)

            # With coordinates near VET_2 (13.08, 80.27)
            res_geo = client.get("/api/appointments/vets", params={"latitude": 13.0827, "longitude": 80.2707})
            assert res_geo.status_code == 200
            sorted_vets = res_geo.json()
            assert sorted_vets[0]["id"] == VET_2_ID
            assert sorted_vets[0]["distanceKm"] < sorted_vets[1]["distanceKm"]
    finally:
        app.dependency_overrides.clear()


def test_booking_appointment_lifecycle_collision_and_vet_completion():
    fake = _make_fake_db()
    app.dependency_overrides[get_current_user] = lambda: {
        "uid": CITIZEN_ID,
        "email": "citizen@test.com",
        "display_name": "Jane Citizen",
        "role": "CITIZEN",
    }

    try:
        with patch("routers.appointments.supabase", fake), \
             patch("routers.notifications.supabase", fake), \
             patch("routers.audit.supabase", fake):
            client = TestClient(app)

            # 1. Reject invalid appointment type (422)
            bad_type = client.post(
                "/api/appointments/",
                json={
                    "vetId": VET_2_ID,
                    "petName": "Bruno",
                    "species": "DOG",
                    "appointmentDate": "2026-12-10",
                    "appointmentTime": "10:00",
                    "type": "INVALID_CAT",
                    "reason": "Limping on left leg",
                },
            )
            assert bad_type.status_code == 422

            # 2. Reject booking with non-VET user (404)
            non_vet = client.post(
                "/api/appointments/",
                json={
                    "vetId": CITIZEN_ID,
                    "petName": "Bruno",
                    "species": "DOG",
                    "appointmentDate": "2026-12-10",
                    "appointmentTime": "10:00",
                    "type": "ROUTINE_CHECKUP",
                    "reason": "Limping on left leg",
                },
            )
            assert non_vet.status_code == 404

            # 3. Successful booking (201)
            created = client.post(
                "/api/appointments/",
                json={
                    "vetId": VET_2_ID,
                    "petName": "Bruno",
                    "species": "DOG",
                    "animalId": ANIMAL_ID,
                    "appointmentDate": "2026-12-10",
                    "appointmentTime": "10:00",
                    "type": "RESCUE_EMERGENCY",
                    "reason": "Injured paw needing stitches",
                    "notes": "Found near market",
                },
            )
            assert created.status_code == 201, created.text
            app_obj = created.json()
            app_id = app_obj["id"]
            assert app_obj["status"] == "REQUESTED"
            assert app_obj["vetId"] == VET_2_ID
            assert len(fake.tables["notifications"]) == 1

            # 4. Double-booking same vet/date/time returns 409 Conflict
            dup = client.post(
                "/api/appointments/",
                json={
                    "vetId": VET_2_ID,
                    "petName": "Max",
                    "species": "DOG",
                    "appointmentDate": "2026-12-10",
                    "appointmentTime": "10:00",
                    "type": "ROUTINE_CHECKUP",
                    "reason": "Annual vaccine checkup",
                },
            )
            assert dup.status_code == 409

            # 5. Citizen lists own appointments
            cit_list = client.get("/api/appointments/")
            assert cit_list.status_code == 200
            assert len(cit_list.json()) == 1
            assert cit_list.json()[0]["vetName"] == "Dr. Near Vet"

            # 6. Unrelated user cannot confirm/modify appointment (403)
            app.dependency_overrides[get_current_user] = lambda: {
                "uid": OTHER_USER_ID,
                "email": "other@test.com",
                "role": "CITIZEN",
            }
            forbidden = client.patch(
                f"/api/appointments/{app_id}/status",
                json={"status": "CONFIRMED"},
            )
            assert forbidden.status_code == 403

            # 7. Vet lists clinic appointments and confirms + completes consultation
            app.dependency_overrides[get_current_user] = lambda: {
                "uid": VET_2_ID,
                "email": "nearvet@test.com",
                "role": "VET",
            }
            vet_list = client.get("/api/appointments/", params={"status": "REQUESTED"})
            assert vet_list.status_code == 200
            assert len(vet_list.json()) == 1

            # Invalid status 422
            bad_status = client.patch(
                f"/api/appointments/{app_id}/status",
                json={"status": "BOGUS"},
            )
            assert bad_status.status_code == 422

            # Missing appointment 404
            missing = client.patch(
                "/api/appointments/nonexistent-id/status",
                json={"status": "CONFIRMED"},
            )
            assert missing.status_code == 404

            # Confirm
            confirmed = client.patch(
                f"/api/appointments/{app_id}/status",
                json={"status": "CONFIRMED"},
            )
            assert confirmed.status_code == 200
            assert confirmed.json()["status"] == "CONFIRMED"

            # Complete with diagnosis & prescription -> cascades to animal health_status
            completed = client.patch(
                f"/api/appointments/{app_id}/status",
                json={
                    "status": "COMPLETED",
                    "diagnosis": "Clean laceration, sutured",
                    "prescriptions": "Amoxicillin 250mg BID for 5 days",
                    "notes": "Recheck in 7 days",
                },
            )
            assert completed.status_code == 200
            assert completed.json()["status"] == "COMPLETED"
            assert completed.json()["diagnosis"] == "Clean laceration, sutured"
            assert fake.tables["animals"][0]["health_status"] == "RECOVERING"

            # 8. Citizen cannot cancel an already completed appointment (400)
            app.dependency_overrides[get_current_user] = lambda: {
                "uid": CITIZEN_ID,
                "email": "citizen@test.com",
                "role": "CITIZEN",
            }
            cancel_completed = client.patch(
                f"/api/appointments/{app_id}/status",
                json={"status": "CANCELLED"},
            )
            assert cancel_completed.status_code == 400

            # 9. Admin can query appointments with vetId and bookedBy filters
            app.dependency_overrides[get_current_user] = lambda: {
                "uid": ADMIN_ID,
                "email": "admin@test.com",
                "role": "ADMIN",
            }
            admin_list = client.get("/api/appointments/", params={"vetId": VET_2_ID, "bookedBy": CITIZEN_ID})
            assert admin_list.status_code == 200
            assert len(admin_list.json()) == 1
    finally:
        app.dependency_overrides.clear()
