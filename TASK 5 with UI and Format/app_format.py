from flask import Flask, render_template, request, jsonify, send_file,render_template_string
import os
from formatting_tool.format import process_formatting  # <— This works now!
import pandas as pd
app = Flask(__name__)
UPLOAD_FOLDER = 'uploads_format'
OUTPUT_FOLDER = 'outputs_format'
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
os.makedirs(OUTPUT_FOLDER, exist_ok=True)

@app.route('/')
def home():
    return render_template('format_ui.html')

@app.route('/upload', methods=['POST'])
def upload_file():
    file = request.files['file']
    if file:
        filepath = os.path.join(UPLOAD_FOLDER, file.filename)
        file.save(filepath)
        return jsonify({'status': 'success', 'filename': file.filename})
    return jsonify({'status': 'fail', 'message': 'No file uploaded'})

@app.route('/format', methods=['POST'])
def format_file():
    data = request.json
    filename = data.get('filename')
    if not filename:
        return jsonify({'status': 'fail', 'message': 'No filename provided'})

    input_path = os.path.join(UPLOAD_FOLDER, filename)
    output_path = os.path.join(OUTPUT_FOLDER, 'formatted_output.xlsx')

    try:
        process_formatting(input_path, output_path)  # Call your formatting function
        return jsonify({'status': 'success'})
    except Exception as e:
        return jsonify({'status': 'error', 'message': str(e)})

@app.route('/view')
def view():
    output_path = os.path.join(OUTPUT_FOLDER, 'formatted_output.xlsx')
    if not os.path.exists(output_path):
        return "Formatted file not found", 404

    try:
        df = pd.read_excel(output_path)
        html_table = df.head(50).to_html(index=False, classes='excel-table')
        return render_template_string(f"""
        <!DOCTYPE html>
        <html>
        <head>
            <style>
                body {{
                    font-family: Arial, sans-serif;
                    padding: 20px;
                }}
                .excel-table {{
                    width: 100%;
                    border-collapse: collapse;
                }}
                .excel-table th, .excel-table td {{
                    border: 1px solid #ccc;
                    padding: 8px;
                    text-align: left;
                }}
                .excel-table th {{
                    background-color: #f4f4f4;
                }}
            </style>
        </head>
        <body>
            <h3>📄 Excel Preview</h3>
            {html_table}
        </body>
        </html>
        """)
    except Exception as e:
        return f"Error reading file: {e}", 500

@app.route('/download')
def download():
    return send_file(os.path.join(OUTPUT_FOLDER, 'formatted_output.xlsx'), as_attachment=True)

if __name__ == '__main__':
    app.run(debug=True)
