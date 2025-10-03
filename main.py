from enhancer import enhance_prompt
from searcher import collect_search_results
from synthesizer import synthesize_results
from config import logger

def run_full_agent(user_query: str) -> str:
    """
    Full backend flow: Enhance → Search → Synthesize.
    """
    logger.info(f"=== Starting full agent for query: {user_query} ===")
    
    # Step 1: Enhance
    enhanced_queries = enhance_prompt(user_query)
    logger.info(f"Generated {len(enhanced_queries)} enhanced queries")
    
    # Step 2: Search
    results = collect_search_results(enhanced_queries)
    logger.info(f"Found {len(results)} raw results")
    
    if not results:
        return "No relevant results found. Try rephrasing your query."
    
    # Step 3: Synthesize
    answer = synthesize_results(results, user_query)
    
    logger.info("=== Full flow completed ===")
    return answer

if __name__ == "__main__":
    test_query = "What are the new developments in Artificial intelligence?"
    final_answer = run_full_agent(test_query)
    print("\n" + "="*50)
    print("FINAL SYNTHESIZED ANSWER:")
    print("="*50)
    print(final_answer)
    print("\n" + "="*50)