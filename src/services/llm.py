import os
from functools import lru_cache
from langchain_openai import AzureChatOpenAI, ChatOpenAI
from dotenv import load_dotenv
load_dotenv()

@lru_cache(maxsize=1)
def get_chat_model():
    llm = AzureChatOpenAI(
        azure_endpoint=os.getenv("AZURE_OPENAI_ENDPOINT"),
        api_key=os.getenv("AZURE_OPENAI_API_KEY"),
        api_version=os.getenv("AZURE_OPENAI_VERSION"),
        azure_deployment=os.getenv("AZURE_GPT4O_MODEL"),
        temperature=0,
        max_tokens = 10000  # Adjust max tokens as needed
    )
    return llm

@lru_cache(maxsize=1)
def get_chat_model_ollama():
    llm_ollama = ChatOpenAI(
        base_url="http://localhost:11434/v1",
        model="gemma3:1b",
        api_key='ollama',
        temperature=0
    )
    return llm_ollama