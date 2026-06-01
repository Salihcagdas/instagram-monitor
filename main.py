from instagrapi import Client
import sqlite3
import time
from datetime import datetime
import telebot
import os
import sys

# ===================== AYARLAR =====================
INSTAGRAM_USERNAME = "salihcgdas"
INSTAGRAM_PASSWORD = "Salih.1905."

TARGET_USERNAME = "elifitik_"   # Örnek: "taylorswift"

TELEGRAM_TOKEN = "8563919761:AAHmenRxNew8tBlRy2R0p7kh0yKAylw8GOM"
TELEGRAM_CHAT_ID = "1118622200"

CHECK_INTERVAL = 1500   # 25 dakika (daha az ban riski için)
# ===================================================

print("🤖 Instagram Takipçi Botu Başladı...")

cl = Client()
cl.login(INSTAGRAM_USERNAME, INSTAGRAM_PASSWORD)
print("✅ Instagram'a giriş yapıldı.")

bot = telebot.TeleBot(TELEGRAM_TOKEN)

# Veritabanı
conn = sqlite3.connect('instagram_monitor.db')
c = conn.cursor()
c.execute('''CREATE TABLE IF NOT EXISTS followers (
                user_id TEXT PRIMARY KEY,
                username TEXT,
                full_name TEXT,
                checked_at TEXT
            )''')
conn.commit()

def send_telegram(message):
    try:
        bot.send_message(TELEGRAM_CHAT_ID, message, parse_mode='Markdown')
    except:
        print("❌ Telegram mesajı gönderilemedi.")

def check_new_followers():
    try:
        print(f"[{datetime.now().strftime('%H:%M:%S')}] Kontrol ediliyor → @{TARGET_USERNAME}")
        
        target_user = cl.user_info_by_username(TARGET_USERNAME)
        current_followers = cl.user_followers(target_user.pk, amount=0)
        
        c.execute("SELECT user_id FROM followers")
        old_followers = {row[0] for row in c.fetchall()}
        
        new_followers = []
        
        for uid, user in current_followers.items():
            if uid not in old_followers:
                new_followers.append(user)
                c.execute("INSERT OR REPLACE INTO followers VALUES (?, ?, ?, ?)",
                         (uid, user.username, user.full_name, datetime.now().strftime("%Y-%m-%d %H:%M")))
        
        if new_followers:
            print(f"🆕 {len(new_followers)} yeni takipçi bulundu!")
            for user in new_followers:
                mesaj = f"""🆕 **Yeni Takipçi Bulundu!**

👤 {user.full_name or 'İsim yok'}
🔖 @{user.username}
🔗 https://instagram.com/{user.username}
🕒 {datetime.now().strftime('%d.%m.%Y %H:%M')}"""
                
                send_telegram(mesaj)
                time.sleep(1.5)
        else:
            print("✅ Yeni takipçi yok.")
            
        conn.commit()
        
    except Exception as e:
        error_msg = str(e)[:200]
        print(f"❌ Hata: {error_msg}")
        send_telegram(f"⚠️ Botta hata oluştu:\n`{error_msg}`")

# ===================== SÜREKLİ ÇALIŞMA =====================
if __name__ == "__main__":
    print(f"@{TARGET_USERNAME} hesabı izleniyor. Her {CHECK_INTERVAL//60} dakikada bir kontrol edilecek.")
    
    while True:
        check_new_followers()
        time.sleep(CHECK_INTERVAL)