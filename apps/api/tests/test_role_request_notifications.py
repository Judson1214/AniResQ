from unittest.mock import patch, MagicMock
from fastapi.testclient import TestClient

from main import app
from auth import get_current_user
from tests.fake_supabase import FakeSupabaseClient


CITIZEN_ID = "11111111-1111-1111-1111-111111111111"
ADMIN_1_ID = "55555555-5555-5555-5555-555555555551"
ADMIN_2_ID = "55555555-5555-5555-5555-555555555552"


def test_request_shelter_role_notifies_all_admins_and_lists_in_operator_registry():
    fake = FakeSupabaseClient({
        "users": [
            {
                "id": CITIZEN_ID,
                "email": "citizen@test.com",
                "display_name": "Hope Animal Care",
                "role": "CITIZEN",
                "requested_role": None,
                "is_disabled": False,
                "bio": "",
            },
            {
                "id": ADMIN_1_ID,
                "email": "admin1@test.com",
                "display_name": "Admin One",
                "role": "ADMIN",
                "is_disabled": False,
            },
            {
                "id": ADMIN_2_ID,
                "email": "admin2@test.com",
                "display_name": "Admin Two",
                "role": "ADMIN",
                "is_disabled": False,
            },
        ],
        "notifications": [],
        "audit_logs": [],
    })

    app.dependency_overrides[get_current_user] = lambda: {
        "uid": CITIZEN_ID,
        "email": "citizen@test.com",
        "name": "Hope Animal Care",
        "role": "CITIZEN",
    }

    try:
        with patch("routers.users.supabase", fake), \
             patch("routers.notifications.supabase", fake), \
             patch("routers.audit.supabase", fake):
            client = TestClient(app)

            res = client.post(
                "/api/users/request-clearance",
                json={
                    "requestedRole": "SHELTER",
                    "idCardType": "Animal Shelter License",
                    "idCardNumber": "9876",
                },
            )
            assert res.status_code == 200, res.text
            body = res.json()
            assert body["requestedRole"] == "SHELTER"
            assert body["idCardLast4"] == "9876"
            assert body["idCardNumber"] is None

            # Verify ROLE_REQUEST notifications were inserted for both admins
            role_req_notifs = [
                n for n in fake.tables["notifications"]
                if n.get("type") == "ROLE_REQUEST"
            ]
            assert len(role_req_notifs) == 2
            assert {n["user_id"] for n in role_req_notifs} == {ADMIN_1_ID, ADMIN_2_ID}
            assert all("SHELTER" in n["title"] for n in role_req_notifs)
            assert all(n["related_entity_id"] == CITIZEN_ID for n in role_req_notifs)

            # Switch to Admin and check Operator Registry (?has_requested_role=true) and Notification bar
            app.dependency_overrides[get_current_user] = lambda: {
                "uid": ADMIN_1_ID,
                "email": "admin1@test.com",
                "name": "Admin One",
                "role": "ADMIN",
            }

            reg_res = client.get("/api/users", params={"has_requested_role": True})
            assert reg_res.status_code == 200, reg_res.text
            pending_ops = reg_res.json()
            assert len(pending_ops) == 1
            assert pending_ops[0]["id"] == CITIZEN_ID
            assert pending_ops[0]["requestedRole"] == "SHELTER"
            assert pending_ops[0]["idCardLast4"] == "9876"

            notif_res = client.get("/api/notifications/")
            assert notif_res.status_code == 200, notif_res.text
            admin_notifs = notif_res.json()
            assert any(n["type"] == "ROLE_REQUEST" and "SHELTER" in n["title"] for n in admin_notifs)
    finally:
        app.dependency_overrides.clear()


def test_request_clearance_fallback_when_id_card_last4_column_missing():
    """Simulates remote Cloud DB missing id_card_last4 (PostgreSQL 42703) and verifies fallback works."""
    fake = FakeSupabaseClient({
        "users": [
            {
                "id": CITIZEN_ID,
                "email": "citizen@test.com",
                "display_name": "Shelter Seeker",
                "role": "CITIZEN",
                "requested_role": None,
                "is_disabled": False,
                "bio": "",
            },
            {
                "id": ADMIN_1_ID,
                "email": "admin1@test.com",
                "display_name": "Admin One",
                "role": "ADMIN",
                "is_disabled": False,
            },
        ],
        "notifications": [],
        "audit_logs": [],
    })

    orig_table = fake.table

    class LegacySchemaTableProxy:
        def __init__(self, real_builder):
            self._real = real_builder
            self._has_last4_in_update = False

        def select(self, *args, **kwargs):
            self._real.select(*args, **kwargs)
            return self

        def update(self, data):
            if isinstance(data, dict) and "id_card_last4" in data:
                self._has_last4_in_update = True
            self._real.update(data)
            return self

        def __getattr__(self, item):
            attr = getattr(self._real, item)
            if callable(attr):
                def wrapper(*args, **kwargs):
                    res = attr(*args, **kwargs)
                    return self if res is self._real else res
                return wrapper
            return attr

        def execute(self):
            if self._has_last4_in_update:
                raise Exception("{'message': 'column users.id_card_last4 does not exist', 'code': '42703'}")
            return self._real.execute()

    def proxy_table(name):
        builder = orig_table(name)
        if name == "users":
            return LegacySchemaTableProxy(builder)
        return builder

    fake.table = proxy_table

    app.dependency_overrides[get_current_user] = lambda: {
        "uid": CITIZEN_ID,
        "email": "citizen@test.com",
        "name": "Shelter Seeker",
        "role": "CITIZEN",
    }

    try:
        with patch("routers.users.supabase", fake), \
             patch("routers.notifications.supabase", fake), \
             patch("routers.audit.supabase", fake):
            client = TestClient(app)

            res = client.post(
                "/api/users/request-clearance",
                json={
                    "requestedRole": "SHELTER",
                    "idCardType": "Animal Shelter License",
                    "idCardNumber": "AB1234",
                },
            )
            assert res.status_code == 200, res.text
            body = res.json()
            assert body["requestedRole"] == "SHELTER"
            assert body["idCardLast4"] == "1234"
            assert body["idCardNumber"] is None

            role_req_notifs = [n for n in fake.tables["notifications"] if n.get("type") == "ROLE_REQUEST"]
            assert len(role_req_notifs) == 1
            assert role_req_notifs[0]["user_id"] == ADMIN_1_ID
            assert "SHELTER" in role_req_notifs[0]["title"]
    finally:
        app.dependency_overrides.clear()
