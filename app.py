import os
import json
import re
import google.generativeai as genai
from flask import Flask, render_template_string, request, jsonify, send_file
from dotenv import load_dotenv
from fpdf import FPDF
from io import BytesIO

load_dotenv()
app = Flask(__name__)

# --- CONFIGURATION ---
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "Enter your Gemini Api Key here")
genai.configure(api_key=GEMINI_API_KEY)

# Using the 2026 stable model found in your list
model = genai.GenerativeModel("models/gemini-2.5-flash")

SYSTEM_PROMPT = """
You are a Senior Business Architect. Generate a comprehensive automation blueprint in JSON.
IMPORTANT: Return ONLY raw JSON. Do not include markdown tags like ```json.
Ensure the JSON is perfectly formatted with no trailing commas.

{
  "workflow_name": "Project Name",
  "summary": "Short summary of value prop",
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
  "risk": "Main bottleneck risk",
  "logic": "Pseudo-code logic"
}
"""

@app.route('/')
def index():
    return render_template_string(HTML_TEMPLATE)

@app.route('/generate', methods=['POST'])
def generate():
    user_input = request.json.get('prompt')
    if not user_input:
        return jsonify({"error": "No prompt provided"}), 400

    try:
        response = model.generate_content(f"{SYSTEM_PROMPT}\n\nUser Input: {user_input}")
        raw_text = response.text.strip()
        
        # Clean up any AI markdown noise
        raw_text = raw_text.replace("```json", "").replace("```", "").strip()
        
        # Extract JSON using Regex
        match = re.search(r'\{.*\}', raw_text, re.DOTALL)
        if match:
            json_string = match.group(0)
            # Remove trailing commas that break standard JSON parsers
            json_string = re.sub(r',\s*([\]}])', r'\1', json_string)
            
            try:
                data = json.loads(json_string)
                return jsonify(data)
            except json.JSONDecodeError as je:
                print(f"JSON DECODE ERROR: {str(je)}")
                return jsonify({"error": "AI returned invalid JSON formatting. Try again."}), 500
        
        return jsonify({"error": "No valid blueprint found in AI response"}), 500

    except Exception as e:
        print(f"SERVER ERROR: {str(e)}")
        return jsonify({"error": str(e)}), 500

@app.route('/download_pdf', methods=['POST'])
def download_pdf():
    try:
        data = request.json
        if not data:
            return "No data provided", 400

        # Initialize PDF in Portrait mode, A4 size
        pdf = FPDF(orientation='P', unit='mm', format='A4')
        pdf.set_auto_page_break(auto=True, margin=15)
        pdf.add_page()
        
        # Define content width (A4 is 210mm wide, minus margins)
        w = 190 

        # Title
        pdf.set_font("Helvetica", 'B', 20)
        pdf.set_text_color(79, 70, 229)
        pdf.cell(w, 15, str(data.get('workflow_name', 'Business Blueprint')), align='C', new_x="LMARGIN", new_y="NEXT")
        pdf.ln(5)
        
        # Summary
        pdf.set_font("Helvetica", 'B', 12)
        pdf.set_text_color(0, 0, 0)
        pdf.cell(w, 10, "Executive Summary", new_x="LMARGIN", new_y="NEXT")
        pdf.set_font("Helvetica", '', 10)
        pdf.multi_cell(w, 7, str(data.get('summary', 'No summary available.')))
        pdf.ln(5)
        
        # Specs
        pdf.set_font("Helvetica", 'B', 12)
        pdf.cell(w, 10, "Technical Specifications", new_x="LMARGIN", new_y="NEXT")
        pdf.set_font("Helvetica", '', 10)
        specs = data.get('specs', {})
        pdf.cell(w, 7, f"Trigger: {specs.get('trigger', 'N/A')}", new_x="LMARGIN", new_y="NEXT")
        pdf.cell(w, 7, f"Complexity: {specs.get('complexity', 'N/A')}", new_x="LMARGIN", new_y="NEXT")
        pdf.cell(w, 7, f"Security: {specs.get('security', 'N/A')}", new_x="LMARGIN", new_y="NEXT")
        pdf.ln(5)

        # Phases
        for phase in data.get('phases', []):
            pdf.set_font("Helvetica", 'B', 12)
            pdf.set_fill_color(240, 240, 240)
            # Create a header row for the phase
            pdf.cell(w, 10, f" Phase: {phase.get('name', 'Unnamed Phase')}", fill=True, new_x="LMARGIN", new_y="NEXT")
            pdf.set_font("Helvetica", '', 10)
            for step in phase.get('steps', []):
                step_text = f"- [{step.get('tool', 'Task')}] {step.get('desc', '')} ({step.get('role', 'System')})"
                # Using explicit width 'w' prevents the "horizontal space" error
                pdf.multi_cell(w, 7, step_text)
            pdf.ln(3)

        # Risk
        pdf.ln(5)
        pdf.set_font("Helvetica", 'B', 11)
        pdf.set_text_color(185, 28, 28)
        pdf.cell(w, 10, "Risk Assessment:", new_x="LMARGIN", new_y="NEXT")
        pdf.set_font("Helvetica", 'I', 10)
        pdf.multi_cell(w, 7, str(data.get('risk', 'No risks identified.')))

        # Output to buffer
        buffer = BytesIO()
        pdf_bytes = pdf.output()
        buffer.write(pdf_bytes)
        buffer.seek(0)

        return send_file(
            buffer,
            as_attachment=True,
            download_name="Automation_Blueprint.pdf",
            mimetype='application/pdf'
        )
    except Exception as e:
        import traceback
        print(f"PDF ERROR: {str(e)}")
        print(traceback.format_exc())
        return str(e), 500
    
HTML_TEMPLATE = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Architect.AI | Workflow Generator</title>
    
    <script src="https://cdn.tailwindcss.com"></script>
    
    <link href="https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;600;800&display=swap" rel="stylesheet">
    
    <style>
        /* FALLBACK CSS: In case Tailwind fails to load, the page won't look broken */
        body { 
            font-family: 'Plus Jakarta Sans', -apple-system, sans-serif; 
            background-color: #f8fafc;
            margin: 0;
            padding: 0;
        }
        .hidden { display: none; }
        
        /* Ensure the layout doesn't collapse if Tailwind is missing */
        main { max-width: 1100px; margin: 0 auto; padding: 20px; }
        
        /* Smooth scrolling for the UI */
        html { scroll-behavior: smooth; }
    </style>
</head>
<body class="bg-slate-50 min-h-screen">
    <nav class="bg-white border-b border-slate-200 px-8 py-4 mb-8">
        <div class="max-w-7xl mx-auto flex justify-between items-center">
            <h1 class="text-xl font-bold text-indigo-600">Architect.AI</h1>
            <div class="flex gap-4 items-center">
                <div class="text-xs font-mono bg-slate-100 px-3 py-1 rounded text-slate-500">v2.5.Flash</div>
                <button onclick="downloadReport()" id="dl-btn" class="hidden bg-emerald-600 text-white text-xs px-4 py-2 rounded-lg font-bold hover:bg-emerald-700 transition">
                    Download PDF
                </button>
            </div>
        </div>
    </nav>

    <main class="max-w-6xl mx-auto px-4">
        <div class="bg-white rounded-3xl shadow-sm border border-slate-200 p-8 mb-8">
            <h2 class="text-2xl font-bold text-slate-900 mb-2">Create New Blueprint</h2>
            <p class="text-slate-500 mb-6 text-sm">Describe your business process in plain English.</p>
            <textarea id="prompt" class="w-full p-4 bg-slate-50 border border-slate-200 rounded-xl focus:ring-2 focus:ring-indigo-500 outline-none h-24 mb-4" placeholder="e.g. When a client pays an invoice, update QuickBooks and send a thank you email via Gmail."></textarea>
            <button onclick="generate()" id="btn" class="bg-indigo-600 text-white px-8 py-4 rounded-xl font-bold hover:bg-indigo-700 transition-all w-full md:w-auto flex items-center justify-center gap-2">
                <span>Generate Blueprint</span>
            </button>
        </div>

        <div id="result" class="hidden space-y-6 pb-20">
            <div class="grid grid-cols-1 md:grid-cols-3 gap-4">
                <div class="bg-white p-6 rounded-2xl border border-slate-200 shadow-sm">
                    <p class="text-xs font-bold text-slate-400 uppercase tracking-wider">Complexity</p>
                    <p id="stat-comp" class="text-xl font-bold text-slate-900"></p>
                </div>
                <div class="bg-white p-6 rounded-2xl border border-slate-200 shadow-sm">
                    <p class="text-xs font-bold text-slate-400 uppercase tracking-wider">Primary Trigger</p>
                    <p id="stat-trig" class="text-xl font-bold text-slate-900"></p>
                </div>
                <div class="bg-indigo-600 p-6 rounded-2xl text-white shadow-lg">
                    <p class="text-xs font-bold text-indigo-200 uppercase tracking-wider">Security Protocol</p>
                    <p id="stat-sec" class="text-xl font-bold"></p>
                </div>
            </div>

            <div class="grid grid-cols-1 lg:grid-cols-3 gap-6">
                <div class="lg:col-span-2 space-y-6">
                    <div id="phases-container" class="space-y-6"></div>
                </div>

                <div class="space-y-6">
                    <div class="bg-amber-50 p-6 rounded-2xl border border-amber-100">
                        <h3 class="text-amber-800 font-bold mb-2 uppercase text-[10px] tracking-widest">Architect Risk Note</h3>
                        <p id="risk-text" class="text-amber-900 text-sm italic"></p>
                    </div>
                    <div class="bg-slate-900 p-6 rounded-2xl shadow-xl">
                        <h3 class="text-slate-400 font-bold mb-4 uppercase text-[10px] tracking-widest font-mono text-indigo-400">Pseudo-Logic</h3>
                        <pre id="logic-code" class="text-indigo-300 text-xs font-mono whitespace-pre-wrap"></pre>
                    </div>
                </div>
            </div>
        </div>
    </main>

    <script>
        let currentBlueprintData = null;

        async function generate() {
            const btn = document.getElementById('btn');
            const prompt = document.getElementById('prompt').value;
            if(!prompt) return alert("Please enter a process description.");
            
            btn.innerHTML = "Processing...";
            btn.disabled = true;

            try {
                const res = await fetch('/generate', {
                    method: 'POST',
                    headers: {'Content-Type': 'application/json'},
                    body: JSON.stringify({prompt})
                });
                const data = await res.json();
                
                if(data.error) throw new Error(data.error);

                currentBlueprintData = data;
                
                document.getElementById('result').classList.remove('hidden');
                document.getElementById('dl-btn').classList.remove('hidden');
                
                document.getElementById('stat-comp').innerText = data.specs.complexity;
                document.getElementById('stat-trig').innerText = data.specs.trigger;
                document.getElementById('stat-sec').innerText = data.specs.security;
                document.getElementById('risk-text').innerText = data.risk;
                document.getElementById('logic-code').innerText = data.logic;

                const container = document.getElementById('phases-container');
                container.innerHTML = data.phases.map(phase => `
                    <div class="bg-white p-6 rounded-2xl border border-slate-200 shadow-sm transition hover:border-indigo-200">
                        <h3 class="font-bold text-lg text-slate-800 mb-4 border-b pb-2 flex justify-between items-center">
                            ${phase.name}
                            <span class="text-[10px] bg-indigo-50 text-indigo-600 px-2 py-1 rounded">PHASE</span>
                        </h3>
                        <div class="space-y-3">
                            ${phase.steps.map(step => `
                                <div class="flex items-center gap-4 p-3 bg-slate-50 rounded-xl border border-slate-100">
                                    <span class="text-[10px] font-bold bg-white px-2 py-1 rounded shadow-sm text-indigo-600 border border-indigo-50">${step.tool}</span>
                                    <p class="text-sm text-slate-700 flex-1">${step.desc}</p>
                                    <span class="text-[10px] text-slate-400 font-bold uppercase">${step.role}</span>
                                </div>
                            `).join('')}
                        </div>
                    </div>
                `).join('');

                window.scrollTo({ top: document.getElementById('result').offsetTop - 20, behavior: 'smooth' });

            } catch(e) { 
                alert("Error: " + e.message); 
            } finally { 
                btn.innerHTML = "Generate Blueprint"; 
                btn.disabled = false;
            }
        }

        async function downloadReport() {
            if (!currentBlueprintData) return;
            
            const btn = document.getElementById('dl-btn');
            btn.innerHTML = "Generating PDF...";
            
            try {
                const res = await fetch('/download_pdf', {
                    method: 'POST',
                    headers: {'Content-Type': 'application/json'},
                    body: JSON.stringify(currentBlueprintData)
                });
                const blob = await res.blob();
                const url = window.URL.createObjectURL(blob);
                const a = document.createElement('a');
                a.href = url;
                a.download = "Automation_Blueprint.pdf";
                document.body.appendChild(a);
                a.click();
                a.remove();
            } catch (err) {
                alert("Failed to download PDF.");
            } finally {
                btn.innerHTML = "Download PDF";
            }
        }
    </script>
</body>
</html>
"""

if __name__ == '__main__':
    app.run(debug=True)