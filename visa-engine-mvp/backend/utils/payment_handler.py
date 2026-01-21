"""
Stripe payment handling for Visa-Engine.
Handles checkout session creation and payment verification.

SECURITY CRITICAL: This module processes real money transactions.
Every operation must be secure, verified, and logged.
"""

import stripe
from typing import Dict, Optional
from datetime import datetime
import config

# Initialize Stripe with secret key
stripe.api_key = config.STRIPE_SECRET_KEY


class PaymentHandler:
    """
    Handles all Stripe payment operations for Visa-Engine.

    Features:
    - Checkout session creation
    - Payment verification (webhook + fallback)
    - Webhook signature verification
    - Test/live mode support
    """

    # Pricing (in cents - Stripe requires integer cents)
    STANDARD_PRICE = 50000  # €500.00
    CURRENCY = "eur"

    @staticmethod
    def create_checkout_session(
        session_id: str,
        success_url: str,
        cancel_url: str
    ) -> Dict:
        """
        Create a Stripe Checkout session for visa application payment.

        This creates a hosted payment page where users enter their card details.
        After successful payment, user is redirected to success_url.

        Args:
            session_id: Visa-Engine session ID (stored in metadata for webhook)
            success_url: URL to redirect after successful payment
            cancel_url: URL to redirect if user cancels payment

        Returns:
            Dict with:
                - checkout_url: URL to redirect user to Stripe Checkout
                - stripe_session_id: Stripe session ID for tracking
                - amount: Payment amount in euros
                - currency: Payment currency (EUR)

        Raises:
            Exception: If Stripe API call fails
        """
        print(f"[Payment] Creating checkout session for visa-engine session: {session_id}")

        try:
            checkout_session = stripe.checkout.Session.create(
                payment_method_types=["card"],
                line_items=[
                    {
                        "price_data": {
                            "currency": PaymentHandler.CURRENCY,
                            "product_data": {
                                "name": "Blue Card Application Package",
                                "description": "AI-powered German Blue Card visa application (§81a accelerated procedure)",
                            },
                            "unit_amount": PaymentHandler.STANDARD_PRICE,
                        },
                        "quantity": 1,
                    }
                ],
                mode="payment",
                success_url=success_url,
                cancel_url=cancel_url,
                metadata={
                    "visa_engine_session_id": session_id,
                    "mode": config.STRIPE_MODE,
                },
                # Allow promo codes in the future (disabled for MVP)
                allow_promotion_codes=False,
            )

            print(f"[Payment] Checkout session created: {checkout_session.id}")
            print(f"[Payment] Amount: €{PaymentHandler.STANDARD_PRICE / 100:.2f}")
            print(f"[Payment] Mode: {config.STRIPE_MODE}")

            return {
                "checkout_url": checkout_session.url,
                "stripe_session_id": checkout_session.id,
                "amount": PaymentHandler.STANDARD_PRICE / 100,  # Convert to euros
                "currency": PaymentHandler.CURRENCY.upper(),
            }

        except stripe.error.StripeError as e:
            print(f"[Payment] [ERROR] Stripe API error: {str(e)}")
            raise Exception(f"Stripe error: {str(e)}")

    @staticmethod
    def verify_payment(stripe_session_id: str) -> Dict:
        """
        Verify a payment by checking Stripe Checkout Session status.

        This is a FALLBACK mechanism if webhook fails or is delayed.
        The frontend can poll this endpoint after redirect to verify payment.

        Args:
            stripe_session_id: Stripe Checkout Session ID

        Returns:
            Dict with:
                - paid: Boolean indicating if payment was successful
                - visa_engine_session_id: Original session ID from metadata
                - amount: Payment amount in euros
                - currency: Payment currency
                - payment_intent: Stripe payment intent ID
                - customer_email: Customer email from checkout

        Raises:
            Exception: If Stripe API call fails
        """
        print(f"[Payment] Verifying payment for Stripe session: {stripe_session_id}")

        try:
            session = stripe.checkout.Session.retrieve(stripe_session_id)

            is_paid = session.payment_status == "paid"
            print(f"[Payment] Payment status: {'PAID' if is_paid else 'UNPAID'}")

            return {
                "paid": is_paid,
                "visa_engine_session_id": session.metadata.get("visa_engine_session_id"),
                "amount": session.amount_total / 100,  # Convert to euros
                "currency": session.currency.upper(),
                "payment_intent": session.payment_intent,
                "customer_email": session.customer_details.email if session.customer_details else None,
            }

        except stripe.error.StripeError as e:
            print(f"[Payment] [ERROR] Stripe API error: {str(e)}")
            raise Exception(f"Stripe error: {str(e)}")

    @staticmethod
    def verify_webhook_signature(payload: bytes, sig_header: str, webhook_secret: str) -> Dict:
        """
        Verify Stripe webhook signature to prevent spoofing attacks.

        CRITICAL SECURITY FUNCTION: This prevents attackers from faking payment
        webhooks by verifying the signature sent by Stripe.

        How it works:
        1. Stripe signs webhook payload with shared secret
        2. We verify signature using same secret
        3. If signature doesn't match, webhook is rejected

        Args:
            payload: Raw request body (MUST be bytes, not parsed JSON)
            sig_header: Stripe-Signature header value from request
            webhook_secret: Webhook signing secret from Stripe Dashboard

        Returns:
            Verified event object from Stripe

        Raises:
            ValueError: If signature verification fails (prevents spoofing)
        """
        print("[Payment] Verifying webhook signature...")

        try:
            event = stripe.Webhook.construct_event(
                payload, sig_header, webhook_secret
            )

            print(f"[Payment] [OK] Webhook signature verified: {event['type']}")
            return event

        except ValueError as e:
            # Invalid payload
            print(f"[Payment] [ERROR] Invalid webhook payload: {str(e)}")
            raise ValueError(f"Invalid webhook payload: {str(e)}")

        except stripe.error.SignatureVerificationError as e:
            # Invalid signature - potential attack!
            print(f"[Payment] [ERROR] Invalid webhook signature: {str(e)}")
            raise ValueError(f"Invalid webhook signature: {str(e)}")


# Standalone test function
if __name__ == "__main__":
    print("Testing Payment Handler...")
    print("="*60)

    # Test configuration
    print(f"Stripe Mode: {config.STRIPE_MODE}")
    print(f"Stripe Key: {config.STRIPE_SECRET_KEY[:20]}..." if config.STRIPE_SECRET_KEY else "NOT SET")
    print(f"Standard Price: €{PaymentHandler.STANDARD_PRICE / 100:.2f}")

    print("\n" + "="*60)
    print("[OK] Payment Handler initialized")
