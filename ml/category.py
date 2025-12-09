# ТУТ ИСПОЛЬЗУЕТСЯ ОБУЧЕННАЯ МНОЙ МОДЕЛЬ

from transformers import pipeline

# Модель уже возвращает категории на русском: "Экономика", "Спорт" и т.д.
_category_pipeline = pipeline(
    "text-classification",
    model="Ethencam/lenta-news-classifier-xlm-roberta",
    tokenizer="Ethencam/lenta-news-classifier-xlm-roberta",
    device="cpu"  # для GPU/XPU
)

def predict_category(text: str) -> str:
    """Возвращает категорию как строку на русском: 'Наука и техника', 'Экономика' и т.д."""
    if not text or not text.strip():
        return "Неизвестно"
    # Обрезаем, чтобы уложиться в лимит (~512 символов)
    truncated = text[:512]
    result = _category_pipeline(truncated)
    return result[0]["label"]