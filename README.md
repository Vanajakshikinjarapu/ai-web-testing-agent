# AI Agent to Test Websites Automatically Using Natural Language

An intelligent AI-powered web testing agent that accepts natural language instructions and automatically generates and executes Playwright test scripts.

## 🚀 Features

- **Natural Language Processing**: Describe tests in plain English
- **LLM-Powered Parsing**: Uses GPT-4 to understand complex test scenarios
- **Automated Code Generation**: Converts instructions to executable Playwright scripts
- **LangGraph Orchestration**: Manages complete workflow from parsing to reporting
- **Headless Browser Testing**: Executes tests in Chromium browser
- **Comprehensive Reports**: Beautiful HTML reports with screenshots
- **Modern Web UI**: Premium interface with real-time feedback
- **Fallback Parser**: Works even without API key using rule-based parsing

## 📋 Prerequisites

- Python 3.8 or higher
- OpenAI API key (optional, fallback parser available)
- Node.js (for Playwright browser installation)

## 🛠️ Installation

1. **Clone the repository**
   ```bash
   cd AATW
   ```

2. **Create virtual environment**
   ```bash
   python -m venv projenv
   projenv\Scripts\activate  # On Windows
   # source projenv/bin/activate  # On Linux/Mac
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Install Playwright browsers**
   ```bash
   playwright install chromium
   ```

5. **Configure environment variables**
   ```bash
   copy .env.example .env
   # Edit .env and add your OPENAI_API_KEY
   ```

## 🎯 Usage

### Start the Application

```bash
python app.py
```

The application will start at `http://127.0.0.1:5000`

### Example Test Instructions

1. **Simple Navigation Test**
   ```
   Navigate to https://example.com and verify the page title contains 'Example Domain'
   ```

2. **Form Testing**
   ```
   Go to http://localhost:5000/static/sample_site.html, enter 'testuser' in username field, 
   enter 'test@example.com' in email field, enter 'password123' in password field, 
   click login button, and verify success message appears
   ```

3. **Element Visibility Test**
   ```
   Open https://github.com and verify the login button is visible
   ```

## 📁 Project Structure

```
AATW/
├── agent/
│   ├── __init__.py
│   ├── instruction_parser.py    # LLM-powered instruction parser
│   ├── code_generator.py        # Playwright code generator
│   ├── test_executor.py         # Test execution engine
│   ├── report_generator.py      # HTML/JSON report generator
│   ├── langgraph_agent.py       # LangGraph workflow orchestration
│   └── utils.py                 # Utility functions
├── static/
│   ├── styles.css               # Modern UI styles
│   └── sample_site.html         # Sample test website
├── templates/
│   └── index.html               # Main web interface
├── generated_tests/             # Generated test scripts
├── reports/                     # Test reports (HTML & JSON)
├── screenshots/                 # Failure screenshots
├── logs/                        # Application logs
├── config.py                    # Configuration management
├── app.py                       # Flask application
└── requirements.txt             # Python dependencies
```

## 🔧 Configuration

Edit `config.py` or set environment variables:

- `OPENAI_API_KEY`: Your OpenAI API key
- `OPENAI_MODEL`: Model to use (default: gpt-4)
- `BROWSER_HEADLESS`: Run browser in headless mode (default: true)
- `BROWSER_TIMEOUT`: Browser timeout in milliseconds (default: 30000)
- `FLASK_DEBUG`: Enable Flask debug mode (default: true)
- `FLASK_PORT`: Port to run Flask server (default: 5000)

## 📊 Architecture

The system uses a LangGraph-based workflow:

1. **Parse Instruction** → Natural language to structured test plan
2. **Generate Code** → Test plan to Playwright Python code
3. **Execute Test** → Run test in headless browser
4. **Generate Report** → Create HTML/JSON reports

## 🎨 Technology Stack

- **Backend**: Python, Flask
- **AI/ML**: OpenAI GPT-4, LangChain, LangGraph
- **Browser Automation**: Playwright
- **Frontend**: HTML, CSS, JavaScript (Vanilla)
- **Reporting**: Jinja2, Custom HTML templates

## 📝 API Endpoints

- `GET /` - Main web interface
- `POST /test` - Execute test from instruction
- `GET /report/<test_id>` - View HTML report
- `GET /reports` - List all test reports

## 🧪 Testing

The application includes a sample test website at `/static/sample_site.html` for testing the agent.

## 🤝 Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

## 📄 License

This project is licensed under the MIT License.

## 🙏 Acknowledgments

- Built with LangGraph for agent orchestration
- Powered by Playwright for browser automation
- Uses OpenAI GPT-4 for natural language understanding

## 📞 Support

For issues and questions, please open an issue on GitHub.

---

**Made with ❤️ using LangGraph, Playwright, and OpenAI GPT-4**
