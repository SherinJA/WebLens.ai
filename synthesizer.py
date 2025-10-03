import logging
from langchain_core.prompts import PromptTemplate
from langchain_core.output_parsers import StrOutputParser
from config import llm, logger
from typing import List, Dict

def synthesize_results(results: List[Dict], original_query: str) -> str:
    """
    Synthesize search results into a concise answer with inline citations.
    """
    if not results:
        logger.warning("No results to synthesize")
        return "No relevant results found to synthesize."

    logger.info(f"Synthesizing {len(results)} results for query: {original_query}")

    # Format results for LLM (include source numbers)
    formatted_results = []
    for i, r in enumerate(results, 1):
        formatted_results.append(
            f"[{i}] Title: {r['title']}\n"
            f"Snippet: {r['content'][:500]}...\n"
            f"URL: {r['url']}\n---"
        )
    formatted_str = "\n\n".join(formatted_results)

    synthesis_template = PromptTemplate(
        input_variables=["original_query", "results"],
        template="""
        Synthesize these web search results into a concise, informative answer to the original query.
        Focus on key facts, insights, and trends for new/unseen topics. Keep under 500 words.
        Structure: Use bullet points for main insights. Be factual and objective.
        Cite sources inline by number (e.g., [1] after a fact). End with "Sources: 1. [URL], 2. [URL], ..."
        
        Original Query: {original_query}
        
        Search Results:
        {results}
        """
    )

    chain = synthesis_template | llm | StrOutputParser()
    try:
        answer = chain.invoke({
            "original_query": original_query,
            "results": formatted_str
        })
        logger.info("Synthesis completed successfully")
        return answer
    except Exception as e:
        logger.error(f"Synthesis error: {e}")
        return "Failed to synthesize results due to an error. Raw results available for manual review."