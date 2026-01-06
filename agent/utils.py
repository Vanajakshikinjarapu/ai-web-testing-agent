"""
Utility functions for AI Web Testing Agent
"""
import os
import json
import logging
from datetime import datetime
from pathlib import Path
from typing import Dict, Any, Optional

import config


def setup_logging():
    """Configure logging for the application"""
    logging.basicConfig(
        level=getattr(logging, config.LOG_LEVEL),
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        handlers=[
            logging.FileHandler(config.LOG_FILE),
            logging.StreamHandler()
        ]
    )
    return logging.getLogger(__name__)


logger = setup_logging()


def generate_test_id() -> str:
    """Generate a unique test ID based on timestamp"""
    return datetime.now().strftime("%Y%m%d_%H%M%S_%f")


def save_test_script(test_id: str, code: str) -> Path:
    """Save generated test script to file"""
    filename = f"test_{test_id}.py"
    filepath = config.TEST_SCRIPTS_DIR / filename
    
    with open(filepath, 'w', encoding='utf-8') as f:
        f.write(code)
    
    logger.info(f"Saved test script to {filepath}")
    return filepath


def save_test_report(test_id: str, report_data: Dict[str, Any]) -> Path:
    """Save test report as JSON"""
    filename = f"report_{test_id}.json"
    filepath = config.TEST_REPORTS_DIR / filename
    
    with open(filepath, 'w', encoding='utf-8') as f:
        json.dump(report_data, f, indent=2)
    
    logger.info(f"Saved test report to {filepath}")
    return filepath


def save_html_report(test_id: str, html_content: str) -> Path:
    """Save HTML test report"""
    filename = f"report_{test_id}.html"
    filepath = config.TEST_REPORTS_DIR / filename
    
    with open(filepath, 'w', encoding='utf-8') as f:
        f.write(html_content)
    
    logger.info(f"Saved HTML report to {filepath}")
    return filepath


def get_screenshot_path(test_id: str, step_name: str = "failure") -> Path:
    """Get path for screenshot"""
    filename = f"screenshot_{test_id}_{step_name}.png"
    return config.TEST_SCREENSHOTS_DIR / filename


def read_file(filepath: Path) -> Optional[str]:
    """Read file contents safely"""
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            return f.read()
    except Exception as e:
        logger.error(f"Error reading file {filepath}: {e}")
        return None


def format_duration(seconds: float) -> str:
    """Format duration in human-readable format"""
    if seconds < 1:
        return f"{seconds * 1000:.0f}ms"
    elif seconds < 60:
        return f"{seconds:.2f}s"
    else:
        minutes = int(seconds // 60)
        secs = seconds % 60
        return f"{minutes}m {secs:.2f}s"


def sanitize_filename(name: str) -> str:
    """Sanitize string for use in filename"""
    import re
    # Remove invalid characters
    name = re.sub(r'[<>:"/\\|?*]', '_', name)
    # Limit length
    return name[:100]
