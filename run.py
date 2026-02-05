"""
run.py - Start both the Telegram bot and webhook server
This is what Render will run
"""
import os
import threading
import time
from mtn_data_bot import main as run_bot
from webhook_server import app

def start_bot():
    """Run the Telegram bot"""
    print("🤖 Starting Telegram Bot thread...")
    run_bot()

def start_webhook():
    """Run the Flask webhook server"""
    print("🌐 Starting Webhook Server thread...")
    port = int(os.getenv("PORT", 10000))
    app.run(host="0.0.0.0", port=port, debug=False)

if __name__ == "__main__":
    print("=" * 50)
    print("🚀 MTN DATA BOT - STARTING ALL SERVICES")
    print("=" * 50)
    
    # Start webhook server in a separate thread
    webhook_thread = threading.Thread(target=start_webhook, daemon=True)
    webhook_thread.start()
    
    # Give webhook server time to start
    time.sleep(2)
    
    # Start bot in main thread
    try:
        start_bot()
    except KeyboardInterrupt:
        print("\n\n👋 Shutting down gracefully...")
        print("Bot stopped.")
