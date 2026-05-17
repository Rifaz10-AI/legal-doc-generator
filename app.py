from flask import Flask, request, jsonify, render_template, send_file
from flask_cors import CORS
import os
from vector_store import search_ipc_sections
from generator import generate_complaint
from pdf_export import create_pdf

app = Flask(__name__)
CORS(app)

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/generate', methods=['POST'])
def generate():
    data = request.json
    
    if not data or not data.get('description'):
        return jsonify({"error": "Description is required"}), 400
        
    try:
        matched_ipc = search_ipc_sections(data.get('description'), top_k=5)
        complaint_text = generate_complaint(data, matched_ipc)
        
        return jsonify({
            "complaint_text": complaint_text,
            "matched_ipc": matched_ipc
        })
    except Exception as e:
        print("Error during generation:", e)
        return jsonify({"error": "Failed to generate document. Make sure GEMINI_API_KEY is configured in .env."}), 500

@app.route('/export-pdf', methods=['POST'])
def export_pdf():
    data = request.json
    complaint_text = data.get('complaint_text')
    
    if not complaint_text:
        return jsonify({"error": "Complaint text is required"}), 400
        
    try:
        pdf_path = create_pdf(complaint_text)
        return send_file(pdf_path, as_attachment=True, download_name="Legal_Complaint.pdf")
    except Exception as e:
        print("Error exporting PDF:", e)
        return jsonify({"error": str(e)}), 500

if __name__ == '__main__':
    app.run(debug=True, port=5000)
