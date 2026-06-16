import uuid


async def test_superuser_can_manage_users(
    client, superuser, make_user, auth_header
):
    target = await make_user()
    headers = auth_header(superuser)

    assert (
        await client.get("/api/web/users", headers=headers)
    ).status_code == 200
    updated = await client.patch(
        f"/api/web/users/{target.id}", headers=headers, json={"role": "admin"}
    )
    assert updated.status_code == 200
    deleted = await client.delete(
        f"/api/web/users/{target.id}", headers=headers
    )
    assert deleted.status_code == 204


async def test_admin_operations_on_missing_user_return_404(
    client, admin_user, auth_header
):
    headers = auth_header(admin_user)
    missing = uuid.uuid4()

    assert (
        await client.get(f"/api/web/users/{missing}", headers=headers)
    ).status_code == 404
    assert (
        await client.patch(
            f"/api/web/users/{missing}",
            headers=headers,
            json={"role": "admin"},
        )
    ).status_code == 404
    assert (
        await client.delete(f"/api/web/users/{missing}", headers=headers)
    ).status_code == 404


async def test_users_list_pagination_caps_items(
    client, admin_user, make_user, auth_header
):
    for _ in range(3):
        await make_user()
    page = (
        await client.get(
            "/api/web/users?limit=2", headers=auth_header(admin_user)
        )
    ).json()
    assert len(page["items"]) == 2
    assert page["total"] >= 4


async def test_update_user_to_existing_email_conflicts(
    client, admin_user, make_user, auth_header
):
    target = await make_user()
    other = await make_user()
    response = await client.patch(
        f"/api/web/users/{target.id}",
        headers=auth_header(admin_user),
        json={"email": other.email},
    )
    assert response.status_code == 409
