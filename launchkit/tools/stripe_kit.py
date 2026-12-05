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


def create_checkout(user: str, job_id: str, description: str) -> dict:
    """Embedded Checkout session, in the shape ASI:One expects under RequestPayment.metadata['stripe']."""
    amount_cents = int(round(config.KIT_PRICE_USD * 100))
    session = _stripe().checkout.Session.create(
        ui_mode="embedded",
        redirect_on_completion="if_required",
        payment_method_types=["card"],
        mode="payment",
        return_url=f"{config.STRIPE_SUCCESS_URL}?session_id={{CHECKOUT_SESSION_ID}}",
        expires_at=int(time.time()) + 1800,
        line_items=[{
            "price_data": {
                "currency": "usd",
                "product_data": {"name": "LaunchKit Launch Kit", "description": description},
                "unit_amount": amount_cents,
            },
            "quantity": 1,
        }],
        metadata={"job_id": job_id, "user_address": user},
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


def verify_paid(checkout_session_id: str, job_id: str) -> bool:
    """Paid, for the right amount, and created for this job."""
    session = _stripe().checkout.Session.retrieve(checkout_session_id)
    return (
        getattr(session, "payment_status", None) == "paid"
        and getattr(session, "amount_total", None) == int(round(config.KIT_PRICE_USD * 100))
        and (getattr(session, "metadata", None) or {}).get("job_id") == job_id
    )
