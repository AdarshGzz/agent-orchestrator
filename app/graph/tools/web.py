from tavily import TavilyClient

from app.core.config import settings
from app.core.logging import get_logger
from urllib.parse import urlparse

logger = get_logger(__name__)


def web_search(query: str, max_results: int = 5) -> list[dict]:
    """
    Search the web using Tavily.

    Returns structured results containing
    title, URL, and content.   """
    
    if not isinstance(query, str) or not query.strip():
        raise ValueError("Search query cannot be empty")

    if len(query) > 500:
        raise ValueError("Search query exceeds 500 characters")

    if type(max_results) is not int:
        raise ValueError("max_results must be an integer")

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

    if len(url) > 2048:
        raise ValueError("Webpage URL exceeds allowed length")

    parsed_url = urlparse(url)

    if parsed_url.scheme not in ("http", "https"):
        raise ValueError("Unsupported URL scheme")

    if not parsed_url.netloc:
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