async def test_accounts_me_pagination_counts(
    client, regular_user, auth_header, make_account
):
    for _ in range(3):
        await make_account(regular_user)
    headers = auth_header(regular_user)

    page1 = (
        await client.get(
            "/api/web/accounts/me?limit=2&offset=0", headers=headers
        )
    ).json()
    assert page1["total"] == 3
    assert page1["limit"] == 2
    assert page1["offset"] == 0
    assert len(page1["items"]) == 2

    page2 = (
        await client.get(
            "/api/web/accounts/me?limit=2&offset=2", headers=headers
        )
    ).json()
    assert len(page2["items"]) == 1


async def test_accounts_me_counts_only_own(
    client, regular_user, make_user, auth_header, make_account
):
    await make_account(regular_user)
    other = await make_user()
    await make_account(other)
    await make_account(other)

    response = await client.get(
        "/api/web/accounts/me", headers=auth_header(regular_user)
    )
    assert response.json()["total"] == 1


async def test_pagination_rejects_invalid_params(
    client, regular_user, auth_header
):
    headers = auth_header(regular_user)
    for query in ("limit=0", "limit=101", "offset=-1"):
        response = await client.get(
            f"/api/web/accounts/me?{query}", headers=headers
        )
        assert response.status_code == 422
