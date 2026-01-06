import warnings
import sys

# Suppress Pydantic V1 warning on Python 3.14+
if sys.version_info >= (3, 14):
    warnings.filterwarnings(
        "ignore",
        message="Core Pydantic V1 functionality isn't compatible with Python 3.14 or greater",
        category=UserWarning
    )

from flask import Flask, render_template, request, jsonify, send_file
from flask_cors import CORS
from pathlib import Path
import config
from agent.langgraph_agent import handle_instruction

app = Flask(__name__)
CORS(app)

@app.route("/")
def home():
    return render_template("index.html")

@app.route("/test", methods=["POST"])
def test():
    try:
        data = request.get_json()
        instruction = data.get("instruction")
        
        if not instruction:
            return jsonify({
                "status": "error",
                "error": "No instruction provided"
            }), 400
        
        # Process instruction through LangGraph agent
        result = handle_instruction(instruction)
        
        return jsonify(result)
        
    except Exception as e:
        return jsonify({
            "status": "error",
            "error": str(e)
        }), 500

@app.route("/report/<test_id>")
def view_report(test_id):
    """View HTML report for a specific test"""
    try:
        report_path = config.TEST_REPORTS_DIR / f"report_{test_id}.html"
        if report_path.exists():
            return send_file(report_path)
        else:
            return "Report not found", 404
    except Exception as e:
        return f"Error loading report: {e}", 500

@app.route("/reports")
def list_reports():
    """List all available test reports"""
    try:
        reports = []
        for report_file in config.TEST_REPORTS_DIR.glob("report_*.json"):
            import json
            with open(report_file, 'r') as f:
                report_data = json.load(f)
                reports.append({
                    "test_id": report_data.get("test_id"),
                    "test_name": report_data.get("test_name"),
                    "status": report_data.get("status"),
                    "timestamp": report_data.get("timestamp")
                })
        
        return jsonify({"reports": reports})
    except Exception as e:
        return jsonify({"error": str(e)}), 500

if __name__ == "__main__":
    # Define directories to ignore for reloader
    # This prevents the server from restarting when the agent generates files
    extra_dirs = [
        'generated_tests',
        'reports',
        'screenshots',
        'logs'
    ]
    
    # We construct exclude patterns
    # Note: reloader_extra_files is for *adding* files. 
    # To *exclude* files from the reloader in Werkzeug (used by Flask), 
    # we usually pass extra arguments or configure the reloader.
    # However, app.run() doesn't expose exclude_patterns directly in all versions.
    # But passing them as creating a custom configuration is cleaner.
    
    # Actually, the simplest way for Flask/Werkzeug to ignore files is 
    # often hard because the exclude_patterns support varies.
    # A robust way is to pass use_reloader=False if we don't want it, 
    # but we DO want it for code changes.
    
    # Recent Werkzeug versions support 'exclude_patterns' in run_simple, 
    # which app.run calls. Let's try passing it via **kwargs if Flask passes them through.
    # It seems Flask passing kwargs to werkzeug.serving.run_simple.
    
    app.run(
        host=config.FLASK_HOST,
        port=config.FLASK_PORT,
        debug=config.FLASK_DEBUG,
        exclude_patterns=[
            '*/generated_tests/*', 
            '*/reports/*', 
            '*/screenshots/*', 
            '*/logs/*'
        ]
    )

