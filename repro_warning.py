import warnings
import sys

# Filter warnings to ensure we catch it (or ignore specifically what we want)
# warnings.simplefilter('always') 

# Suppress Pydantic V1 warning on Python 3.14+
# This warning comes from langchain_core._api.deprecation
if sys.version_info >= (3, 14):
    warnings.filterwarnings(
        "ignore",
        message="Core Pydantic V1 functionality isn't compatible with Python 3.14 or greater",
        category=UserWarning
    )

try:
    print("Attempting to import langchain...")
    # LangChain 0.3 uses Pydantic V2. 
    # We want to verify suppression works during import
    from langchain_core.messages import HumanMessage
    from pydantic import BaseModel
    import pydantic
    
    print(f"Pydantic version: {pydantic.VERSION}")
    
    print("Attempting to import openai...")
    import openai
    from openai.types.shared import metadata
    print(f"OpenAI version: {openai.__version__}")

    print("Attempting to import langchain_openai...")
    from langchain_openai import ChatOpenAI
    print("Imports completed successfully.")
    
    class TestModel(BaseModel):
        foo: str

    x = TestModel(foo="bar")
    print("Model instantiated.")

except Exception as e:
    print(f"An error occurred: {e}")
