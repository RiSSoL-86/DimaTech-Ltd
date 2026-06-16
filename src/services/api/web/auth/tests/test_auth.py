from app_settings import settings
from tests.factories import DEFAULT_PASSWORD


async def test_user_signup_creates_regular_user(client):
    response = await client.post(
        "/api/web/auth/user/signup/",
        json={"email": "fresh@example.com", "password": DEFAULT_PASSWORD},
    )
    assert response.status_code == 201
    body = response.json()
    assert body["role"] == "user"
    assert body["isSuperuser"] is False


async def test_signup_with_existing_email_conflicts(client, make_user):
    user = await make_user()
    response = await client.post(
        "/api/web/auth/user/signup/",
        json={"email": user.email, "password": DEFAULT_PASSWORD},
    )
    assert response.status_code == 409


async def test_admin_signup_requires_valid_api_key(client):
    body = {"email": "boss@example.com", "password": DEFAULT_PASSWORD}

    no_key = await client.post("/api/web/auth/admin/signup/", json=body)
    assert no_key.status_code == 403

    wrong_key = await client.post(
        "/api/web/auth/admin/signup/",
        headers={"API-KEY": "wrong"},
        json=body,
    )
    assert wrong_key.status_code == 403

    valid = await client.post(
        "/api/web/auth/admin/signup/",
        headers={"API-KEY": settings.security.admin_api_key},
        json=body,
    )
    assert valid.status_code == 201
    assert valid.json()["role"] == "admin"


async def test_signin_with_wrong_password_is_unauthorized(client, make_user):
    user = await make_user()
    response = await client.post(
        "/api/web/auth/signin/",
        json={"email": user.email, "password": "not-the-password"},
    )
    assert response.status_code == 401


async def test_refresh_rotates_and_invalidates_old_token(client, make_user):
    user = await make_user()
    pair = (
        await client.post(
            "/api/web/auth/signin/",
            json={"email": user.email, "password": DEFAULT_PASSWORD},
        )
    ).json()

    refreshed = await client.post(
        "/api/web/auth/refresh/",
        json={"refreshToken": pair["refreshToken"]},
    )
    assert refreshed.status_code == 200

    reused = await client.post(
        "/api/web/auth/refresh/",
        json={"refreshToken": pair["refreshToken"]},
    )
    assert reused.status_code == 401


async def test_logout_revokes_refresh_token(client, make_user):
    user = await make_user()
    pair = (
        await client.post(
            "/api/web/auth/signin/",
            json={"email": user.email, "password": DEFAULT_PASSWORD},
        )
    ).json()

    logout = await client.post(
        "/api/web/auth/logout/",
        json={"refreshToken": pair["refreshToken"]},
    )
    assert logout.status_code == 204

    after = await client.post(
        "/api/web/auth/refresh/",
        json={"refreshToken": pair["refreshToken"]},
    )
    assert after.status_code == 401
