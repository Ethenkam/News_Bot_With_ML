from transformers import pipeline

# Загружаем модель ОДИН РАЗ при импорте модуля
_sentiment_pipeline = pipeline(
    task="text-classification",
    model="tabularisai/multilingual-sentiment-analysis",
    tokenizer="tabularisai/multilingual-sentiment-analysis",
    device="xpu"
)
LABEL_MAP = {
    "VERY_NEGATIVE": "Очень негативная",
    "NEGATIVE": "Негативная",
    "NEUTRAL": "Нейтральная",
    "POSITIVE": "Позитивная",
    "VERY_POSITIVE": "Очень позитивная"
}

def analyze_sentiment(text: str) -> dict:
    if not text or not text.strip():
        return {"label": "NEUTRAL", "score": 1.0}

    # Обрезаем до 512 символов (грубо, но работает для быстрого прототипа)
    # Для продакшена — лучше токенизировать и урезать по токенам
    truncated_text = text[:512]

    result = _sentiment_pipeline(truncated_text)
    # pipeline возвращает список, берем первый элемент
    return {
        "label": result[0]["label"].upper(),  # например: "POSITIVE"
        "score": float(result[0]["score"])
    }
def get_sentiment_label_ru(label_en: str) -> str:
    return LABEL_MAP.get(label_en, label_en)