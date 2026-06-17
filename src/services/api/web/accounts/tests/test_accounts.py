from decimal import Decimal


async def test_accounts_me_includes_payments(
    client, regular_user, auth_header, make_account, make_payment
):
    account = await make_account(regular_user)
    await make_payment(account, amount=Decimal("100.00"))
    await make_payment(account, amount=Decimal("50.00"))

    response = await client.get(
        "/api/web/accounts/me", headers=auth_header(regular_user)
    )
    assert response.status_code == 200
    items = response.json()["items"]
    assert len(items) == 1
    assert len(items[0]["payments"]) == 2


async def test_admin_can_view_another_users_accounts(
    client, admin_user, regular_user, auth_header, make_account
):
    await make_account(regular_user)
    response = await client.get(
        f"/api/web/accounts/{regular_user.id}",
        headers=auth_header(admin_user),
    )
    assert response.status_code == 200
    assert response.json()["total"] == 1


async def test_regular_user_cannot_view_others_accounts(
    client, regular_user, make_user, auth_header
):
    other = await make_user()
    response = await client.get(
        f"/api/web/accounts/{other.id}", headers=auth_header(regular_user)
    )
    assert response.status_code == 403
