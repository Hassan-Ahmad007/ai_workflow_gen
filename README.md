# AI Workflow Generator

AI Workflow Generator is a Flask web application that turns a plain-English business process into a structured automation blueprint. It uses Google Gemini to identify phases, tasks, roles, tools, triggers, complexity, security considerations, risks, and pseudo-code, then can export the result as a PDF.

## Features

- Generate workflow blueprints from natural-language descriptions
- View automation phases and individual steps in a responsive dashboard
- Identify trigger events, complexity, and security protocols
- Show risk notes and pseudo-logic
- Download generated blueprints as PDF reports
- Use Tailwind CSS for the interface with a lightweight fallback stylesheet

## Tech Stack

- Python and Flask
- Google Gemini API (`google-generativeai`)
- FPDF
- python-dotenv
- Tailwind CSS (loaded in the browser)

## Requirements

- Python 3.9 or newer
- A Google Gemini API key

## Setup

1. Clone the repository:

   ```bash
   git clone https://github.com/Hassan-Ahmad007/ai_workflow_gen.git
   cd ai_workflow_gen
   ```

2. Create and activate a virtual environment:

   ```bash
   python -m venv .venv
   source .venv/bin/activate
   ```

   On Windows, activate it with:

   ```powershell
   .venv\Scripts\activate
   ```

3. Install the dependencies:

   ```bash
   pip install flask google-generativeai python-dotenv fpdf
   ```

4. Create a `.env` file in the project root:

   ```dotenv
   GEMINI_API_KEY=your_gemini_api_key
   ```

   Alternatively, export the variable in your shell:

   ```bash
   export GEMINI_API_KEY=your_gemini_api_key
   ```

## Running the Application

Start the Flask development server:

```bash
python app.py
```

Open `http://127.0.0.1:5000` in a browser.

## Usage

1. Enter a business process in plain English.
2. Select **Generate Blueprint**.
3. Review the workflow phases, trigger, complexity, security protocol, risk note, and pseudo-logic.
4. Select **Download PDF** to export the generated blueprint.

Example prompt:

```text
When a customer submits an invoice, validate the details, update QuickBooks,
send a confirmation email, and notify the finance team in Slack.
```

## API Endpoints

| Method | Path | Description |
| --- | --- | --- |
| `GET` | `/` | Renders the workflow generator interface |
| `POST` | `/generate` | Generates a blueprint from a JSON `{"prompt": "..."}` payload |
| `POST` | `/download_pdf` | Downloads the supplied blueprint as `Automation_Blueprint.pdf` |

## Project Files

- `app.py` - Main Flask application, Gemini integration, web interface, and PDF export
- `apppy_backup.py` - Earlier backup of the application
- `tempp.py` - Utility for listing Gemini models that support `generateContent`

## Security

Keep API keys out of source control and `.env` files private. If a key is ever committed or shared, revoke it and create a replacement in Google AI Studio.
