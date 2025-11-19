import requests
from config.settings import NEWS_API_KEY


def fetch_news(query="technology", language="ru", page_size=3):
    """
    Получает свежие статьи по ключевому слову через NewsAPI.

    Args:
        query (str): тема для поиска (например, "политика", "наука")
        language (str): язык статей ('ru', 'en' и др.)
        page_size (int): сколько статей вернуть (max 100, но free tier = 20)

    Returns:
        list[dict]: список статей с полями title, description, url
    """
    url = "https://newsapi.org/v2/everything"
    params = {
        "q": query,
        "language": language,
        "pageSize": page_size,
        "sortBy": "publishedAt",
        "apiKey": NEWS_API_KEY
    }

    try:
        response = requests.get(url, params=params, timeout=10)
        response.raise_for_status()
        data = response.json()
        articles = data.get("articles", [])
        # Форматируем для удобства
        return [
            {
                "title": a.get("title", "Без заголовка"),
                "description": a.get("description", "Нет описания"),
                "url": a.get("url", "#")
            }
            for a in articles if a.get("title") and a.get("url")
        ]
    except Exception as e:
        print(f"[Ошибка NewsAPI]: {e}")
        return []