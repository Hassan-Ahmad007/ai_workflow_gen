import os
import json
import re  # <--- CRITICAL IMPORT
import google.generativeai as genai
from flask import Flask, render_template_string, request, jsonify
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__)

# --- CONFIGURATION ---
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "AIzaSyByax9YWKaX34FmLf0Ez6GivZfhhrcHZIw")
genai.configure(api_key=GEMINI_API_KEY)
model = genai.GenerativeModel("models/gemini-2.5-flash")

SYSTEM_PROMPT = """
You are a Business Process Expert. Convert the user requirement into a technical JSON.
Return ONLY JSON. No conversation. No markdown.
{
  "workflow_name": "Name",
  "steps": ["Step 1", "Step 2", "Step 3"],
  "technical_details": {
     "trigger": "Trigger Event",
     "integration_points": ["App1", "App2"],
     "logic_type": "Sequential"
  },
  "raw_logic": "Code-like summary"
}
"""

@app.route('/')
def index():
    return render_template_string(HTML_TEMPLATE)

@app.route('/generate', methods=['POST'])
def generate():
    user_input = request.json.get('prompt')
    if not user_input:
        return jsonify({"error": "No input provided"}), 400

    try:
        # 1. Call Gemini
        response = model.generate_content(f"{SYSTEM_PROMPT}\n\nUser Input: {user_input}")
        
        # 2. Check if the response actually has text (not blocked)
        try:
            raw_text = response.text.strip()
        except ValueError:
            # This happens if the AI blocks the response for safety
            return jsonify({
                "error": "AI Blocked Response",
                "raw_ai_text": "The AI refused to answer this prompt (likely due to safety filters)."
            }), 500
        
        # 3. Use Regex to find JSON
        match = re.search(r'\{.*\}', raw_text, re.DOTALL)
        
        if match:
            clean_json = match.group(0)
            data = json.loads(clean_json)
            data["raw_debug_info"] = raw_text
            return jsonify(data)
        else:
            return jsonify({
                "error": "No JSON found",
                "raw_ai_text": raw_text 
            }), 500
            
    except Exception as e:
        # This will now tell you the EXACT line/reason in your VS Code terminal
        print(f"--- SERVER ERROR: {str(e)} ---")
        return jsonify({
            "error": "Python Error",
            "details": str(e)
        }), 500

# --- THE HTML_TEMPLATE (Keep the same as the previous one) ---
HTML_TEMPLATE = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Workflow Architect AI</title>
    <script src="https://cdn.tailwindcss.com"></script>
    <link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;600;800&display=swap" rel="stylesheet">
    <style>
        body { font-family: 'Inter', sans-serif; }
        .glass { background: rgba(255, 255, 255, 0.95); backdrop-filter: blur(10px); }
    </style>
</head>
<body class="bg-gradient-to-br from-slate-50 to-indigo-100 min-h-screen pb-20">
    <div class="max-w-5xl mx-auto pt-12 px-4">
        <div class="text-center mb-10">
            <span class="bg-indigo-100 text-indigo-700 text-xs font-bold px-3 py-1 rounded-full uppercase tracking-widest">Hackathon MVP</span>
            <h1 class="text-5xl font-extrabold text-slate-900 mt-4 tracking-tight">AI Workflow <span class="text-indigo-600">Architect</span></h1>
            <p class="text-slate-600 mt-3 text-lg">Turn business "ideas" into technical blueprints in seconds.</p>
        </div>

        <div class="glass p-8 rounded-3xl shadow-2xl border border-white">
            <label class="block text-sm font-semibold text-slate-700 mb-2">What process do you want to automate?</label>
            <textarea id="prompt" class="w-full p-5 border-2 border-slate-200 rounded-2xl focus:border-indigo-500 focus:ring-4 focus:ring-indigo-100 outline-none h-32 transition-all text-slate-800 placeholder:text-slate-400" 
                placeholder="Example: When an employee joins, send a welcome email, create a Slack account, and assign a buddy."></textarea>
            
            <button onclick="generate()" id="btn" class="mt-6 w-full bg-indigo-600 hover:bg-indigo-700 text-white font-bold py-5 rounded-2xl transition-all transform hover:scale-[1.01] active:scale-95 shadow-xl flex items-center justify-center gap-2">
                <span>Build My Blueprint</span>
            </button>
        </div>

        <div id="result" class="hidden mt-12 space-y-6">
            <div class="flex items-center gap-3">
                <div class="h-8 w-1 bg-indigo-600 rounded-full"></div>
                <h2 id="wf-title" class="text-2xl font-bold text-slate-800"></h2>
            </div>
            <div class="grid grid-cols-1 md:grid-cols-3 gap-6">
                <div class="md:col-span-2 space-y-4">
                    <div class="bg-white p-6 rounded-2xl shadow-md border border-slate-100">
                        <h3 class="text-sm font-bold text-slate-400 uppercase tracking-widest mb-4">Functional Steps</h3>
                        <ul id="steps" class="space-y-4"></ul>
                    </div>
                </div>
                <div class="space-y-6">
                    <div class="bg-white p-6 rounded-2xl shadow-md border border-slate-100">
                        <h3 class="text-sm font-bold text-indigo-400 uppercase tracking-widest mb-4">Technical Specs</h3>
                        <div id="tech-meta" class="space-y-3"></div>
                    </div>
                    <div class="bg-slate-900 p-6 rounded-2xl shadow-xl overflow-hidden">
                        <h3 class="text-sm font-bold text-slate-500 uppercase tracking-widest mb-4 font-mono text-[10px]">Pseudo-Code Logic</h3>
                        <pre id="json" class="text-indigo-400 text-xs font-mono whitespace-pre-wrap"></pre>
                    </div>
                </div>
            </div>
            <div class="mt-10 p-6 bg-amber-50 border border-amber-200 rounded-2xl">
                <h3 class="text-amber-800 font-bold text-sm uppercase mb-2">Raw AI Explanation</h3>
                <p id="raw-output" class="text-amber-900 text-sm italic"></p>
            </div>
        </div>
    </div>

    <script>
        async function generate() {
            const btn = document.getElementById('btn');
            const prompt = document.getElementById('prompt').value;
            const resultDiv = document.getElementById('result');
            if(!prompt) return alert("Please describe your workflow first!");
            btn.disabled = true;
            btn.innerHTML = "Processing...";
            try {
                const res = await fetch('/generate', {
                    method: 'POST',
                    headers: {'Content-Type': 'application/json'},
                    body: JSON.stringify({prompt})
                });
                const data = await res.json();
                if (data.raw_debug_info || data.raw_ai_text) {
                    document.getElementById('raw-output').innerText = data.raw_debug_info || data.raw_ai_text;
                }
                if(!res.ok) throw new Error(data.error || "Server Error");
                resultDiv.classList.remove('hidden');
                document.getElementById('wf-title').innerText = data.workflow_name;
                const stepsUl = document.getElementById('steps');
                stepsUl.innerHTML = data.steps.map((s, i) => `
                    <li class='flex items-center gap-4 p-3 rounded-xl hover:bg-slate-50 transition'>
                        <span class='flex-shrink-0 w-8 h-8 rounded-full bg-indigo-100 text-indigo-600 flex items-center justify-center font-bold text-sm'>${i+1}</span>
                        <span class='text-slate-700'>${s}</span>
                    </li>`).join('');
                const techDiv = document.getElementById('tech-meta');
                techDiv.innerHTML = `
                    <div class="text-sm text-slate-600"><b class="text-slate-800">Trigger:</b> `+data.technical_details.trigger+`</div>
                    <div class="text-sm text-slate-600"><b class="text-slate-800">Logic:</b> `+data.technical_details.logic_type+`</div>`;
                document.getElementById('json').innerText = data.raw_logic;
                resultDiv.scrollIntoView({ behavior: 'smooth' });
            } catch (err) {
                alert("Error: " + err.message);
                resultDiv.classList.remove('hidden');
            } finally {
                btn.disabled = false;
                btn.innerHTML = "Build My Blueprint";
            }
        }
    </script>
</body>
</html>
"""

if __name__ == '__main__':
    app.run(debug=True)