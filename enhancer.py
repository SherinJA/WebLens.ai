import logging
from langchain_core.prompts import PromptTemplate
from langchain_core.output_parsers import StrOutputParser
from config import llm, logger
from typing import List

def enhance_prompt(user_prompt: str, max_iterations: int = 3) -> List[str]:
    """
    Iteratively enhance the prompt using LLM.
    Returns a list of enhanced queries (original + refinements).
    """
    logger.info(f"Enhancing prompt: {user_prompt}")
    enhanced_queries = [user_prompt]
    current_prompt = user_prompt
    
    enhancement_template = PromptTemplate(
        input_variables=["current_prompt"],
        template="""
        Refine this search query for better web search results on new or unseen topics.
        Add relevant keywords, synonyms, or time-specific terms (e.g., '2025' for recent events).
        Avoid Boolean operators (AND, OR) or complex syntax; keep queries simple and natural, use simple words, not big words.
        Output 1 improved query, one per line, no explanations.
        
        Original: {current_prompt}
        """
    )
    
    chain = enhancement_template | llm | StrOutputParser()
    
    for i in range(max_iterations):
        try:
            response = chain.invoke({"current_prompt": current_prompt})
            print("\n\nresponse:")
            print(response)
            print("\n\n")
            new_queries = [q.strip() for q in response.split('\n') if q.strip() and len(q) > 10]  # Filter short/empty
            
            print(f"\n\nLen : {len(new_queries)}")
            # Add unique new ones (case-insensitive check for duplicates)
            for q in new_queries:
                if q.lower() not in [eq.lower() for eq in enhanced_queries]:
                    enhanced_queries.append(q)
            
            if new_queries:
                current_prompt = new_queries[0]  # Use first as base for next iter
                logger.info(f"Iteration {i+1}: Enhanced to '{current_prompt[:100]}...'")  # Truncate log for readability
            else:
                logger.info("No new enhancements found, stopping loop")
                break
            
        except Exception as e:
            logger.error(f"Enhancement error in iteration {i+1}: {e}")
            break
    
    final_queries = enhanced_queries[:5]  # Limit to 4 total
    logger.info(f"Final enhanced queries ({len(final_queries)}): {final_queries}")
    return final_queries