from flask import Flask, render_template, request, jsonify, send_file,render_template_string
import pandas as pd
import os
from transformation_tool.tool import ExcelTransformationTool  # Your existing logic

app = Flask(__name__)

UPLOAD_FOLDER = 'uploads'
OUTPUT_FOLDER = 'outputs'
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
os.makedirs(OUTPUT_FOLDER, exist_ok=True)

transformer = ExcelTransformationTool()

@app.route('/')
def home():
    return render_template('index.html')

@app.route('/upload', methods=['POST'])
def upload_file():
    file = request.files['file']
    if file:
        filepath = os.path.join(UPLOAD_FOLDER, file.filename)
        file.save(filepath)
        return jsonify({'status': 'success', 'filename': file.filename})
    return jsonify({'status': 'fail', 'message': 'No file uploaded'})

@app.route('/transform', methods=['POST'])
def transform():
    data = request.json
    filename = data.get('filename')
    if not filename:
        return jsonify({'status': 'fail', 'message': 'No filename provided'})

    input_path = os.path.join(UPLOAD_FOLDER, filename)
    output_path = os.path.join(OUTPUT_FOLDER, 'transformed_output.xlsx')
    report_path = os.path.join(OUTPUT_FOLDER, 'mapping_report.xlsx')

    try:
        result_df, mapping_report = transformer.process_excel_file(input_path)
        transformer.save_results(result_df, mapping_report, output_path, report_path)
        return jsonify({'status': 'success'})
    except Exception as e:
        return jsonify({'status': 'error', 'message': str(e)})

@app.route('/view')
def view_transformed():
    output_path = os.path.join(OUTPUT_FOLDER, 'transformed_output.xlsx')  # FIXED path
    if not os.path.exists(output_path):
        return "Transformed file not found", 404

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
            <h3>📄 Transformed Excel Preview</h3>
            {html_table}
        </body>
        </html>
        """)
    except Exception as e:
        return f"Error reading transformed file: {e}", 500


@app.route('/download')
def download():
    return send_file(os.path.join(OUTPUT_FOLDER, 'transformed_output.xlsx'), as_attachment=True)

if __name__ == '__main__':
    app.run(debug=True)
