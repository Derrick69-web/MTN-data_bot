# 🤖 MTN Data Bundle Bot

Automated Telegram bot for selling MTN non-expiry data bundles with Paystack payment integration.

## ✨ Features

- 💬 **Telegram Bot Interface** - Easy ordering through Telegram
- 💳 **Automated Payments** - MoMo payments via Paystack
- 💰 **Wallet System** - Customers deposit once, buy multiple times
- 📦 **Data Bundles** - 1GB to 50GB packages
- 📜 **Transaction History** - Track all payments and orders
- 🔄 **Auto-Delivery** - Ready for vendor API integration
- 🌐 **24/7 Operation** - Hosted on Render

## 🚀 Quick Start

See [SETUP_GUIDE.md](SETUP_GUIDE.md) for detailed instructions.

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

### 2. Configure Bot
Edit `mtn_data_bot.py` lines 17-19 with your credentials:
- Telegram Bot Token (from @BotFather)
- Paystack Secret Key
- Webhook URL (after Render deployment)

### 3. Test Locally
```bash
python test_bot.py
python mtn_data_bot.py
```

### 4. Deploy to Render
- Push code to GitHub
- Connect repository to Render
- Set environment variables
- Deploy!

## 📦 Project Structure

```
├── mtn_data_bot.py      # Main Telegram bot
├── webhook_server.py    # Paystack webhook handler
├── database.py          # SQLite database
├── run.py              # Combined runner
├── requirements.txt     # Dependencies
├── render.yaml         # Render config
└── SETUP_GUIDE.md      # Complete setup instructions
```

## 💻 Tech Stack

- **Python 3.11**
- **python-telegram-bot** - Telegram Bot API
- **Flask** - Webhook server
- **SQLite** - Database
- **Paystack** - Payment processing
- **Render** - Hosting

## 🎯 Roadmap

- [x] Basic bot with menu system
- [x] Wallet deposit via Paystack
- [x] Bundle selection and ordering
- [x] Transaction history
- [ ] Vendor API integration (auto-delivery)
- [ ] Admin dashboard
- [ ] WhatsApp integration
- [ ] Customer analytics

## 📝 License

This project is for educational and business purposes.

## 🤝 Support

For issues or questions, check the SETUP_GUIDE.md or open an issue.

---

**Built with ❤️ for automated data bundle business**
