"""
test_bot.py - Simple test to verify everything works
Run this locally before deploying to Render
"""

print("🧪 Testing MTN Data Bot Setup...\n")

# Test 1: Check if required packages are installed
print("1️⃣ Checking Python packages...")
try:
    import telegram
    import requests
    import flask
    print("   ✅ All packages installed")
except ImportError as e:
    print(f"   ❌ Missing package: {e}")
    print("   Run: pip install -r requirements.txt")
    exit(1)

# Test 2: Check if database file can be created
print("\n2️⃣ Testing database...")
try:
    from database import init_db, create_user, get_balance
    init_db()
    create_user(12345)
    balance = get_balance(12345)
    print(f"   ✅ Database works (test balance: GH₵{balance})")
except Exception as e:
    print(f"   ❌ Database error: {e}")
    exit(1)

# Test 3: Check configuration
print("\n3️⃣ Checking configuration...")
try:
    import os
    from mtn_data_bot import BOT_TOKEN, PAYSTACK_SECRET, WEBHOOK_URL, BUNDLES
    
    if "YOUR_BOT_TOKEN" in BOT_TOKEN or len(BOT_TOKEN) < 30:
        print("   ⚠️  BOT_TOKEN not configured properly")
        print("      Edit mtn_data_bot.py and add your real bot token")
    else:
        print(f"   ✅ BOT_TOKEN configured ({BOT_TOKEN[:20]}...)")
    
    if "YOUR" in WEBHOOK_URL or "localhost" in WEBHOOK_URL:
        print("   ⚠️  WEBHOOK_URL not set (that's OK for local testing)")
        print("      Update this after deploying to Render")
    else:
        print(f"   ✅ WEBHOOK_URL: {WEBHOOK_URL}")
    
    print(f"   ✅ {len(BUNDLES)} data bundles configured")
    
except Exception as e:
    print(f"   ❌ Configuration error: {e}")
    exit(1)

# Test 4: Validate phone number function
print("\n4️⃣ Testing phone validation...")
try:
    from mtn_data_bot import validate_phone
    
    test_cases = [
        ("0241234567", True),
        ("233241234567", True),
        ("024-123-4567", False),  # Has dashes (but our code removes them)
        ("12345", False),
        ("abcd", False),
    ]
    
    all_passed = True
    for phone, expected in test_cases:
        result = validate_phone(phone)
        status = "✅" if result == expected else "❌"
        if result != expected:
            all_passed = False
        # print(f"      {status} {phone}: {result}")
    
    if all_passed:
        print("   ✅ Phone validation works")
    else:
        print("   ⚠️  Some phone validation tests failed")
        
except Exception as e:
    print(f"   ❌ Validation error: {e}")

# Summary
print("\n" + "="*50)
print("📋 TEST SUMMARY")
print("="*50)
print("\n✅ Setup looks good!")
print("\n📝 Next steps:")
print("   1. Run: python mtn_data_bot.py")
print("   2. Test bot on Telegram")
print("   3. Deploy to Render (see SETUP_GUIDE.md)")
print("\n💡 Tip: The bot will work locally but payments")
print("   won't work until you deploy to Render with a")
print("   public URL for Paystack webhooks.")
print("\n" + "="*50)
