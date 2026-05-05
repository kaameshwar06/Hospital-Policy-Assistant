import os
from dotenv import load_dotenv
from langchain_openrouter import ChatOpenRouter
from langchain_core.messages import HumanMessage

load_dotenv()

models_to_test = [
    "openrouter/free",
    "google/gemini-2.0-flash-lite-preview-02-05:free",
    "meta-llama/llama-3.1-8b-instruct:free",
]

api_key = os.getenv("OPENROUTER_API_KEY")
print(f"API Key starting with: {api_key[:10] if api_key else 'None'}")

for model_name in models_to_test:
    print(f"\nTesting model: {model_name}")
    try:
        llm = ChatOpenRouter(
            model=model_name,
            openrouter_api_key=api_key,
            temperature=0.1,
            max_tokens=100
        )
        response = llm.invoke([HumanMessage(content="Hello, are you working?")])
        print(f"Success! Response: {response.content}")
    except Exception as e:
        print(f"Failed! Error: {type(e).__name__}: {str(e)}")
