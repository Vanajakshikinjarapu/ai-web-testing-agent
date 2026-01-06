"""
LangGraph Agent Orchestration - Manages the complete test workflow
"""
from typing import TypedDict, Annotated, Dict, Any
from langgraph.graph import StateGraph, END
from langgraph.checkpoint.memory import MemorySaver

from agent.instruction_parser import parse_instruction
from agent.code_generator import generate_code
from agent.test_executor import execute_test
from agent.report_generator import generate_report
from agent.utils import logger, generate_test_id, save_html_report, save_test_report


class AgentState(TypedDict):
    """State for the LangGraph agent workflow"""
    # Input
    instruction: str
    
    # Processing
    test_id: str
    parsed_plan: Dict[str, Any]
    generated_code: str
    execution_result: Dict[str, Any]
    
    # Output
    html_report: str
    json_report: Dict[str, Any]
    report_path: str
    
    # Control
    error: str
    status: str


def parse_instruction_node(state: AgentState) -> AgentState:
    """Node: Parse natural language instruction"""
    logger.info("Node: Parsing instruction")
    
    try:
        instruction = state["instruction"]
        parsed_plan = parse_instruction(instruction)
        
        state["parsed_plan"] = parsed_plan
        state["test_id"] = generate_test_id()
        state["status"] = "parsed"
        
        logger.info(f"Parsed {len(parsed_plan.get('actions', []))} actions")
        
    except Exception as e:
        logger.error(f"Error in parse_instruction_node: {e}")
        state["error"] = f"Parsing failed: {str(e)}"
        state["status"] = "error"
    
    return state


def generate_code_node(state: AgentState) -> AgentState:
    """Node: Generate Playwright test code"""
    logger.info("Node: Generating code")
    
    try:
        parsed_plan = state["parsed_plan"]
        code = generate_code(parsed_plan)
        
        state["generated_code"] = code
        state["status"] = "code_generated"
        
        logger.info(f"Generated {len(code)} characters of code")
        
    except Exception as e:
        logger.error(f"Error in generate_code_node: {e}")
        state["error"] = f"Code generation failed: {str(e)}"
        state["status"] = "error"
    
    return state


def execute_test_node(state: AgentState) -> AgentState:
    """Node: Execute the generated test"""
    logger.info("Node: Executing test")
    
    try:
        code = state["generated_code"]
        test_id = state["test_id"]
        
        execution_result = execute_test(code, test_id)
        
        state["execution_result"] = execution_result
        state["status"] = "executed"
        
        logger.info(f"Test execution completed with status: {execution_result.get('status')}")
        
    except Exception as e:
        logger.error(f"Error in execute_test_node: {e}")
        state["error"] = f"Test execution failed: {str(e)}"
        state["status"] = "error"
    
    return state


def generate_report_node(state: AgentState) -> AgentState:
    """Node: Generate test report"""
    logger.info("Node: Generating report")
    
    try:
        # Compile all test data
        test_data = {
            "test_id": state["test_id"],
            "test_name": state["parsed_plan"].get("test_name", "Unnamed Test"),
            "instruction": state["instruction"],
            "parsed_plan": state["parsed_plan"],
            "generated_code": state["generated_code"],
            "execution_result": state["execution_result"]
        }
        
        # Generate reports
        html_report, json_report = generate_report(test_data)
        
        # Save reports
        html_path = save_html_report(state["test_id"], html_report)
        json_path = save_test_report(state["test_id"], json_report)
        
        state["html_report"] = html_report
        state["json_report"] = json_report
        state["report_path"] = str(html_path)
        state["status"] = "completed"
        
        logger.info(f"Reports generated: {html_path}")
        
    except Exception as e:
        logger.error(f"Error in generate_report_node: {e}")
        state["error"] = f"Report generation failed: {str(e)}"
        state["status"] = "error"
    
    return state


def should_continue(state: AgentState) -> str:
    """Conditional edge: Check if workflow should continue"""
    if state.get("status") == "error":
        return "error"
    return "continue"


def build_workflow() -> StateGraph:
    """Build the LangGraph workflow"""
    
    # Create workflow
    workflow = StateGraph(AgentState)
    
    # Add nodes
    workflow.add_node("parse_instruction", parse_instruction_node)
    workflow.add_node("generate_code", generate_code_node)
    workflow.add_node("execute_test", execute_test_node)
    workflow.add_node("generate_report", generate_report_node)
    
    # Set entry point
    workflow.set_entry_point("parse_instruction")
    
    # Add edges
    workflow.add_conditional_edges(
        "parse_instruction",
        should_continue,
        {
            "continue": "generate_code",
            "error": "generate_report"
        }
    )
    
    workflow.add_conditional_edges(
        "generate_code",
        should_continue,
        {
            "continue": "execute_test",
            "error": "generate_report"
        }
    )
    
    workflow.add_conditional_edges(
        "execute_test",
        should_continue,
        {
            "continue": "generate_report",
            "error": "generate_report"
        }
    )
    
    workflow.add_edge("generate_report", END)
    
    return workflow


# Build and compile the workflow
memory = MemorySaver()
workflow = build_workflow()
app = workflow.compile(checkpointer=memory)


def handle_instruction(instruction: str) -> Dict[str, Any]:
    """
    Main entry point for handling test instructions
    
    Args:
        instruction: Natural language test instruction
        
    Returns:
        Dictionary containing test results and report information
    """
    logger.info(f"Handling instruction: {instruction[:100]}...")
    
    # Initialize state
    initial_state = {
        "instruction": instruction,
        "test_id": "",
        "parsed_plan": {},
        "generated_code": "",
        "execution_result": {},
        "html_report": "",
        "json_report": {},
        "report_path": "",
        "error": "",
        "status": "initialized"
    }
    
    try:
        # Run the workflow
        config = {"configurable": {"thread_id": generate_test_id()}}
        final_state = app.invoke(initial_state, config)
        
        # Return results
        return {
            "status": "success" if final_state.get("status") == "completed" else "error",
            "test_id": final_state.get("test_id"),
            "test_name": final_state.get("parsed_plan", {}).get("test_name"),
            "test_status": final_state.get("execution_result", {}).get("status"),
            "duration": final_state.get("execution_result", {}).get("duration"),
            "report_path": final_state.get("report_path"),
            "error": final_state.get("error"),
            "parsed_actions": final_state.get("parsed_plan", {}).get("actions", []),
            "parsing_method": final_state.get("parsed_plan", {}).get("parsing_method"),
            "json_report": final_state.get("json_report")
        }
        
    except Exception as e:
        logger.error(f"Error in workflow execution: {e}")
        return {
            "status": "error",
            "error": str(e),
            "message": "Workflow execution failed"
        }

