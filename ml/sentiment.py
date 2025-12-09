from transformers import pipeline

# Загружаем модель ОДИН РАЗ при импорте модуля
_sentiment_pipeline = pipeline(
    task="text-classification",
    model="tabularisai/multilingual-sentiment-analysis",
    tokenizer="tabularisai/multilingual-sentiment-analysis",
    device="cpu"
)
# Ключи — точь-в-точь как возвращаются из модели
LABEL_MAP = {
    "Very Negative": "Очень негативная",
    "Negative": "Негативная",
    "Neutral": "Нейтральная",
    "Positive": "Позитивная",
    "Very Positive": "Очень позитивная"
}

# Mapping for internal filtering in bot
FILTER_LABELS = {
    "Very Negative": "VERY_NEGATIVE",
    "Negative": "NEGATIVE",
    "Neutral": "NEUTRAL",
    "Positive": "POSITIVE",
    "Very Positive": "VERY_POSITIVE"
}


def analyze_sentiment(text: str) -> dict:
    if not text or not text.strip():
        return {"label": "Neutral", "score": 1.0}

    truncated = text[:512]
    result = _sentiment_pipeline(truncated)
    raw_label = result[0]["label"]  # ← НЕ трогаем: "Positive", "Very Negative" и т.д.
    score = float(result[0]["score"])

    internal_label = FILTER_LABELS.get(raw_label, "NEUTRAL")

    return {"label": raw_label, "score": score, "internal_label": internal_label}


def get_sentiment_label_ru(label_en: str) -> str:
    return LABEL_MAP.get(label_en, "Неизвестная тональность")