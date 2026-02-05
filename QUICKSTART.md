# ⚡ QUICKSTART - Get Running in 10 Minutes

## For People Who Just Want It Working NOW

### Step 1: Test It Works (2 minutes)
```bash
cd fixed_bot
pip install -r requirements.txt
python test_bot.py
```

See ✅ green checks? Good! Continue.

### Step 2: Run Bot Locally (1 minute)
```bash
python mtn_data_bot.py
```

See "Bot is running"? Open Telegram, search for your bot, send `/start`

Working? Continue to deploy!

### Step 3: Deploy to Render (5 minutes)

1. **GitHub:**
   - Make account at github.com
   - Click "New repository"
   - Name it "mtn-data-bot"
   - Click "upload files"
   - Drag all files from `fixed_bot` folder
   - Click "Commit"

2. **Render:**
   - Make account at render.com
   - Click "New +" → "Web Service"
   - Connect GitHub
   - Select "mtn-data-bot" repo
   - Click "Create"
   - Wait 3 minutes

3. **Configure:**
   - In Render, go to "Environment"
   - Add these 3 variables:
   ```
   BOT_TOKEN = 8306876668:AAHvzImGEyVDtMyAN69r4jqKyQuwh2Na0Z4
   PAYSTACK_SECRET = sk_test_5ab37873d96553bf16ec98a61475153a37f636f8
   WEBHOOK_URL = https://YOUR-RENDER-URL.onrender.com/paystack_webhook
   ```
   - Click "Save"

4. **Paystack:**
   - Go to paystack.com dashboard
   - Settings → Webhooks
   - Add: `https://YOUR-RENDER-URL.onrender.com/paystack_webhook`
   - Save

### Step 4: Test Everything (2 minutes)

1. Open Telegram
2. Send `/start` to your bot
3. Click "💳 Deposit Money"
4. Enter `10`
5. Enter your phone: `0241234567`
6. Complete payment on phone
7. Check if balance updates

**WORKING?** 🎉 Congratulations! Your bot is live!

**NOT WORKING?** Check SETUP_GUIDE.md for troubleshooting.

---

## That's It!

Your bot is now:
- ✅ Running 24/7 on Render
- ✅ Accepting payments automatically
- ✅ Tracking customer balances
- ✅ Processing orders

Next: Connect vendor API to send data automatically (later!)

---

**Need detailed help?** Read SETUP_GUIDE.md  
**Something broken?** Check Render logs  
**Questions?** Re-read this guide slowly
