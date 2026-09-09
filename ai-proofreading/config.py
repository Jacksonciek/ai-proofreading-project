'''
    Global Settings for server.
'''
import os
from langchain_openai import ChatOpenAI
from agents.model_wrapper import RateLimitedLLM
from dotenv import load_dotenv

LLM_MODEL = ChatOpenAI(model="gpt-4.1", temperature=0, max_tokens=4000)
GATED_LLM_MODEL = RateLimitedLLM(LLM_MODEL)

# Failure Retries for Processing
MAX_RETRIES = 5

# Maximum number of paragraph for each DocumentChunk
PARAGRAPH_CHUNK_LIMIT = 10