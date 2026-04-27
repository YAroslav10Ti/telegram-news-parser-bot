import telebot
import requests
from bs4 import BeautifulSoup
import sqlite3
import time


import os
from dotenv import load_dotenv

load_dotenv()

BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")

if not BOT_TOKEN:
    raise RuntimeError("TELEGRAM_BOT_TOKEN not set")

CHANNEL_ID = os.getenv("CHANNEL_ID")
bot = telebot.TeleBot(BOT_TOKEN)


def setup_db():
    conn = sqlite3.connect('news.db')
    conn.execute('CREATE TABLE IF NOT EXISTS news (title TEXT UNIQUE)')
    conn.commit()
    conn.close()

setup_db()

def news_exists(title):
    conn = sqlite3.connect('news.db')
    result = conn.execute('SELECT 1 FROM news WHERE title = ?', (title,)).fetchone()
    conn.close()
    return result is not None

def save_news(title):
    conn = sqlite3.connect('news.db')
    conn.execute('INSERT OR IGNORE INTO news (title) VALUES (?)', (title,))
    conn.commit()
    conn.close()

# === ПАРСЕР ===
def get_news():
    try:
        response = requests.get('https://lenta.ru/rss/news', timeout=10)
        soup = BeautifulSoup(response.content, 'xml')
        
        new_news = []
        for item in soup.find_all('item')[:3]:
            title = item.find('title').text.strip()
            link = item.find('link').text.strip()
            
            if not news_exists(title):
                save_news(title)
                new_news.append({'title': title, 'url': link})
                print(f"✅ Новая: {title}")
        
        return new_news
    except:
        return []

# === ОТПРАВКА В КАНАЛ ===
def send_to_channel():
    news_list = get_news()
    
    if news_list:
        for news in news_list:
            message = f"📰 {news['title']}\n🔗 {news['url']}"
            try:
                bot.send_message(CHANNEL_ID, message)
                print(f"✅ Отправлено в канал: {news['title'][:50]}...")
                time.sleep(2)
            except Exception as e:
                print(f"❌ Ошибка отправки: {e}")
        return len(news_list)
    return 0

# === КОМАНДЫ БОТА ===
@bot.message_handler(commands=['start'])
def start(msg):
    bot.send_message(msg.chat.id, 
        f"🤖 Бот-парсер Lenta.ru\n\n"
        f"Канал: {CHANNEL_ID}\n\n"
        "Команды:\n"
        "/post - отправить новости в канал\n"
        "/stats - статистика"
    )

@bot.message_handler(commands=['post'])
def post_news(msg):
    bot.send_message(msg.chat.id, "🔄 Отправляю новости в канал...")
    count = send_to_channel()
    bot.send_message(msg.chat.id, f"✅ Отправлено новостей: {count}")

@bot.message_handler(commands=['stats'])
def stats(msg):
    conn = sqlite3.connect('news.db')
    count = conn.execute('SELECT COUNT(*) FROM news').fetchone()[0]
    conn.close()
    bot.send_message(msg.chat.id, f"📊 Всего новостей в базе: {count}")

# === АВТОМАТИЧЕСКАЯ ОТПРАВКА ===
import threading
import schedule

def auto_sender():
    """Автоматическая отправка каждые 2 часа"""
    while True:
        schedule.every(2).hours.do(send_to_channel)
        schedule.run_pending()
        time.sleep(60)

# Запускаем авто-отправку в фоне
threading.Thread(target=auto_sender, daemon=True).start()

# === ЗАПУСК ===
print(f"🚀 Бот запущен! Канал: {CHANNEL_ID}")
print("💡 Команды: /start, /post, /stats")
bot.polling()