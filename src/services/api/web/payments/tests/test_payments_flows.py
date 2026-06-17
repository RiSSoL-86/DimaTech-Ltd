import uuid

from tests.factories import DEFAULT_PASSWORD, webhook_payload


async def test_webhook_rejects_non_positive_amount(client, regular_user):
    for bad_amount in (0, -100):
        payload = webhook_payload(regular_user.id, amount=bad_amount)
        response = await client.post("/api/web/payments/webhook", json=payload)
        assert response.status_code == 422


async def test_webhook_rejects_account_owned_by_another_user(
    client, make_user
):
    user_a = await make_user()
    user_b = await make_user()
    account_id = uuid.uuid4()

    first = await client.post(
        "/api/web/payments/webhook",
        json=webhook_payload(user_a.id, account_id=account_id, amount=100),
    )
    assert first.status_code == 200

    second = await client.post(
        "/api/web/payments/webhook",
        json=webhook_payload(user_b.id, account_id=account_id, amount=50),
    )
    assert second.status_code == 400


async def test_distinct_transactions_accumulate_balance(
    client, regular_user, auth_header
):
    account_id = uuid.uuid4()
    await client.post(
        "/api/web/payments/webhook",
        json=webhook_payload(
            regular_user.id, account_id=account_id, amount=100
        ),
    )
    await client.post(
        "/api/web/payments/webhook",
        json=webhook_payload(
            regular_user.id, account_id=account_id, amount=50
        ),
    )

    accounts = (
        await client.get(
            "/api/web/accounts/me", headers=auth_header(regular_user)
        )
    ).json()
    assert accounts["items"][0]["balance"] == "150.00"
    assert len(accounts["items"][0]["payments"]) == 2


async def test_payments_me_pagination_counts(
    client, regular_user, auth_header, make_account, make_payment
):
    account = await make_account(regular_user)
    for _ in range(3):
        await make_payment(account)
    headers = auth_header(regular_user)

    page1 = (
        await client.get(
            "/api/web/payments/me?limit=2&offset=0", headers=headers
        )
    ).json()
    assert page1["total"] == 3
    assert len(page1["items"]) == 2

    page2 = (
        await client.get(
            "/api/web/payments/me?limit=2&offset=2", headers=headers
        )
    ).json()
    assert len(page2["items"]) == 1


async def test_full_user_flow_signup_signin_webhook_read(client):
    email = "flow@example.com"
    signup = await client.post(
        "/api/web/auth/user/signup/",
        json={"email": email, "password": DEFAULT_PASSWORD},
    )
    assert signup.status_code == 201
    user_id = signup.json()["id"]

    tokens = (
        await client.post(
            "/api/web/auth/signin/",
            json={"email": email, "password": DEFAULT_PASSWORD},
        )
    ).json()
    headers = {"Authorization": f"Bearer {tokens['accessToken']}"}

    credited = await client.post(
        "/api/web/payments/webhook",
        json=webhook_payload(uuid.UUID(user_id), amount=200),
    )
    assert credited.status_code == 200

    accounts = (
        await client.get("/api/web/accounts/me", headers=headers)
    ).json()
    assert accounts["items"][0]["balance"] == "200.00"

    payments = (
        await client.get("/api/web/payments/me", headers=headers)
    ).json()
    assert payments["total"] == 1
