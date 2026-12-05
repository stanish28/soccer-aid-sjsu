"""Stripe Checkout for the Launch Kit purchase. Test keys only while LIVE_MODE is false."""

import time

from launchkit import config


def configured() -> bool:
    return bool(config.STRIPE_SECRET_KEY and config.STRIPE_PUBLISHABLE_KEY)


def _stripe():
    if not config.LIVE_MODE and not config.STRIPE_SECRET_KEY.startswith(("sk_test_", "rk_test_")):
        raise RuntimeError("LIVE_MODE is false but STRIPE_SECRET_KEY is not a test key.")
    import stripe

    stripe.api_key = config.STRIPE_SECRET_KEY
    return stripe


def _create_session(**params):
    """Stripe renamed the embedded mode in its 2026 API ("embedded" became "embedded_page"). Try the new name first."""
    stripe = _stripe()
    try:
        return stripe.checkout.Session.create(ui_mode="embedded_page", **params)
    except stripe.InvalidRequestError as exc:
        if "ui_mode" not in str(exc):
            raise
        return stripe.checkout.Session.create(ui_mode="embedded", **params)


def _order(user: str, job_id: str, description: str) -> dict:
    """What is being bought. The same for the embedded checkout and the payment page."""
    return {
        "mode": "payment",
        "expires_at": int(time.time()) + 1800,
        "line_items": [{
            "price_data": {
                "currency": "usd",
                "product_data": {"name": "LaunchKit Launch Kit", "description": description},
                "unit_amount": int(round(config.KIT_PRICE_USD * 100)),
            },
            "quantity": 1,
        }],
        "metadata": {"job_id": job_id, "user_address": user},
    }


def create_payment_page(user: str, job_id: str, description: str) -> dict:
    """A Stripe-hosted page with an ordinary link, for when the chat doesn't show the embedded checkout."""
    session = _stripe().checkout.Session.create(success_url=config.STRIPE_SUCCESS_URL, **_order(user, job_id, description))
    return {"id": session.id, "url": session.url}


def create_checkout(user: str, job_id: str, description: str) -> dict:
    """Embedded Checkout session, in the shape ASI:One expects under RequestPayment.metadata['stripe']."""
    amount_cents = int(round(config.KIT_PRICE_USD * 100))
    session = _create_session(
        redirect_on_completion="if_required",
        return_url=f"{config.STRIPE_SUCCESS_URL}?session_id={{CHECKOUT_SESSION_ID}}",
        **_order(user, job_id, description),
    )
    return {
        "client_secret": session.client_secret,
        "id": session.id,
        "checkout_session_id": session.id,
        "publishable_key": config.STRIPE_PUBLISHABLE_KEY,
        "currency": "usd",
        "amount_cents": str(amount_cents),
        "ui_mode": "embedded",
    }


def _metadata(session, key: str):
    """Newer Stripe libraries return metadata as an object with no .get(); older ones as a dict."""
    metadata = getattr(session, "metadata", None)
    if isinstance(metadata, dict):
        return metadata.get(key)
    try:
        return metadata[key]
    except (KeyError, TypeError):
        return None


def verify_paid(checkout_session_id: str, job_id: str) -> bool:
    """Paid, for the right amount, created for this job, and in test mode unless LIVE_MODE is on."""
    session = _stripe().checkout.Session.retrieve(checkout_session_id)
    return (
        getattr(session, "payment_status", None) == "paid"
        and getattr(session, "amount_total", None) == int(round(config.KIT_PRICE_USD * 100))
        and _metadata(session, "job_id") == job_id
        and (config.LIVE_MODE or getattr(session, "livemode", True) is False)
    )
