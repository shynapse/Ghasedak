# 🌸 Ghasedak Poem Bot

Ghasedak is a Telegram bot that delivers a beautiful Persian poem to users every day. It allows users to choose their preferred delivery time and can also be added to Telegram groups to share a daily poem with all members.

Designed with simplicity and reliability in mind, the bot is built using **python-telegram-bot**, stores data in **SQLite**, and is optimized for deployment on **cPanel shared hosting using Passenger**.

---

## ✨ Features

* 📖 Large and diverse Persian poetry collection
* ⏰ Custom daily delivery time for each user
* 👥 Support for Telegram groups
* 💾 SQLite database for user preferences
* 📝 Logging for both bot activity and scheduled tasks
* ⏳ Daily poem delivery using Cron Jobs
* 🚀 Optimized for cPanel + Passenger deployment

---

## 🛠 Tech Stack

* Python 3.11+
* python-telegram-bot
* SQLite
* Cron Jobs
* Passenger (cPanel)
* Logging

---

## 📂 Project Structure

```text
Ghasedak/
│
├── logs/
├── main.py              # Telegram bot
├── cron.py              # Daily poem sender
├── db.py                # Database operations
├── config.py            # Bot Token and Poems
├── requirements.txt
└── README.md
```

---

## 🚀 Installation

Clone the repository:

```bash
git clone https://github.com/yourusername/Ghasedak.git
cd Ghasedak
```

Create a virtual environment:

```bash
python -m venv .venv
```

Activate it:

Windows

```bash
.venv\Scripts\activate
```

Linux

```bash
source .venv/bin/activate
```

Install dependencies:

```bash
pip install -r requirements.txt
```

---

## ⚙ Configuration

Create a configuration file (or environment variables) containing your Telegram Bot Token.

Example:

```python
TOKEN = "YOUR_BOT_TOKEN"
```

---

## ⏰ Cron Job

Daily poem delivery is handled by a separate script (`cron.py`) instead of running a background scheduler.

Example cPanel Cron command:

```bash
/home/USERNAME/virtualenv/Ghasedak/3.11/bin/python /home/USERNAME/Ghasedak/cron.py
```

---

## 🌐 Deployment

This project is designed to run on **cPanel shared hosting** using **Passenger**.

The Telegram bot runs continuously through Passenger, while scheduled poem delivery is performed independently by a cPanel Cron Job.

This architecture avoids background threads and provides a more stable deployment on shared hosting environments.

---

## 📜 License

This project is released under the MIT License.

Feel free to use, modify and improve it.
