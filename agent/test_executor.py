"""
Test Executor - Executes generated Playwright test scripts
"""
import subprocess
import sys
import time
from pathlib import Path
from typing import Dict, Any, Optional
from datetime import datetime

from agent.utils import logger, get_screenshot_path
import config


class TestExecutor:
    """Executes Playwright test scripts and captures results"""
    
    def __init__(self):
        self.timeout = config.BROWSER_TIMEOUT / 1000  # Convert to seconds
    
    def execute(self, test_script_path: Path, test_id: str) -> Dict[str, Any]:
        """
        Execute a Playwright test script
        
        Args:
            test_script_path: Path to the test script
            test_id: Unique test identifier
            
        Returns:
            Dictionary containing execution results
        """
        logger.info(f"Executing test script: {test_script_path}")
        
        start_time = time.time()
        result = {
            "test_id": test_id,
            "script_path": str(test_script_path),
            "status": "unknown",
            "output": "",
            "error": "",
            "duration": 0,
            "timestamp": datetime.now().isoformat(),
            "screenshot_path": None
        }
        
        try:
            # Execute the test script
            process = subprocess.run(
                [sys.executable, str(test_script_path)],
                capture_output=True,
                text=True,
                timeout=self.timeout,
                cwd=test_script_path.parent
            )
            
            end_time = time.time()
            result["duration"] = end_time - start_time
            result["output"] = process.stdout
            result["error"] = process.stderr
            
            # Check exit code
            if process.returncode == 0:
                result["status"] = "passed"
                logger.info(f"Test passed in {result['duration']:.2f}s")
            else:
                result["status"] = "failed"
                logger.warning(f"Test failed with exit code {process.returncode}")
                
                # Check for screenshot
                screenshot_path = test_script_path.parent / "failure_screenshot.png"
                if screenshot_path.exists():
                    # Move to screenshots directory
                    new_path = get_screenshot_path(test_id, "failure")
                    screenshot_path.rename(new_path)
                    result["screenshot_path"] = str(new_path)
                    logger.info(f"Screenshot saved to {new_path}")
        
        except subprocess.TimeoutExpired:
            end_time = time.time()
            result["duration"] = end_time - start_time
            result["status"] = "timeout"
            result["error"] = f"Test execution timed out after {self.timeout}s"
            logger.error(result["error"])
        
        except Exception as e:
            end_time = time.time()
            result["duration"] = end_time - start_time
            result["status"] = "error"
            result["error"] = str(e)
            logger.error(f"Error executing test: {e}")
        
        return result
    
    def execute_code_string(self, code: str, test_id: str) -> Dict[str, Any]:
        """
        Execute Playwright code from a string
        
        Args:
            code: Python code to execute
            test_id: Unique test identifier
            
        Returns:
            Dictionary containing execution results
        """
        # Save code to temporary file
        from agent.utils import save_test_script
        script_path = save_test_script(test_id, code)
        
        # Execute the script
        return self.execute(script_path, test_id)


def execute_test(code: str, test_id: str) -> Dict[str, Any]:
    """
    Convenience function to execute a test
    
    Args:
        code: Test code to execute
        test_id: Unique test identifier
        
    Returns:
        Execution results dictionary
    """
    executor = TestExecutor()
    return executor.execute_code_string(code, test_id)
