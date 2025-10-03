import os
import logging
from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_community.tools import DuckDuckGoSearchRun

# Set up logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

# Suppress ALTS warning
logging.getLogger('absl').setLevel(logging.ERROR)

# Load environment variables
load_dotenv()

# Configure LLM (Gemini 1.5 Flash)
try:
    llm = ChatGoogleGenerativeAI(
        model="gemini-2.5-flash",  # Correct model as of Oct 2025
        google_api_key=os.getenv("GOOGLE_API_KEY"),
        temperature=0.1
    )
    logger.info("LLM initialized successfully")
except Exception as e:
    logger.error(f"Failed to initialize LLM: {e}")
    raise

