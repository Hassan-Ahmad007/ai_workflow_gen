import os
import json
import re
import google.generativeai as genai
from flask import Flask, render_template_string, request, jsonify
from dotenv import load_dotenv

load_dotenv()
app = Flask(__name__)

# --- CONFIG ---
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "AIzaSyDY6F3WDvBqp5hRVK7DidN1XQwYq7GYWj0")
genai.configure(api_key=GEMINI_API_KEY)
model = genai.GenerativeModel("models/gemini-2.5-flash")

SYSTEM_PROMPT = """
You are a Senior Business Architect. Generate a comprehensive automation blueprint in JSON.
Return ONLY JSON. No conversation. No markdown tags.
{
  "workflow_name": "Project Name",
  "summary": "Short summary",
  "phases": [
    {
      "name": "Phase Name",
      "steps": [{"desc": "Step detail", "role": "System/User", "tool": "Tool Name"}]
    }
  ],
  "specs": {
    "trigger": "Event",
    "complexity": "Low/Med/High",
    "security": "Protocol"
  },
  "risk": "Main risk here",
  "logic": "Pseudo-code"
}
"""

@app.route('/')
def index():
    return render_template_string(HTML_TEMPLATE)

@app.route('/generate', methods=['POST'])
def generate():
    user_input = request.json.get('prompt')
    try:
        response = model.generate_content(f"{SYSTEM_PROMPT}\n\nUser Input: {user_input}")
        raw_text = response.text.strip()
        match = re.search(r'\{.*\}', raw_text, re.DOTALL)
        if match:
            return jsonify(json.loads(match.group(0)))
        return jsonify({"error": "Failed to parse AI output"}), 500
    except Exception as e:
        return jsonify({"error": str(e)}), 500

HTML_TEMPLATE = """
<!DOCTYPE html>
<html lang="en">
<head>
    <script src="https://cdn.tailwindcss.com"></script>
    <link href="https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;600;800&display=swap" rel="stylesheet">
    <style>body { font-family: 'Plus Jakarta Sans', sans-serif; }</style>
</head>
<body class="bg-slate-50 min-h-screen">
    <nav class="bg-white border-b border-slate-200 px-8 py-4 mb-8">
        <div class="max-w-7xl mx-auto flex justify-between items-center">
            <h1 class="text-xl font-bold text-indigo-600">Architect.AI</h1>
            <div class="text-xs font-mono bg-slate-100 px-3 py-1 rounded text-slate-500">v2.5.Flash-Production</div>
        </div>
    </nav>

    <main class="max-w-6xl mx-auto px-4">
        <div class="bg-white rounded-3xl shadow-sm border border-slate-200 p-8 mb-8">
            <h2 class="text-2xl font-bold text-slate-900 mb-6">Create New Blueprint</h2>
            <textarea id="prompt" class="w-full p-4 bg-slate-50 border border-slate-200 rounded-xl focus:ring-2 focus:ring-indigo-500 outline-none h-24 mb-4" placeholder="Describe your business process..."></textarea>
            <button onclick="generate()" id="btn" class="bg-indigo-600 text-white px-8 py-4 rounded-xl font-bold hover:bg-indigo-700 transition-all w-full md:w-auto">Generate Blueprint</button>
        </div>

        <div id="result" class="hidden space-y-6 pb-20">
            <div class="grid grid-cols-1 md:grid-cols-3 gap-4">
                <div class="bg-white p-6 rounded-2xl border border-slate-200">
                    <p class="text-xs font-bold text-slate-400 uppercase">Complexity</p>
                    <p id="stat-comp" class="text-xl font-bold text-slate-900"></p>
                </div>
                <div class="bg-white p-6 rounded-2xl border border-slate-200">
                    <p class="text-xs font-bold text-slate-400 uppercase">Primary Trigger</p>
                    <p id="stat-trig" class="text-xl font-bold text-slate-900"></p>
                </div>
                <div class="bg-indigo-600 p-6 rounded-2xl text-white">
                    <p class="text-xs font-bold text-indigo-200 uppercase">Security Note</p>
                    <p id="stat-sec" class="text-xl font-bold"></p>
                </div>
            </div>

            <div class="grid grid-cols-1 lg:grid-cols-3 gap-6">
                <div class="lg:col-span-2 space-y-6">
                    <div id="phases-container" class="space-y-6"></div>
                </div>

                <div class="space-y-6">
                    <div class="bg-amber-50 p-6 rounded-2xl border border-amber-100">
                        <h3 class="text-amber-800 font-bold mb-2 uppercase text-xs">Risk Warning</h3>
                        <p id="risk-text" class="text-amber-900 text-sm"></p>
                    </div>
                    <div class="bg-slate-900 p-6 rounded-2xl shadow-xl">
                        <h3 class="text-slate-400 font-bold mb-4 uppercase text-xs font-mono">System Logic</h3>
                        <pre id="logic-code" class="text-indigo-300 text-xs font-mono whitespace-pre-wrap"></pre>
                    </div>
                </div>
            </div>
        </div>
    </main>

    <script>
        async function generate() {
            const btn = document.getElementById('btn');
            const prompt = document.getElementById('prompt').value;
            if(!prompt) return;
            
            btn.innerHTML = "Consulting AI...";
            btn.disabled = true;

            try {
                const res = await fetch('/generate', {
                    method: 'POST',
                    headers: {'Content-Type': 'application/json'},
                    body: JSON.stringify({prompt})
                });
                const data = await res.json();
                
                document.getElementById('result').classList.remove('hidden');
                document.getElementById('stat-comp').innerText = data.specs.complexity;
                document.getElementById('stat-trig').innerText = data.specs.trigger;
                document.getElementById('stat-sec').innerText = data.specs.security;
                document.getElementById('risk-text').innerText = data.risk;
                document.getElementById('logic-code').innerText = data.logic;

                // Build Phases
                const container = document.getElementById('phases-container');
                container.innerHTML = data.phases.map(phase => `
                    <div class="bg-white p-6 rounded-2xl border border-slate-200">
                        <h3 class="font-bold text-lg text-slate-800 mb-4 border-b pb-2">${phase.name}</h3>
                        <div class="space-y-3">
                            ${phase.steps.map(step => `
                                <div class="flex items-center gap-4 p-3 bg-slate-50 rounded-xl">
                                    <span class="text-xs font-bold bg-white px-2 py-1 rounded shadow-sm text-indigo-600">${step.tool}</span>
                                    <p class="text-sm text-slate-700 flex-1">${step.desc}</p>
                                    <span class="text-[10px] text-slate-400 font-bold uppercase">${step.role}</span>
                                </div>
                            `).join('')}
                        </div>
                    </div>
                `).join('');

            } catch(e) { alert("Error generating blueprint"); }
            finally { 
                btn.innerHTML = "Generate Blueprint"; 
                btn.disabled = false;
            }
        }
    </script>
</body>
</html>
"""

if __name__ == '__main__':
    app.run(debug=True)