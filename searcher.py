import logging
import concurrent.futures
import asyncio
from typing import List, Dict
from config import logger
from ddgs import DDGS

# Async DuckDuckGo search wrapper
async def search_web(query: str, max_results: int = 5) -> List[Dict]:
    results = []
    loop = asyncio.get_running_loop()
    with DDGS() as ddgs:
        search_results = await loop.run_in_executor(
            None, lambda: list(ddgs.text(query, max_results=max_results, region="us-en"))
        )

    for r in search_results:
        results.append(
            {
                "title": r.get("title", ""),
                "url": r.get("href", ""),
                "snippet": r.get("body", "")
            }
        )
    return results


# Main function (synchronous entrypoint for your pipeline)
def collect_search_results(enhanced_queries: List[str]) -> List[Dict]:
    """
    Run searches on enhanced queries and collect results.
    Each result is a dict with query, title, content (snippet), url.
    """
    logger.info(f"Searching for {len(enhanced_queries)} queries with DDGS")
    all_results = []

    async def run_all():
        tasks = [search_web(q, max_results=5) for q in enhanced_queries]
        results_per_query = await asyncio.gather(*tasks)

        # Flatten + attach query field
        for query, res_list in zip(enhanced_queries, results_per_query):
            for r in res_list:
                all_results.append({
                    "query": query,
                    "title": r["title"],
                    "content": r["snippet"],
                    "url": r["url"]
                })

    # Run async tasks
    asyncio.run(run_all())

    # Deduplicate by URL (case-insensitive)

    def is_english(text):
        return all(ord(c) < 128 for c in text)

    filtered = [r for r in all_results if is_english(r["title"] + r["content"])]

    seen_urls = set()
    unique_results = []
    for res in filtered:
        url_lower = res["url"].lower()
        if url_lower and url_lower not in seen_urls:
            unique_results.append(res)
            seen_urls.add(url_lower)


    logger.info(f"Collected {len(unique_results)} unique results")
    return unique_results[:10]  # Limit to top 10
