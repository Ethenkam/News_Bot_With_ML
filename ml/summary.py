from transformers import pipeline

# Загружаем модель для суммаризации
# Используем rut5_base_sum_gazeta, так как она легче mBART и хорошо работает с новостями на русском
_summary_pipeline = pipeline(
    "summarization",
    model="IlyaGusev/rut5_base_sum_gazeta",
    tokenizer="IlyaGusev/rut5_base_sum_gazeta",
    device="cpu"
)

def summarize_text(text: str) -> str:
    """
    Генерирует краткое содержание (summary) текста.
    """
    if not text or len(text.strip()) < 50:
        return text  # Слишком короткий текст нет смысла сокращать

    # Обрезаем входной текст, так как модели имеют лимит (обычно 512 или 1024 токенов)
    # rut5 поддерживает больше, но для скорости и экономии памяти лучше ограничить.
    truncated = text[:2000]

    try:
        # max_length - максимальная длина саммари
        # min_length - минимальная длина саммари
        result = _summary_pipeline(truncated, max_length=200, min_length=30, do_sample=False)
        return result[0]['summary_text']
    except Exception as e:
        print(f"Error in summarization: {e}")
        return text
