from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse


class RegisterViewTests(TestCase):
    def setUp(self):
        self.url = reverse("auth:register")

    def test_register_success(self):
        """Creates user, starts session, returns 201 with UserOut."""
        response = self.client.post(
            self.url,
            {
                "username": "alice",
                "password": "Str0ngP@ss!",
                "password_confirm": "Str0ngP@ss!",
            },
            content_type="application/json",
        )
        self.assertEqual(response.status_code, 201)
        data = response.json()
        self.assertEqual(data["username"], "alice")
        self.assertIn("id", data)
        self.assertTrue(data["is_authenticated"])

        user = User.objects.get(username="alice")
        self.assertTrue(user.check_password("Str0ngP@ss!"))
        self.assertEqual(int(self.client.session["_auth_user_id"]), user.pk)

    def test_register_sets_session_cookie(self):
        """Session cookie is present after registration."""
        response = self.client.post(
            self.url,
            {
                "username": "bob",
                "password": "Str0ngP@ss!",
                "password_confirm": "Str0ngP@ss!",
            },
            content_type="application/json",
        )
        self.assertEqual(response.status_code, 201)
        self.assertIn("sessionid", response.cookies)

    def test_register_duplicate_username(self):
        """Returns 400 when username is already taken."""
        User.objects.create_user(username="alice", password="oldpass123")
        response = self.client.post(
            self.url,
            {
                "username": "alice",
                "password": "Str0ngP@ss!",
                "password_confirm": "Str0ngP@ss!",
            },
            content_type="application/json",
        )
        self.assertEqual(response.status_code, 400)
        self.assertIn("username", response.json()["errors"])

    def test_register_password_mismatch(self):
        """Returns 400 when passwords do not match."""
        response = self.client.post(
            self.url,
            {
                "username": "charlie",
                "password": "Str0ngP@ss!",
                "password_confirm": "Different1!",
            },
            content_type="application/json",
        )
        self.assertEqual(response.status_code, 400)

    def test_register_weak_password(self):
        """Returns 400 when password fails Django validators."""
        response = self.client.post(
            self.url,
            {"username": "dave", "password": "1", "password_confirm": "1"},
            content_type="application/json",
        )
        self.assertEqual(response.status_code, 400)

    def test_register_missing_fields(self):
        """Returns 400 when required fields are missing."""
        response = self.client.post(
            self.url,
            {},
            content_type="application/json",
        )
        self.assertEqual(response.status_code, 400)

    def test_register_no_password_in_response(self):
        """Password hash must never appear in the response."""
        response = self.client.post(
            self.url,
            {
                "username": "eve",
                "password": "Str0ngP@ss!",
                "password_confirm": "Str0ngP@ss!",
            },
            content_type="application/json",
        )
        body = response.json()
        self.assertNotIn("password", body)


class LoginViewTests(TestCase):
    def setUp(self):
        self.url = reverse("auth:login")
        self.user = User.objects.create_user(username="alice", password="Str0ngP@ss!")

    def test_login_success(self):
        """Authenticates, creates session, returns 200 with UserOut."""
        response = self.client.post(
            self.url,
            {"username": "alice", "password": "Str0ngP@ss!"},
            content_type="application/json",
        )
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertEqual(data["username"], "alice")
        self.assertIn("id", data)
        self.assertTrue(data["is_authenticated"])

    def test_login_sets_session_cookie(self):
        """Session cookie is present after login."""
        response = self.client.post(
            self.url,
            {"username": "alice", "password": "Str0ngP@ss!"},
            content_type="application/json",
        )
        self.assertEqual(response.status_code, 200)
        self.assertIn("sessionid", response.cookies)

    def test_login_wrong_password(self):
        """Returns 401 for incorrect password."""
        response = self.client.post(
            self.url,
            {"username": "alice", "password": "wrongpass"},
            content_type="application/json",
        )
        self.assertEqual(response.status_code, 401)
        self.assertEqual(response.json()["detail"], "Invalid username or password.")

    def test_login_unknown_user(self):
        """Returns 401 with same message for non-existent user (no user enumeration)."""
        response = self.client.post(
            self.url,
            {"username": "nobody", "password": "whatever"},
            content_type="application/json",
        )
        self.assertEqual(response.status_code, 401)
        self.assertEqual(response.json()["detail"], "Invalid username or password.")

    def test_login_same_error_message_for_bad_user_and_bad_password(self):
        """Error message is identical whether the username exists or not."""
        resp_bad_user = self.client.post(
            self.url,
            {"username": "nobody", "password": "x"},
            content_type="application/json",
        )
        resp_bad_pass = self.client.post(
            self.url,
            {"username": "alice", "password": "wrong"},
            content_type="application/json",
        )
        self.assertEqual(resp_bad_user.json()["detail"], resp_bad_pass.json()["detail"])

    def test_login_no_session_on_failure(self):
        """No session is created when credentials are invalid."""
        response = self.client.post(
            self.url,
            {"username": "alice", "password": "wrongpass"},
            content_type="application/json",
        )
        self.assertEqual(response.status_code, 401)
        self.assertNotIn("_auth_user_id", self.client.session)

    def test_login_replaces_session(self):
        """Re-login replaces the session for the new credentials."""
        User.objects.create_user(username="bob", password="B0bP@ss!")
        self.client.post(
            self.url,
            {"username": "alice", "password": "Str0ngP@ss!"},
            content_type="application/json",
        )
        self.assertEqual(int(self.client.session["_auth_user_id"]), self.user.pk)

        self.client.post(
            self.url,
            {"username": "bob", "password": "B0bP@ss!"},
            content_type="application/json",
        )
        bob = User.objects.get(username="bob")
        self.assertEqual(int(self.client.session["_auth_user_id"]), bob.pk)


class LogoutViewTests(TestCase):
    def setUp(self):
        self.url = reverse("auth:logout")
        self.user = User.objects.create_user(username="alice", password="Str0ngP@ss!")

    def test_logout_authenticated(self):
        """Clears session and returns 204."""
        self.client.login(username="alice", password="Str0ngP@ss!")
        response = self.client.post(self.url, content_type="application/json")
        self.assertEqual(response.status_code, 204)
        self.assertNotIn("_auth_user_id", self.client.session)

    def test_logout_anonymous_idempotent(self):
        """Returns 204 even when not logged in."""
        response = self.client.post(self.url, content_type="application/json")
        self.assertEqual(response.status_code, 204)


class MeViewTests(TestCase):
    def setUp(self):
        self.url = reverse("auth:me")
        self.user = User.objects.create_user(username="alice", password="Str0ngP@ss!")

    def test_me_authenticated(self):
        """Returns 200 and UserOut for a logged-in user."""
        self.client.login(username="alice", password="Str0ngP@ss!")
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertEqual(data["id"], self.user.pk)
        self.assertEqual(data["username"], "alice")
        self.assertTrue(data["is_authenticated"])

    def test_me_unauthenticated(self):
        """Returns 401 when not logged in."""
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, 401)

    def test_me_no_password_in_response(self):
        """Password hash must never appear in the response."""
        self.client.login(username="alice", password="Str0ngP@ss!")
        response = self.client.get(self.url)
        body = response.json()
        self.assertNotIn("password", body)


class FullFlowTests(TestCase):
    """End-to-end acceptance: register -> me -> logout -> me returns 401."""

    def test_register_me_logout_me(self):
        register_url = reverse("auth:register")
        me_url = reverse("auth:me")
        logout_url = reverse("auth:logout")

        response = self.client.post(
            register_url,
            {
                "username": "flowuser",
                "password": "Str0ngP@ss!",
                "password_confirm": "Str0ngP@ss!",
            },
            content_type="application/json",
        )
        self.assertEqual(response.status_code, 201)

        response = self.client.get(me_url)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["username"], "flowuser")

        response = self.client.post(logout_url, content_type="application/json")
        self.assertEqual(response.status_code, 204)

        response = self.client.get(me_url)
        self.assertEqual(response.status_code, 401)
