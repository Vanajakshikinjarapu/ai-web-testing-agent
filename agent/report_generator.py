"""
Report Generator - Creates HTML and JSON test reports
"""
from typing import Dict, Any
from datetime import datetime
from pathlib import Path

from agent.utils import logger, format_duration


class ReportGenerator:
    """Generates comprehensive test reports"""
    
    def generate_html_report(self, test_data: Dict[str, Any]) -> str:
        """
        Generate HTML test report
        
        Args:
            test_data: Complete test execution data
            
        Returns:
            HTML report as string
        """
        test_id = test_data.get("test_id", "unknown")
        test_name = test_data.get("test_name", "Unnamed Test")
        status = test_data.get("execution_result", {}).get("status", "unknown")
        duration = test_data.get("execution_result", {}).get("duration", 0)
        output = test_data.get("execution_result", {}).get("output", "")
        error = test_data.get("execution_result", {}).get("error", "")
        screenshot_path = test_data.get("execution_result", {}).get("screenshot_path")
        parsed_plan = test_data.get("parsed_plan", {})
        generated_code = test_data.get("generated_code", "")
        
        # Status styling
        status_color = {
            "passed": "#10b981",
            "failed": "#ef4444",
            "timeout": "#f59e0b",
            "error": "#dc2626"
        }.get(status, "#6b7280")
        
        status_icon = {
            "passed": "✓",
            "failed": "✗",
            "timeout": "⏱",
            "error": "⚠"
        }.get(status, "?")
        
        html = f"""
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Test Report - {test_name}</title>
    <style>
        * {{
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }}
        
        body {{
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            padding: 20px;
            min-height: 100vh;
        }}
        
        .container {{
            max-width: 1200px;
            margin: 0 auto;
            background: white;
            border-radius: 16px;
            box-shadow: 0 20px 60px rgba(0, 0, 0, 0.3);
            overflow: hidden;
        }}
        
        .header {{
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            padding: 40px;
            text-align: center;
        }}
        
        .header h1 {{
            font-size: 32px;
            margin-bottom: 10px;
        }}
        
        .header p {{
            opacity: 0.9;
            font-size: 14px;
        }}
        
        .status-badge {{
            display: inline-block;
            padding: 12px 24px;
            border-radius: 50px;
            font-weight: bold;
            font-size: 18px;
            margin: 20px 0;
            background: white;
            color: {status_color};
            box-shadow: 0 4px 12px rgba(0, 0, 0, 0.15);
        }}
        
        .content {{
            padding: 40px;
        }}
        
        .section {{
            margin-bottom: 30px;
        }}
        
        .section h2 {{
            color: #1f2937;
            font-size: 20px;
            margin-bottom: 15px;
            padding-bottom: 10px;
            border-bottom: 2px solid #e5e7eb;
        }}
        
        .info-grid {{
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
            gap: 20px;
            margin-bottom: 30px;
        }}
        
        .info-card {{
            background: #f9fafb;
            padding: 20px;
            border-radius: 8px;
            border-left: 4px solid #667eea;
        }}
        
        .info-card .label {{
            color: #6b7280;
            font-size: 12px;
            text-transform: uppercase;
            letter-spacing: 0.5px;
            margin-bottom: 5px;
        }}
        
        .info-card .value {{
            color: #1f2937;
            font-size: 18px;
            font-weight: 600;
        }}
        
        .code-block {{
            background: #1f2937;
            color: #f3f4f6;
            padding: 20px;
            border-radius: 8px;
            overflow-x: auto;
            font-family: 'Courier New', monospace;
            font-size: 13px;
            line-height: 1.6;
            max-height: 400px;
            overflow-y: auto;
        }}
        
        .output-block {{
            background: #f9fafb;
            border: 1px solid #e5e7eb;
            padding: 20px;
            border-radius: 8px;
            font-family: 'Courier New', monospace;
            font-size: 13px;
            line-height: 1.6;
            white-space: pre-wrap;
            max-height: 300px;
            overflow-y: auto;
        }}
        
        .error-block {{
            background: #fef2f2;
            border: 1px solid #fecaca;
            color: #991b1b;
            padding: 20px;
            border-radius: 8px;
            font-family: 'Courier New', monospace;
            font-size: 13px;
            line-height: 1.6;
            white-space: pre-wrap;
        }}
        
        .screenshot {{
            max-width: 100%;
            border-radius: 8px;
            box-shadow: 0 4px 12px rgba(0, 0, 0, 0.1);
        }}
        
        .actions-list {{
            list-style: none;
        }}
        
        .action-item {{
            background: #f9fafb;
            padding: 15px;
            margin-bottom: 10px;
            border-radius: 8px;
            border-left: 4px solid #667eea;
        }}
        
        .action-item .action-type {{
            display: inline-block;
            background: #667eea;
            color: white;
            padding: 4px 12px;
            border-radius: 4px;
            font-size: 12px;
            font-weight: 600;
            margin-right: 10px;
        }}
        
        .footer {{
            background: #f9fafb;
            padding: 20px;
            text-align: center;
            color: #6b7280;
            font-size: 14px;
        }}
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>{test_name}</h1>
            <p>Test ID: {test_id}</p>
            <div class="status-badge">
                {status_icon} {status.upper()}
            </div>
        </div>
        
        <div class="content">
            <div class="info-grid">
                <div class="info-card">
                    <div class="label">Status</div>
                    <div class="value" style="color: {status_color}">{status.upper()}</div>
                </div>
                <div class="info-card">
                    <div class="label">Duration</div>
                    <div class="value">{format_duration(duration)}</div>
                </div>
                <div class="info-card">
                    <div class="label">Timestamp</div>
                    <div class="value">{datetime.now().strftime("%Y-%m-%d %H:%M:%S")}</div>
                </div>
                <div class="info-card">
                    <div class="label">Actions</div>
                    <div class="value">{len(parsed_plan.get('actions', []))}</div>
                </div>
            </div>
            
            <div class="section">
                <h2>Test Actions</h2>
                <ul class="actions-list">
"""
        
        # Add actions
        for i, action in enumerate(parsed_plan.get("actions", []), 1):
            action_type = action.get("action_type", "unknown")
            description = action.get("description", "No description")
            html += f"""
                    <li class="action-item">
                        <span class="action-type">{action_type.upper()}</span>
                        {description}
                    </li>
"""
        
        html += """
                </ul>
            </div>
"""
        
        # Add output section
        if output:
            html += f"""
            <div class="section">
                <h2>Test Output</h2>
                <div class="output-block">{output}</div>
            </div>
"""
        
        # Add error section
        if error:
            html += f"""
            <div class="section">
                <h2>Error Details</h2>
                <div class="error-block">{error}</div>
            </div>
"""
        
        # Add screenshot if available
        if screenshot_path and Path(screenshot_path).exists():
            html += f"""
            <div class="section">
                <h2>Screenshot</h2>
                <img src="file:///{screenshot_path}" alt="Test Screenshot" class="screenshot">
            </div>
"""
        
        # Add generated code
        if generated_code:
            escaped_code = generated_code.replace("<", "&lt;").replace(">", "&gt;")
            html += f"""
            <div class="section">
                <h2>Generated Test Code</h2>
                <div class="code-block">{escaped_code}</div>
            </div>
"""
        
        html += """
        </div>
        
        <div class="footer">
            Generated by AI Web Testing Agent • Powered by LangGraph & Playwright
        </div>
    </div>
</body>
</html>
"""
        
        return html
    
    def generate_json_report(self, test_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Generate JSON test report
        
        Args:
            test_data: Complete test execution data
            
        Returns:
            JSON-serializable dictionary
        """
        return {
            "test_id": test_data.get("test_id"),
            "test_name": test_data.get("test_name"),
            "timestamp": datetime.now().isoformat(),
            "status": test_data.get("execution_result", {}).get("status"),
            "duration": test_data.get("execution_result", {}).get("duration"),
            "parsed_plan": test_data.get("parsed_plan"),
            "execution_result": test_data.get("execution_result"),
            "generated_code_length": len(test_data.get("generated_code", ""))
        }


def generate_report(test_data: Dict[str, Any]) -> tuple[str, Dict[str, Any]]:
    """
    Generate both HTML and JSON reports
    
    Args:
        test_data: Complete test execution data
        
    Returns:
        Tuple of (html_report, json_report)
    """
    generator = ReportGenerator()
    html = generator.generate_html_report(test_data)
    json_data = generator.generate_json_report(test_data)
    return html, json_data
