# Telegram News Parser Bot

Бот для парсинга новостей с Lenta.ru и автоматической отправки в Telegram-канал.

## Функциональность

- Парсинг RSS-ленты новостей
- Фильтрация дубликатов
- Сохранение в SQLite
- Отправка новостей в Telegram канал
- Команды:
/post — отправить новости  
/stats — статистика  

- Автоматическая отправка каждые 2 часа

## Технологии

- Python
- pyTelegramBotAPI
- SQLite
- requests
- BeautifulSoup
- schedule

## Структура

- bot.py — основной код
- requirements.txt — зависимости

## Установка

```bash
pip install -r requirements.txt