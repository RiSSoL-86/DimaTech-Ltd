from decimal import Decimal

from tests.factories import DEFAULT_PASSWORD


async def test_me_returns_self_with_accounts(
    client, regular_user, auth_header, make_account
):
    await make_account(regular_user, balance=Decimal("10"))
    response = await client.get(
        "/api/web/users/me", headers=auth_header(regular_user)
    )
    assert response.status_code == 200
    body = response.json()
    assert body["id"] == str(regular_user.id)
    assert len(body["accounts"]) == 1


async def test_update_me_changes_names_but_not_role(
    client, regular_user, auth_header
):
    response = await client.patch(
        "/api/web/users/me",
        headers=auth_header(regular_user),
        json={"firstName": "Ann", "lastName": "Lee", "role": "admin"},
    )
    assert response.status_code == 200
    body = response.json()
    assert body["fullName"] == "Ann Lee"
    assert body["role"] == "user"


async def test_regular_user_forbidden_on_admin_endpoints(
    client, regular_user, make_user, auth_header
):
    other = await make_user()
    headers = auth_header(regular_user)
    assert (
        await client.get("/api/web/users", headers=headers)
    ).status_code == 403
    assert (
        await client.get(f"/api/web/users/{other.id}", headers=headers)
    ).status_code == 403
    created = await client.post(
        "/api/web/users",
        headers=headers,
        json={"email": "blocked@example.com", "password": DEFAULT_PASSWORD},
    )
    assert created.status_code == 403


async def test_admin_can_list_and_create_users(
    client, admin_user, auth_header
):
    headers = auth_header(admin_user)
    assert (
        await client.get("/api/web/users", headers=headers)
    ).status_code == 200
    created = await client.post(
        "/api/web/users",
        headers=headers,
        json={
            "email": "made@example.com",
            "password": DEFAULT_PASSWORD,
            "firstName": "Made",
        },
    )
    assert created.status_code == 201


async def test_admin_can_update_and_delete_user(
    client, admin_user, make_user, auth_header
):
    target = await make_user()
    headers = auth_header(admin_user)

    updated = await client.patch(
        f"/api/web/users/{target.id}", headers=headers, json={"role": "admin"}
    )
    assert updated.status_code == 200
    assert updated.json()["role"] == "admin"

    deleted = await client.delete(
        f"/api/web/users/{target.id}", headers=headers
    )
    assert deleted.status_code == 204
    assert (
        await client.get(f"/api/web/users/{target.id}", headers=headers)
    ).status_code == 404


async def test_unauthenticated_access_is_unauthorized(client):
    assert (await client.get("/api/web/users/me")).status_code == 401
