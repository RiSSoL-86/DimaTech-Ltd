import uuid

from tests.factories import webhook_payload


async def test_webhook_creates_account_and_credits_balance(
    client, regular_user, auth_header
):
    payload = webhook_payload(regular_user.id, amount=100)
    response = await client.post("/api/web/payments/webhook", json=payload)
    assert response.status_code == 200
    assert response.json()["accountId"] == payload["accountId"]

    accounts = (
        await client.get(
            "/api/web/accounts/me", headers=auth_header(regular_user)
        )
    ).json()
    assert accounts["items"][0]["balance"] == "100.00"


async def test_webhook_is_idempotent_on_transaction_id(
    client, regular_user, auth_header
):
    payload = webhook_payload(regular_user.id, amount=100)
    await client.post("/api/web/payments/webhook", json=payload)
    await client.post("/api/web/payments/webhook", json=payload)

    accounts = (
        await client.get(
            "/api/web/accounts/me", headers=auth_header(regular_user)
        )
    ).json()
    assert accounts["items"][0]["balance"] == "100.00"
    assert len(accounts["items"][0]["payments"]) == 1


async def test_webhook_rejects_invalid_signature(client, regular_user):
    payload = webhook_payload(regular_user.id)
    payload["signature"] = "deadbeef"
    response = await client.post("/api/web/payments/webhook", json=payload)
    assert response.status_code == 400


async def test_webhook_rejects_unknown_user(client):
    payload = webhook_payload(uuid.uuid4())
    response = await client.post("/api/web/payments/webhook", json=payload)
    assert response.status_code == 400


async def test_payments_me_lists_only_own(
    client, regular_user, auth_header, make_account, make_payment
):
    account = await make_account(regular_user)
    await make_payment(account)
    response = await client.get(
        "/api/web/payments/me", headers=auth_header(regular_user)
    )
    assert response.status_code == 200
    assert response.json()["total"] == 1


async def test_account_payments_is_admin_only(
    client, regular_user, admin_user, auth_header, make_account, make_payment
):
    account = await make_account(regular_user)
    await make_payment(account)
    as_admin = await client.get(
        f"/api/web/payments/account/{account.id}",
        headers=auth_header(admin_user),
    )
    assert as_admin.status_code == 200
    as_user = await client.get(
        f"/api/web/payments/account/{account.id}",
        headers=auth_header(regular_user),
    )
    assert as_user.status_code == 403


async def test_get_payment_visible_to_owner_and_admin_only(
    client,
    regular_user,
    admin_user,
    make_user,
    auth_header,
    make_account,
    make_payment,
):
    account = await make_account(regular_user)
    payment = await make_payment(account)
    other = await make_user()

    owner = await client.get(
        f"/api/web/payments/{payment.id}", headers=auth_header(regular_user)
    )
    assert owner.status_code == 200

    admin = await client.get(
        f"/api/web/payments/{payment.id}", headers=auth_header(admin_user)
    )
    assert admin.status_code == 200

    stranger = await client.get(
        f"/api/web/payments/{payment.id}", headers=auth_header(other)
    )
    assert stranger.status_code == 403

    missing = await client.get(
        f"/api/web/payments/{uuid.uuid4()}", headers=auth_header(admin_user)
    )
    assert missing.status_code == 404
