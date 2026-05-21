import os
import json
from flask import Flask, render_template, request, jsonify, send_file
from werkzeug.utils import secure_filename
from analyzer import analyze_app_by_name, analyze_apk
from pdf_generator import generate_report

app = Flask(__name__)
app.config['UPLOAD_FOLDER'] = 'uploads'
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

# Temporary in-memory storage for PDF generation (in a real app, use a DB or session)
LATEST_SCANS = {}

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/api/analyze/name', methods=['POST'])
def api_analyze_name():
    data = request.json
    app_name = data.get('app_name')
    if not app_name:
        return jsonify({"error": "App name is required"}), 400

    result = analyze_app_by_name(app_name)
    if "error" not in result:
        # Save to memory for PDF generation
        scan_id = secure_filename(result['name'])
        LATEST_SCANS[scan_id] = result
        result['scan_id'] = scan_id

    return jsonify(result)

@app.route('/api/analyze/apk', methods=['POST'])
def api_analyze_apk():
    if 'apk_file' not in request.files:
        return jsonify({"error": "No file uploaded"}), 400
    
    file = request.files['apk_file']
    if file.filename == '':
        return jsonify({"error": "No selected file"}), 400
        
    if file and file.filename.endswith('.apk'):
        filename = secure_filename(file.filename)
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        file.save(filepath)
        
        result = analyze_apk(filepath)
        
        # Clean up file after analysis
        try:
            os.remove(filepath)
        except:
            pass

        if "error" not in result:
            scan_id = secure_filename(result['name'])
            LATEST_SCANS[scan_id] = result
            result['scan_id'] = scan_id
            
        return jsonify(result)
    else:
        return jsonify({"error": "Invalid file format. Please upload an APK."}), 400


@app.route('/api/report/<scan_id>', methods=['GET'])
def download_report(scan_id):
    data = LATEST_SCANS.get(scan_id)
    if not data:
        return "Report data not found", 404
        
    pdf_path = os.path.join(app.config['UPLOAD_FOLDER'], f"{scan_id}_report.pdf")
    generate_report(data, pdf_path)
    
    return send_file(pdf_path, as_attachment=True, download_name=f"{scan_id}_AppGuard_Report.pdf")

if __name__ == '__main__':
    app.run(debug=True, port=5000)
