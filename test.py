from transformers import pipeline

pipe = pipeline(
    task="text-classification",
    model="tabularisai/multilingual-sentiment-analysis",
    tokenizer="tabularisai/multilingual-sentiment-analysis",
    device="xpu"
)

texts = [
    "Я очень доволен этой новостью!",
    "Это ужасная трагедия...",
    "Сегодня в Москве 15 градусов."
]

for t in texts:
    result = pipe(t)
    print(f"Текст: {t}")
    print(f"Сырой вывод: {result}\n")