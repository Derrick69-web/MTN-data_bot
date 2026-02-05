"""
webhook_server.py - Handles Paystack payment webhooks
Runs alongside the bot to receive payment confirmations
"""
import os
import asyncio
from flask import Flask, request, jsonify
from database import update_balance, add_transaction
from telegram import Bot

app = Flask(__name__)

# Configuration
BOT_TOKEN = os.getenv("BOT_TOKEN", "8306876668:AAHvzImGEyVDtMyAN69r4jqKyQuwh2Na0Z4")
PAYSTACK_SECRET = os.getenv("PAYSTACK_SECRET", "sk_test_5ab37873d96553bf16ec98a61475153a37f636f8")

# Initialize Telegram bot for sending notifications
bot = Bot(token=BOT_TOKEN)

@app.route("/")
def home():
    """Health check endpoint"""
    return jsonify({
        "status": "online",
        "service": "MTN Data Bot Webhook Server"
    })

@app.route("/paystack_webhook", methods=["POST"])
def paystack_webhook():
    """
    Receive payment confirmations from Paystack
    Called automatically when a customer completes payment
    """
    try:
        payload = request.json
        event = payload.get("event")
        data = payload.get("data", {})

        print(f"[WEBHOOK] Received event: {event}")

        # Handle successful payment
        if event == "charge.success":
            reference = data.get("reference", "")  # Format: DEP-{user_id}-{timestamp}
            amount_paid = data.get("amount", 0) / 100  # Convert from pesewas to cedis
            
            # Extract user_id from reference
            try:
                parts = reference.split("-")
                if len(parts) >= 2:
                    user_id = int(parts[1])
                else:
                    print(f"[ERROR] Invalid reference format: {reference}")
                    return jsonify({"error": "Invalid reference"}), 400
            except (ValueError, IndexError) as e:
                print(f"[ERROR] Could not parse user_id from reference: {reference}")
                return jsonify({"error": "Invalid reference format"}), 400

            # Update user balance
            update_balance(user_id, amount_paid)
            add_transaction(user_id, "Deposit", amount_paid, "Successful")
            
            # Send confirmation message to user
            try:
                asyncio.run(
                    bot.send_message(
                        chat_id=user_id,
                        text=f"✅ *Deposit Successful!*\n\n"
                             f"💰 Amount: GH₵{amount_paid:.2f}\n"
                             f"Your wallet has been credited.\n\n"
                             f"You can now buy data bundles!",
                        parse_mode="Markdown"
                    )
                )
                print(f"[SUCCESS] Credited GH₵{amount_paid:.2f} to user {user_id}")
            except Exception as e:
                print(f"[ERROR] Could not send message to user {user_id}: {e}")

            return jsonify({"status": "success"}), 200

        # Handle failed payment
        elif event == "charge.failed":
            print(f"[PAYMENT FAILED] {data}")
            return jsonify({"status": "acknowledged"}), 200

        else:
            print(f"[INFO] Unhandled event: {event}")
            return jsonify({"status": "acknowledged"}), 200

    except Exception as e:
        print(f"[ERROR] Webhook error: {e}")
        return jsonify({"error": "Internal server error"}), 500

@app.route("/health")
def health():
    """Health check for monitoring"""
    return jsonify({"status": "healthy"}), 200

if __name__ == "__main__":
    port = int(os.getenv("PORT", 5000))
    print(f"🌐 Starting webhook server on port {port}...")
    app.run(host="0.0.0.0", port=port)
