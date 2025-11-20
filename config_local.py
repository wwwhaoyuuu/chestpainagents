import os
from langchain_community.chat_models import ChatOllama

OLLAMA_BASE_URL = "http://localhost:11434"
MODEL_NAME = "qwen3-vl:30b-a3b-instruct" # Qwen VL model，也可以考虑不同的agent用不同的模型，但是之后再看需要什么模型，也可以调API，反正哪个效果最好就用哪个

try:
    llm = ChatOllama(
        model=MODEL_NAME,
        base_url=OLLAMA_BASE_URL,
        temperature=0.3
    )
    llm.invoke("status check", timeout=5)
    print(f"Using {MODEL_NAME}")
except Exception as e:
    print(f"Can't connect to Ollama App ({OLLAMA_BASE_URL})")
    llm = None
