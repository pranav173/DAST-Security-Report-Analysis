from flask import Flask, render_template, request
import pdfplumber
import google.generativeai as genai

genai.configure(api_key="AIzaSyA4LeLQ5UW4v0GiZkNZHTS5m-ElbhdWLmA")

app = Flask(__name__)


def extract_text_from_pdf(pdf_file):
    text = ""
    with pdfplumber.open(pdf_file) as pdf:
        for page in pdf.pages:
            text += page.extract_text() or ""
    return text


def analyze_dast(text):
    try:
        model = genai.GenerativeModel("gemini-2.5-flash")

        prompt = f"""
        
        Extract All vulnerabilities from the report.
        
Give output strictly in this format:

Vulnerability: <name>
Severity: <High/Medium/Low>
Description: <text>
Remediation: <fix>

List all vulnerabilities clearly in plain text format.

Report:
{text[:300000]}
"""

        response = model.generate_content(prompt)

        if response and hasattr(response, "text"):
            return response.text
        else:
            return ""

    except Exception as e:
        print("AI ERROR:", e)
        return ""



def format_result(text):
    data = []
    blocks = text.split("\n\n")

    for block in blocks:
        lines = block.split("\n")
        item = {"name": "", "severity": "", "desc": "", "fix": ""}

        for line in lines:
            if "Vulnerability" in line:
                item["name"] = line.split(":")[-1].strip()
            elif "Severity" in line:
                item["severity"] = line.split(":")[-1].strip()
            elif "Description" in line:
                item["desc"] = line.split(":")[-1].strip()
            elif "Remediation" in line:
                item["fix"] = line.split(":")[-1].strip()

        if item["name"]:
            data.append(item)

    return data



@app.route("/")
def home():
    return render_template("index.html", data=None)



@app.route("/analyse", methods=["POST"])
def analyse():
    print("ANALYSE CLICKED")

    file = request.files.get("file")

    if file:
        try:
            text = extract_text_from_pdf(file)
            print("TEXT EXTRACTED")


            result = analyze_dast(text)
            print("AI RESULT:", result)

            data = format_result(result)
            print("FORMATTED DATA:", data)

            return render_template("index.html", data=data)

        except Exception as e:
            print("ERROR:", e)
            return f"Error: {e}"

    return "No file uploaded"


if __name__ == "__main__":
    print("Starting Flask App...")
    app.run(debug=True, port=5001)