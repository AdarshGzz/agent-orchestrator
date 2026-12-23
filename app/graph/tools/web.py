from tavily import TavilyClient

from app.core.config import settings
from app.core.logging import get_logger


logger = get_logger(__name__)


def web_search(query: str, max_results: int = 5) -> list[dict]:
    """
    Search the web using Tavily.

    Returns structured results containing
    title, URL, and content.
    """

    if not query.strip():
        raise ValueError("Search query cannot be empty")

    if not settings.TAVILY_API_KEY:
        raise ValueError("Tavily API key is not configured")

    max_results = max(1, min(max_results, 10))

    logger.info("Web search started")

    client = TavilyClient(api_key=settings.TAVILY_API_KEY)

    response = client.search(
        query=query,
        search_depth="basic",
        max_results=max_results,
    )

    results = []

    for item in response.get("results", []):
        results.append(
            {
                "title": item.get("title", ""),
                "url": item.get("url", ""),
                "content": item.get("content", ""),
            }
        )

    logger.info("Web search completed: %s results", len(results))

    return results


def fetch_webpage(url: str) -> dict:
    """
    Retrieve webpage content using Tavily.

    Returns the source URL and extracted content.
    """

    if not url.strip():
        raise ValueError("Webpage URL cannot be empty")

    if not url.startswith(("http://", "https://")):
        raise ValueError("Invalid webpage URL")

    if not settings.TAVILY_API_KEY:
        raise ValueError("Tavily API key is not configured")

    logger.info("Webpage retrieval started")

    client = TavilyClient(api_key=settings.TAVILY_API_KEY)

    response = client.extract(
        urls=[url],
    )

    results = response.get("results", [])

    if not results:
        raise ValueError("No webpage content retrieved")

    result = results[0]

    content = result.get("raw_content", "")

    logger.info("Webpage retrieval completed")

    return {
        "url": result.get("url", url),
        "content": content[:10000],
    }