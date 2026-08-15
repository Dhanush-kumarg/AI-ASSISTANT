import requests

def get_headlines():
    api_key = "81e1e6750c3a4f638e1f7408b93e292b"  # ⬅️ Replace this with your real NewsAPI key
    url = (
        f"https://newsapi.org/v2/top-headlines?"
        f"country=in&"
        f"apiKey={api_key}"
    )

    try:
        response = requests.get(url)
        data = response.json()

        if data["status"] == "ok":
            articles = data["articles"][:5]  # Get top 5 headlines
            headlines = [f"{i+1}. {article['title']}" for i, article in enumerate(articles)]
            return "\n".join(headlines)
        else:
            return "Sorry, I couldn't fetch the news at this moment."

    except Exception as e:
        return f"An error occurred while fetching news: {str(e)}"
