import os
import sys
import telebot
import random
import imaplib
import email
from email.header import decode_header
import threading

# ==================== 100% CORRECT CONFIGURATION ====================
API_TOKEN = '6889587318:AAHbmqAhDDYRIZrl-Qnm7PiIUtDHU58YhN8'
bot = telebot.TeleBot(API_TOKEN)

IMAP_SERVER = 'mail.sudipbio.pro'
IMAP_USER = 'admin@sudipbio.pro'
IMAP_PASS = 'Sudip1221@'  # Tumhare mutabik password update kar diya hai!

MY_DOMAINS = ["sudipbio.pro"]

FIRST_PART = ["amit", "rahul", "rohit", "vikram", "tanmay", "sanjay", "deepak", "animesh", "alok", "abhi", "raj", "sunil", "ajay", "vijay", "pankaj"]
SECOND_PART = ["kumar", "singh", "sharma", "verma", "das", "mondal", "gupta", "roy", "sen", "joshi", "bose", "paul", "mishra", "yadav"]

def gen_automatic_indian_username():
    f = random.choice(FIRST_PART)
    s = random.choice(SECOND_PART)
    num = random.randint(10, 999)
    return f"{f}{s}{num}".lower().replace(" ", "")

# ==================== BOT COMMAND HANDLERS ====================
@bot.message_handler(commands=['start', 'gen'])
def generate_mail(message):
    chat_id = message.chat.id
    username = gen_automatic_indian_username()
    domain = random.choice(MY_DOMAINS)
    fake_email = f"{username}@{domain}"
    
    markup = telebot.types.InlineKeyboardMarkup()
    refresh_btn = telebot.types.InlineKeyboardButton("🔄 Live OTP / Check Inbox", callback_data=f"chk_{fake_email}")
    markup.add(refresh_btn)
    
    welcome_msg = (
        f"🇮🇳 **Automatic Indian Fake Mail Ready!** 🇮🇳\n\n"
        f"📧 **Email:** `{fake_email}`\n\n"
        f"✨ Is email ko use karo, aur OTP aane par neeche diye gaye button par click karo. Bot khud server se OTP nikal lega!"
    )
    bot.send_message(chat_id, welcome_msg, parse_mode="Markdown", reply_markup=markup)

@bot.callback_query_handler(func=lambda call: call.data.startswith('chk_'))
def check_otp_live(call):
    fake_email = call.data.split('_')[1]
    chat_id = call.message.chat.id
    bot.answer_callback_query(call.id, "⏳ Server se OTP check kiya ja raha hai...")
    
    try:
        mail = imaplib.IMAP4_SSL(IMAP_SERVER)
        mail.login(IMAP_USER, IMAP_PASS)
        mail.select("Inbox")
        
        status, messages = mail.search(None, "ALL")
        mail_ids = messages[0].split()
        
        if not mail_ids:
            bot.send_message(chat_id, "📬 Inbox abhi khali hai. Thoda ruk kar fir se try karein!")
            mail.logout()
            return
            
        last_mails = mail_ids[-10:]
        last_mails.reverse()
        found = False
        
        for m_id in last_mails:
            res, msg_data = mail.fetch(m_id, "(RFC822)")
            for response_part in msg_data:
                if isinstance(response_part, tuple):
                    msg = email.message_from_bytes(response_part[1])
                    to_header = str(msg.get("To")).lower()
                    
                    if fake_email in to_header:
                        subject, encoding = decode_header(msg["Subject"])[0]
                        if isinstance(subject, bytes):
                            subject = subject.decode(encoding or "utf-8")
                        
                        body = ""
                        if msg.is_multipart():
                            for part in msg.walk():
                                content_type = part.get_content_type()
                                if content_type == "text/plain":
                                    body = part.get_payload(decode=True).decode(errors="ignore")
                                    break
                        else:
                            body = msg.get_payload(decode=True).decode(errors="ignore")
                            
                        otp_msg = (
                            f"✨ **Naya Mail Mil Gaya!** ✨\n\n"
                            f"📧 **For:** `{fake_email}`\n"
                            f"📝 **Subject:** {subject}\n"
                            f"💬 **Message Content:**\n`{body[:400]}`"
                        )
                        bot.send_message(chat_id, otp_msg, parse_mode="Markdown")
                        found = True
                        break
            if found:
                break
                
        if not found:
            bot.send_message(chat_id, "⏳ Abhi tak is email par koi mail nahi aaya. Ek baar fir refresh dabayein.")
        mail.logout()
        
    except Exception as e:
        bot.send_message(chat_id, f"❌ Error connecting to server: {str(e)}")

# ==================== CPANEL BACKGROUND RUNNER ====================
threading.Thread(target=bot.infinity_polling, daemon=True).start()

def application(environ, start_response):
    start_response('200 OK', [('Content-Type', 'text/plain')])
    return [b"Indian Temp Mail Bot is Live with All Correct Details!"]
