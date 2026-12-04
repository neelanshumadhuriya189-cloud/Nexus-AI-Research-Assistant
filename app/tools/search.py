import os

from dotenv import load_dotenv
from tavily import TavilyClient

load_dotenv()


def search_web(query: str, max_results: int = 5) -> list:
    """Search the web and return relevant results."""

    api_key = os.getenv("TAVILY_API_KEY")

    if not api_key:
        raise ValueError("TAVILY_API_KEY is missing from the .env file.")

    client = TavilyClient(api_key=api_key)

    response = client.search(
        query=query,
        max_results=max_results,
        search_depth="advanced",
        include_answer=False,
    )

    return response.get("results", [])


if __name__ == "__main__":
    test_queries = [
        "Latest applications of Generative AI in healthcare",
        "Latest applications of Generative AI in education",
        "Latest applications of Generative AI in finance",
    ]

    for query in test_queries:
        print("\n" + "=" * 60)
        print("SEARCH:", query)
        print("=" * 60)

        results = search_web(query, max_results=3)

        for result in results:
            print("\nTITLE:", result.get("title"))
            print("URL:", result.get("url"))
            print("CONTENT:", result.get("content", "")[:500])