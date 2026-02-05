# ✅ DEPLOYMENT CHECKLIST

Use this to make sure everything is set up correctly.

## Before Deploying

- [ ] Bot token added to code
- [ ] Paystack secret key added to code  
- [ ] All files in one folder
- [ ] Ran `pip install -r requirements.txt`
- [ ] Ran `python test_bot.py` (saw ✅ checks)
- [ ] Tested bot locally with `python mtn_data_bot.py`
- [ ] Bot responded to `/start` on Telegram

## GitHub Setup

- [ ] Created GitHub account
- [ ] Created new repository "mtn-data-bot"
- [ ] Uploaded all files from `fixed_bot` folder
- [ ] Repository shows all 10+ files

## Render Deployment

- [ ] Created Render account
- [ ] Created new Web Service
- [ ] Connected GitHub repository
- [ ] Deployment succeeded (green check)
- [ ] Got Render URL (e.g., https://mtn-data-bot-xxxx.onrender.com)

## Environment Variables (in Render)

- [ ] Added `BOT_TOKEN`
- [ ] Added `PAYSTACK_SECRET`
- [ ] Added `WEBHOOK_URL` with correct Render URL
- [ ] Clicked "Save Changes"
- [ ] Service restarted automatically

## Paystack Configuration

- [ ] Logged into Paystack dashboard
- [ ] Went to Settings → Webhooks
- [ ] Added webhook: `https://YOUR-RENDER-URL.onrender.com/paystack_webhook`
- [ ] Saved webhook

## Final Testing

- [ ] Opened Telegram
- [ ] Sent `/start` to bot
- [ ] Saw welcome message with balance
- [ ] Clicked "💳 Deposit Money"
- [ ] Entered amount (e.g., 10)
- [ ] Entered phone number
- [ ] Received MoMo prompt on phone
- [ ] Completed payment
- [ ] Bot sent confirmation message
- [ ] Balance updated automatically
- [ ] Clicked "🛒 Buy Data"
- [ ] Selected a bundle
- [ ] Entered MTN number
- [ ] Confirmed purchase
- [ ] Order saved to database

## Verification

- [ ] Checked Render logs (no errors)
- [ ] Visited `https://YOUR-RENDER-URL.onrender.com/health` (shows "healthy")
- [ ] Bot stays online for 1+ hour
- [ ] Made multiple test deposits
- [ ] Made multiple test purchases
- [ ] All transactions recorded

## If Something Failed

Check SETUP_GUIDE.md section "🐛 Troubleshooting" for solutions.

## Optional: Keep Render Alive

Free Render apps sleep after 15 minutes. To keep awake:

- [ ] Signed up at uptimerobot.com
- [ ] Added monitor for: `https://YOUR-RENDER-URL.onrender.com/health`
- [ ] Set interval to 5 minutes

---

## 🎉 ALL DONE?

Your automated data bundle business is now live 24/7!

**Next Phase:** Connect vendor API for automatic data delivery

**Celebrate:** You just built and deployed a professional automated system! 🚀
