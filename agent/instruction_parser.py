"""
Enhanced Instruction Parser using LLM for natural language understanding
"""
import json
import re
from typing import Dict, List, Any, Optional
from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import PydanticOutputParser
from pydantic import BaseModel, Field

import config
from agent.utils import logger


class TestAction(BaseModel):
    """Represents a single test action"""
    action_type: str = Field(description="Type of action: navigate, click, type, select, wait, assert")
    target: Optional[str] = Field(default=None, description="Target element (selector hint, text, or description)")
    value: Optional[str] = Field(default=None, description="Value to input or expected value for assertion")
    assertion_type: Optional[str] = Field(default=None, description="Type of assertion: text_contains, visible, url_contains, element_count, etc.")
    description: str = Field(description="Human-readable description of this action")


class ParsedTestPlan(BaseModel):
    """Represents a complete parsed test plan"""
    url: Optional[str] = Field(default=None, description="Target URL to test")
    test_name: str = Field(description="Name/title of the test")
    actions: List[TestAction] = Field(description="List of test actions to perform")
    expected_outcome: str = Field(description="Overall expected outcome of the test")


def parse_instruction(instruction: str) -> Dict[str, Any]:
    """
    Parse natural language test instruction using LLM
    
    Args:
        instruction: Natural language test description
        
    Returns:
        Dictionary containing parsed test plan
    """
    try:
        # Check if API key is configured
        if not config.OPENAI_API_KEY:
            logger.warning("OpenAI API key not configured, using fallback parser")
            return _fallback_parse(instruction)
        
        # Initialize LLM
        llm = ChatOpenAI(
            model=config.OPENAI_MODEL,
            temperature=0,
            api_key=config.OPENAI_API_KEY
        )
        
        # Create output parser
        parser = PydanticOutputParser(pydantic_object=ParsedTestPlan)
        
        # Create prompt template
        prompt = ChatPromptTemplate.from_messages([
            ("system", """You are an expert at converting natural language test descriptions into structured test plans for web automation.

Your task is to analyze the user's test instruction and extract:
1. The target URL (if mentioned)
2. A clear test name
3. A sequence of actions to perform
4. The expected outcome

Action types available:
- navigate: Go to a URL
- click: Click an element
- type: Enter text into an input field
- select: Select from a dropdown
- wait: Wait for an element or condition
- assert: Verify something is true

For assertions, specify the assertion_type:
- text_contains: Check if element contains text
- visible: Check if element is visible
- url_contains: Check if URL contains text
- element_count: Check number of elements
- enabled: Check if element is enabled
- value_equals: Check input value

For target elements, provide hints like:
- "button with text 'Login'"
- "input field with placeholder 'Email'"
- "element with id 'submit-btn'"
- "link containing 'Sign Up'"

{format_instructions}"""),
            ("user", "{instruction}")
        ])
        
        # Format prompt
        formatted_prompt = prompt.format_messages(
            instruction=instruction,
            format_instructions=parser.get_format_instructions()
        )
        
        # Get LLM response
        response = llm.invoke(formatted_prompt)
        
        # Parse response
        parsed_plan = parser.parse(response.content)
        
        logger.info(f"Successfully parsed instruction: {parsed_plan.test_name}")
        
        # Convert to dictionary
        return {
            "url": parsed_plan.url,
            "test_name": parsed_plan.test_name,
            "actions": [action.model_dump() for action in parsed_plan.actions],
            "expected_outcome": parsed_plan.expected_outcome,
            "parsing_method": "llm"
        }
        
    except Exception as e:
        logger.error(f"Error parsing instruction with LLM: {e}")
        logger.info("Falling back to rule-based parser")
        return _fallback_parse(instruction)


def _fallback_parse(instruction: str) -> Dict[str, Any]:
    """
    Fallback parser using simple rule-based approach
    Used when LLM is not available or fails
    """
    instruction_lower = instruction.lower()
    actions = []
    url = None
    
    # Extract URL
    url_pattern = r'https?://[^\s]+'
    url_match = re.search(url_pattern, instruction)
    if url_match:
        url = url_match.group(0)
        actions.append({
            "action_type": "navigate",
            "target": url,
            "value": None,
            "assertion_type": None,
            "description": f"Navigate to {url}"
        })
    
    # Page navigation
    if "open" in instruction_lower or "navigate" in instruction_lower or "go to" in instruction_lower:
        if not url:
            page = "unknown page"
            if "home" in instruction_lower:
                page = "home page"
            elif "dashboard" in instruction_lower:
                page = "dashboard page"
            elif "profile" in instruction_lower:
                page = "profile page"
            elif "settings" in instruction_lower:
                page = "settings page"
            
            actions.append({
                "action_type": "navigate",
                "target": page,
                "value": None,
                "assertion_type": None,
                "description": f"Open {page}"
            })
    
    # Text input
    if "enter" in instruction_lower or "type" in instruction_lower or "fill" in instruction_lower:
        if "username" in instruction_lower:
            actions.append({
                "action_type": "type",
                "target": "input field for username",
                "value": "testuser",
                "assertion_type": None,
                "description": "Enter username"
            })
        
        if "password" in instruction_lower:
            actions.append({
                "action_type": "type",
                "target": "input field for password",
                "value": "password123",
                "assertion_type": None,
                "description": "Enter password"
            })
        
        if "email" in instruction_lower:
            actions.append({
                "action_type": "type",
                "target": "input field for email",
                "value": "test@example.com",
                "assertion_type": None,
                "description": "Enter email"
            })
    
    # Click actions
    if "click" in instruction_lower or "submit" in instruction_lower or "press" in instruction_lower:
        button = "button"
        
        if "submit" in instruction_lower:
            button = "submit button"
        elif "login" in instruction_lower:
            button = "login button"
        elif "save" in instruction_lower:
            button = "save button"
        elif "sign up" in instruction_lower or "signup" in instruction_lower:
            button = "sign up button"
        
        actions.append({
            "action_type": "click",
            "target": button,
            "value": None,
            "assertion_type": None,
            "description": f"Click {button}"
        })
    
    # Assertions
    if "verify" in instruction_lower or "check" in instruction_lower or "assert" in instruction_lower:
        if "visible" in instruction_lower or "displayed" in instruction_lower:
            actions.append({
                "action_type": "assert",
                "target": "element",
                "value": None,
                "assertion_type": "visible",
                "description": "Verify element is visible"
            })
        elif "text" in instruction_lower or "message" in instruction_lower:
            actions.append({
                "action_type": "assert",
                "target": "element",
                "value": "expected text",
                "assertion_type": "text_contains",
                "description": "Verify text content"
            })
        elif "url" in instruction_lower:
            actions.append({
                "action_type": "assert",
                "target": None,
                "value": "expected url part",
                "assertion_type": "url_contains",
                "description": "Verify URL"
            })
    
    return {
        "url": url,
        "test_name": instruction[:50] + "..." if len(instruction) > 50 else instruction,
        "actions": actions,
        "expected_outcome": "Test completes successfully",
        "parsing_method": "fallback"
    }
