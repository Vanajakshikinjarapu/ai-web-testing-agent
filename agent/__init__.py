"""
Agent package for AI Web Testing
"""
import warnings
import sys

# Suppress Pydantic V1 warning on Python 3.14+
# This warning comes from langchain_core._api.deprecation which is triggered
# by some internal LangChain components when running on Python 3.14+
if sys.version_info >= (3, 14):
    warnings.filterwarnings(
        "ignore",
        message="Core Pydantic V1 functionality isn't compatible with Python 3.14 or greater",
        category=UserWarning
    )