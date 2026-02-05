"""
mtn_data_bot.py - Main Telegram Bot
Handles customer orders and payments
"""
import re
import time
import os
import requests
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import (
    Application, CommandHandler, CallbackQueryHandler,
    MessageHandler, ConversationHandler, ContextTypes, filters
)
from database import *

# ============= CONFIGURATION =============
# Get from environment variables (secure for production)
BOT_TOKEN = os.getenv("BOT_TOKEN", "8306876668:AAHvzImGEyVDtMyAN69r4jqKyQuwh2Na0Z4")
PAYSTACK_SECRET = os.getenv("PAYSTACK_SECRET", "sk_test_5ab37873d96553bf16ec98a61475153a37f636f8")
WEBHOOK_URL = os.getenv("WEBHOOK_URL", "https://deroybundle.com/paystack_webhook")

# Bundle prices
BUNDLES = {
    "1GB": 6.00, "2GB": 12.00, "3GB": 17.00, "4GB": 23.00,
    "5GB": 27.00, "6GB": 35.00, "8GB": 42.00, "10GB": 52.00,
    "15GB": 75.00, "20GB": 95.00, "30GB": 145.00, 
    "40GB": 185.00, "50GB": 235.00,
}

# Conversation states
MENU, SELECT_BUNDLE, ENTER_PHONE, CONFIRM_ORDER, ENTER_AMOUNT, ENTER_MOMO = range(6)

# ============= HELPER FUNCTIONS =============

def validate_phone(phone):
    """Validate Ghana phone number format"""
    phone = phone.replace(" ", "").replace("-", "")
    return bool(re.match(r'^(0\d{9}|233\d{9})$', phone))

def format_currency(amount):
    """Format amount as currency"""
    return f"GH₵{amount:.2f}"

# ============= BOT COMMANDS =============

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Welcome message and main menu"""
    user_id = update.effective_user.id
    username = update.effective_user.first_name
    
    # Create user in database if new
    create_user(user_id)
    balance = get_balance(user_id)

    keyboard = [
        [InlineKeyboardButton("💳 Deposit Money", callback_data="deposit")],
        [InlineKeyboardButton("🛒 Buy Data", callback_data="buy")],
        [InlineKeyboardButton("📦 My Orders", callback_data="orders")],
        [InlineKeyboardButton("📜 Transactions", callback_data="transactions")],
    ]

    await update.message.reply_text(
        f"👋 Welcome {username}!\n\n"
        f"💰 Your Balance: {format_currency(balance)}\n\n"
        f"Choose an option below:",
        reply_markup=InlineKeyboardMarkup(keyboard)
    )
    return MENU

async def menu_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle main menu button clicks"""
    query = update.callback_query
    await query.answer()
    user_id = update.effective_user.id

    if query.data == "buy":
        return await show_bundles(query)

    elif query.data == "deposit":
        balance = get_balance(user_id)
        await query.edit_message_text(
            f"💰 Current Balance: {format_currency(balance)}\n\n"
            f"Enter amount to deposit (minimum GH₵5):"
        )
        return ENTER_AMOUNT

    elif query.data == "transactions":
        txns = get_transactions(user_id, limit=10)
        if not txns:
            text = "📜 No transactions yet."
        else:
            text = "📜 *Recent Transactions:*\n\n"
            for t in txns:
                date = t[3].split()[0] if len(t) > 3 else "N/A"
                text += f"• {t[0]} — {format_currency(t[1])} — {t[2]} ({date})\n"
        
        keyboard = [[InlineKeyboardButton("« Back to Menu", callback_data="back_to_menu")]]
        await query.edit_message_text(
            text,
            parse_mode="Markdown",
            reply_markup=InlineKeyboardMarkup(keyboard)
        )
        return MENU

    elif query.data == "orders":
        orders = get_orders(user_id, limit=10)
        if not orders:
            text = "📦 No orders yet."
        else:
            text = "📦 *Your Data Orders:*\n\n"
            for o in orders:
                date = o[3].split()[0] if len(o) > 3 else "N/A"
                text += f"• {o[0]} → {o[1]} — {o[2]} ({date})\n"
        
        keyboard = [[InlineKeyboardButton("« Back to Menu", callback_data="back_to_menu")]]
        await query.edit_message_text(
            text,
            parse_mode="Markdown",
            reply_markup=InlineKeyboardMarkup(keyboard)
        )
        return MENU
    
    elif query.data == "back_to_menu":
        balance = get_balance(user_id)
        keyboard = [
            [InlineKeyboardButton("💳 Deposit Money", callback_data="deposit")],
            [InlineKeyboardButton("🛒 Buy Data", callback_data="buy")],
            [InlineKeyboardButton("📦 My Orders", callback_data="orders")],
            [InlineKeyboardButton("📜 Transactions", callback_data="transactions")],
        ]
        await query.edit_message_text(
            f"💰 Your Balance: {format_currency(balance)}\n\n"
            f"Choose an option:",
            reply_markup=InlineKeyboardMarkup(keyboard)
        )
        return MENU

# ============= DEPOSIT FLOW =============

async def receive_amount(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Receive deposit amount from user"""
    try:
        amount = float(update.message.text.strip())
        if amount < 5:
            await update.message.reply_text(
                "❌ Minimum deposit is GH₵5. Please enter a valid amount:"
            )
            return ENTER_AMOUNT
        
        context.user_data["deposit_amount"] = amount
        await update.message.reply_text(
            f"💰 Deposit Amount: {format_currency(amount)}\n\n"
            f"📱 Enter your MoMo number (MTN/Vodafone/AirtelTigo):"
        )
        return ENTER_MOMO
    except ValueError:
        await update.message.reply_text(
            "❌ Invalid amount. Please enter a number (e.g., 50):"
        )
        return ENTER_AMOUNT

async def receive_momo(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Process MoMo payment request"""
    user_id = update.effective_user.id
    phone = update.message.text.strip()
    amount = context.user_data.get("deposit_amount", 0)

    # Validate phone number
    if not phone.startswith("0") or len(phone) != 10:
        await update.message.reply_text(
            "❌ Invalid phone number. Please enter a valid Ghana number (e.g., 0241234567):"
        )
        return ENTER_MOMO

    await update.message.reply_text("📲 Sending payment request to your phone...")

    # Prepare Paystack payment request
    payload = {
        "email": f"user{user_id}@deroybundle.com",
        "amount": int(amount * 100),  # Convert to pesewas (minor units)
        "phone": phone,
        "currency": "GHS",
        "reference": f"DEP-{user_id}-{int(time.time())}",
        "callback_url": WEBHOOK_URL,
        "channels": ["mobile_money"]
    }

    headers = {
        "Authorization": f"Bearer {PAYSTACK_SECRET}",
        "Content-Type": "application/json"
    }

    try:
        response = requests.post(
            "https://api.paystack.co/charge",
            json=payload,
            headers=headers,
            timeout=10
        )
        data = response.json()
        
        if response.status_code == 200 and data.get("status"):
            await update.message.reply_text(
                f"✅ Payment request sent!\n\n"
                f"📱 Check your phone ({phone}) for the MoMo prompt.\n"
                f"💰 Amount: {format_currency(amount)}\n\n"
                f"Complete the payment to add funds to your wallet."
            )
        else:
            error_msg = data.get("message", "Unknown error occurred")
            await update.message.reply_text(
                f"❌ Payment request failed: {error_msg}\n\n"
                f"Please try again or contact support."
            )
    except requests.RequestException as e:
        await update.message.reply_text(
            f"❌ Network error: Could not process payment.\n"
            f"Please check your internet connection and try again."
        )
    except Exception as e:
        await update.message.reply_text(
            f"❌ An error occurred. Please try again later."
        )

    return ConversationHandler.END

# ============= DATA BUNDLE PURCHASE =============

async def show_bundles(query):
    """Display available data bundles"""
    keyboard = [
        [InlineKeyboardButton(f"{bundle} - {format_currency(price)}", callback_data=bundle)]
        for bundle, price in BUNDLES.items()
    ]
    keyboard.append([InlineKeyboardButton("« Back", callback_data="back_to_menu")])
    
    await query.edit_message_text(
        "📦 *Select a Data Bundle:*\n\n"
        "Choose the bundle you want to purchase:",
        parse_mode="Markdown",
        reply_markup=InlineKeyboardMarkup(keyboard)
    )
    return SELECT_BUNDLE

async def bundle_selected(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle bundle selection"""
    query = update.callback_query
    await query.answer()
    
    if query.data == "back_to_menu":
        return await menu_handler(update, context)
    
    bundle = query.data
    price = BUNDLES.get(bundle)
    
    if not price:
        await query.edit_message_text("❌ Invalid bundle selected.")
        return ConversationHandler.END
    
    context.user_data["bundle"] = bundle
    context.user_data["price"] = price
    
    await query.edit_message_text(
        f"📱 *Enter MTN Number*\n\n"
        f"Bundle: {bundle}\n"
        f"Price: {format_currency(price)}\n\n"
        f"Enter the MTN number to receive this bundle:",
        parse_mode="Markdown"
    )
    return ENTER_PHONE

async def receive_phone(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Process phone number for data delivery"""
    phone = update.message.text.strip()
    
    if not validate_phone(phone):
        await update.message.reply_text(
            "❌ Invalid phone number format.\n"
            "Please enter a valid number (e.g., 0241234567 or 233241234567):"
        )
        return ENTER_PHONE

    user_id = update.effective_user.id
    context.user_data["phone"] = phone
    bundle = context.user_data.get("bundle")
    price = context.user_data.get("price")
    balance = get_balance(user_id)

    # Check if user has sufficient balance
    if balance < price:
        await update.message.reply_text(
            f"❌ *Insufficient Balance*\n\n"
            f"Bundle Price: {format_currency(price)}\n"
            f"Your Balance: {format_currency(balance)}\n"
            f"Needed: {format_currency(price - balance)}\n\n"
            f"Please deposit money first.",
            parse_mode="Markdown"
        )
        return ConversationHandler.END

    # Show order confirmation
    keyboard = [
        [InlineKeyboardButton("✅ Confirm & Buy", callback_data="confirm")],
        [InlineKeyboardButton("❌ Cancel", callback_data="cancel")]
    ]

    await update.message.reply_text(
        f"🧾 *Order Summary*\n\n"
        f"📦 Bundle: {bundle}\n"
        f"📱 Number: {phone}\n"
        f"💰 Price: {format_currency(price)}\n"
        f"💳 Balance After: {format_currency(balance - price)}\n\n"
        f"Confirm this purchase?",
        parse_mode="Markdown",
        reply_markup=InlineKeyboardMarkup(keyboard)
    )
    return CONFIRM_ORDER

async def confirm_order(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Process confirmed order"""
    query = update.callback_query
    await query.answer()
    
    if query.data == "cancel":
        await query.edit_message_text("❌ Order cancelled.")
        return ConversationHandler.END

    user_id = update.effective_user.id
    bundle = context.user_data.get("bundle")
    phone = context.user_data.get("phone")
    price = context.user_data.get("price")

    # Deduct balance
    update_balance(user_id, -price)
    
    # Record order and transaction
    add_order(user_id, bundle, phone, "Processing")
    add_transaction(user_id, "Data Purchase", price, "Successful")

    new_balance = get_balance(user_id)
    
    await query.edit_message_text(
        f"✅ *Purchase Successful!*\n\n"
        f"📦 Bundle: {bundle}\n"
        f"📱 Number: {phone}\n"
        f"💰 Paid: {format_currency(price)}\n"
        f"💳 New Balance: {format_currency(new_balance)}\n\n"
        f"⏱️ Data will be delivered within 5-30 minutes.\n\n"
        f"Thank you for your order! 🎉",
        parse_mode="Markdown"
    )
    
    # TODO: Here you'll later add vendor API call to actually send the data
    print(f"[ORDER] {bundle} → {phone} (User: {user_id})")
    
    return ConversationHandler.END

# ============= MAIN APPLICATION =============

def main():
    """Start the bot"""
    print("🚀 Starting MTN Data Bot...")
    print(f"📱 Bot Token: {BOT_TOKEN[:20]}...")
    
    # Create application
    app = Application.builder().token(BOT_TOKEN).build()
    
    # Conversation handler for the entire flow
    conv_handler = ConversationHandler(
        entry_points=[CommandHandler("start", start)],
        states={
            MENU: [CallbackQueryHandler(menu_handler)],
            SELECT_BUNDLE: [CallbackQueryHandler(bundle_selected)],
            ENTER_PHONE: [MessageHandler(filters.TEXT & ~filters.COMMAND, receive_phone)],
            CONFIRM_ORDER: [CallbackQueryHandler(confirm_order)],
            ENTER_AMOUNT: [MessageHandler(filters.TEXT & ~filters.COMMAND, receive_amount)],
            ENTER_MOMO: [MessageHandler(filters.TEXT & ~filters.COMMAND, receive_momo)],
        },
        fallbacks=[CommandHandler("start", start)],
    )
    
    app.add_handler(conv_handler)
    
    print("✅ Bot is running!")
    print("💬 Send /start to your bot on Telegram")
    print("🔄 Press Ctrl+C to stop\n")
    
    # Start polling
    app.run_polling(allowed_updates=Update.ALL_TYPES)

if __name__ == "__main__":
    main()
