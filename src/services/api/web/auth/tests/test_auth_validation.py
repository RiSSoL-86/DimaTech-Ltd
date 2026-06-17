from tests.factories import DEFAULT_PASSWORD


async def test_signup_rejects_short_password(client):
    response = await client.post(
        "/api/web/auth/user/signup/",
        json={"email": "shorty@example.com", "password": "short"},
    )
    assert response.status_code == 422


async def test_signup_rejects_invalid_email(client):
    response = await client.post(
        "/api/web/auth/user/signup/",
        json={"email": "not-an-email", "password": DEFAULT_PASSWORD},
    )
    assert response.status_code == 422


async def test_protected_endpoint_rejects_malformed_token(client):
    response = await client.get(
        "/api/web/users/me",
        headers={"Authorization": "Bearer not.a.real.token"},
    )
    assert response.status_code == 401


async def test_signin_rejects_inactive_user(client, make_user):
    user = await make_user(is_active=False)
    response = await client.post(
        "/api/web/auth/signin/",
        json={"email": user.email, "password": DEFAULT_PASSWORD},
    )
    assert response.status_code == 401
