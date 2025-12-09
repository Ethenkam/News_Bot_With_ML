from transformers import pipeline
# Используем rut5_base_sum_gazeta, так как она легче mBART и хорошо работает с новостями на русском
_summary_pipeline = pipeline(
    "summarization",
    model="IlyaGusev/rut5_base_sum_gazeta",
    tokenizer="IlyaGusev/rut5_base_sum_gazeta",
    device="xpu"
)

def summarize_text(text: str) -> str:

    if not text or len(text.strip()) < 50:
        return text  # Слишком короткий текст нет смысла сокращать

    truncated = text[:2048]

    try:
        result = _summary_pipeline(truncated, max_length=100, min_length=10, do_sample=False)
        return result[0]['summary_text']
    except Exception as e:
        print(f"Error in summarization: {e}")
        return text
