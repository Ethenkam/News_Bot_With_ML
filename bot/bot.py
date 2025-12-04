import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from telegram import ReplyKeyboardMarkup
from telegram.ext import (
    Application, CommandHandler, MessageHandler, ContextTypes, filters
)
import logging
from telegram import Update
from config.settings import TELEGRAM_BOT_TOKEN
from api.news import fetch_news
from ml.sentiment import analyze_sentiment, get_sentiment_label_ru
from ml.category import predict_category
# Логирование
logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO
)
# Категории из модели классификации новостей
CATEGORIES = [
    "Мир", "Наука и техника", "Спорт", "Среда обитания", "Экономика", "Любые"
]

# Варианты тональности
SENTIMENT_OPTIONS = ["Позитивные", "Негативные", "Нейтральные", "Все"]
async def analyze_news_for_user(article_text: str, update: Update):
    sent = analyze_sentiment(article_text)

    label_ru = get_sentiment_label_ru(sent["label"])
    score = sent["score"]

    await update.message.reply_text(
        f"📊 Тональность: {label_ru} ({score:.1%})"
    )
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    if user_id in shown_articles:
        shown_articles[user_id].clear()
        
    await update.message.reply_text(
        "Выберите категорию новостей:",
        reply_markup=get_category_keyboard()
    )
async def handle_category(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = update.message.text
    if text in CATEGORIES:
        user_id = update.effective_user.id
        user_category_choice[user_id] = text
        await update.message.reply_text(
            "Какую тональность показывать?",
            reply_markup=get_sentiment_keyboard()
        )
    else:
        await update.message.reply_text(
            "Пожалуйста, выберите категорию из кнопок:",
            reply_markup=get_category_keyboard()
        )


async def handle_sentiment(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    sentiment_choice = update.message.text

    if sentiment_choice not in SENTIMENT_OPTIONS:
        await update.message.reply_text(
            "Пожалуйста, выберите тональность из кнопок:",
            reply_markup=get_sentiment_keyboard()
        )
        return

    if user_id not in user_category_choice:
        await update.message.reply_text("Сначала выберите категорию: /start")
        return

    category = user_category_choice[user_id]
    if category == "Любые":
        await update.message.reply_text(f"Ищу {sentiment_choice.lower()} новости по всем темам...\n"
                                       "Это может занять немного времени, так как мы анализируем много новостей.")
    else:
        await update.message.reply_text(f"Ищу {sentiment_choice.lower()} новости по теме: {category}...\n"
                                       "Это может занять немного времени, так как мы анализируем много новостей.")

    if user_id not in shown_articles:
        shown_articles[user_id] = set()

    # Получаем МНОГО новостей (50), чтобы отфильтровать их через МОЙ классификатор
    articles = fetch_news(query="новости", language="ru", page_size=100)
    if not articles:
        await update.message.reply_text("Не удалось загрузить новости.")
        return
    if not articles:
        await update.message.reply_text("Не удалось загрузить новости.")
        return

    # Маппинг тональности
    sentiment_filter = None
    if sentiment_choice == "Позитивные":
        sentiment_filter = {"POSITIVE", "VERY_POSITIVE"}
    elif sentiment_choice == "Негативные":
        sentiment_filter = {"NEGATIVE", "VERY_NEGATIVE"}
    elif sentiment_choice == "Нейтральные":
        sentiment_filter = {"NEUTRAL"}


    shown = 0
    checked = 0
    for a in articles:
        if shown >= 3 or checked >= 200:
            break

        full_text = (a["title"] + " " + a.get("description", "")).strip()

        checked += 1

        if category != "Любые":
            predicted_cat = predict_category(full_text)
            if predicted_cat != category:
                continue

        # 2. Анализируем тональность
        sent = analyze_sentiment(full_text)
        if sentiment_filter and sent["internal_label"] not in sentiment_filter:
            continue

        # Skip if article was already shown to this user
        if user_id in shown_articles and a["url"] in shown_articles[user_id]:
            continue

        # 3. Отправляем пользователю
        label_ru = get_sentiment_label_ru(sent["label"])
        message = (
            f"📰 <b>{a['title']}</b>\n"
            f"{a['description']}\n"
            f"📊 Тональность: {label_ru} ({sent['score']:.1%})\n"
            f"<a href='{a['url']}'>Читать далее</a>"
        )
        await update.message.reply_text(message, parse_mode="HTML", disable_web_page_preview=True)
        shown_articles[user_id].add(a["url"])
        shown += 1

        if len(shown_articles[user_id]) > 100:
            urls_to_remove = list(shown_articles[user_id])[:-50]
            for url in urls_to_remove:
                shown_articles[user_id].discard(url)

    if shown == 0:
        if sentiment_choice == "Все":
            await update.message.reply_text(
                "Не удалось найти подходящих новостей. Попробуйте выбрать другую категорию."
            )
        else:
            await update.message.reply_text(
                f"Не удалось найти {sentiment_choice.lower()} новости по теме {category}. "
                "Попробуйте выбрать другую категорию или «Все» для просмотра всех новостей.\n"
                "Примечание: Новости обычно публикуются в нейтральном тоне, поэтому позитивные и негативные могут встречаться редко."
            )

    await update.message.reply_text(
        "Хотите выбрать другую категорию?",
        reply_markup=get_category_keyboard()
    )

    # Предложить начать заново
    await update.message.reply_text("Хотите выбрать другую категорию?", reply_markup=get_category_keyboard())
async def news(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = " ".join(context.args) if context.args else "технологии"
    await update.message.reply_text(f"Ищу новости по теме: {query}...")

    articles = fetch_news(query=query, language="ru", page_size=3)
    if not articles:
        await update.message.reply_text("К сожалению, ничего не нашёл")
        return

    for i, a in enumerate(articles, 1):
        # Собираем текст для анализа: заголовок + описание
        full_text = (a["title"] + " " + a.get("description", "")).strip()

        # Анализируем тональность
        sent = analyze_sentiment(full_text)
        label_ru = get_sentiment_label_ru(sent["label"])
        score_percent = f"{sent['score']:.1%}"

        # Формируем сообщение
        message = (
            f"📰 <b>{i}. {a['title']}</b>\n"
            f"{a['description']}\n"
            f"📊 Тональность: {label_ru} ({score_percent})\n"
            f"<a href='{a['url']}'>Читать далее</a>"
        )
        await update.message.reply_text(message, parse_mode="HTML", disable_web_page_preview=True)

def get_category_keyboard():
    buttons = [[cat] for cat in CATEGORIES]  # по одной кнопке в строке
    return ReplyKeyboardMarkup(buttons, resize_keyboard=True, one_time_keyboard=True)

def get_sentiment_keyboard():
    buttons = [[opt] for opt in SENTIMENT_OPTIONS]
    return ReplyKeyboardMarkup(buttons, resize_keyboard=True, one_time_keyboard=True)
# Простое хранилище: user_id → выбранная категория
user_category_choice = {}

# Хранилище для уже показанных новостей: user_id → set of shown article URLs
shown_articles = {}

def main():
    if not TELEGRAM_BOT_TOKEN:
        raise ValueError("Не указан TELEGRAM_BOT_TOKEN в .env!")

    app = Application.builder().token(TELEGRAM_BOT_TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(MessageHandler(filters.Text(CATEGORIES), handle_category))
    app.add_handler(MessageHandler(filters.Text(SENTIMENT_OPTIONS), handle_sentiment))

    print("Бот запущен...")
    app.run_polling()


if __name__ == "__main__":
    main()