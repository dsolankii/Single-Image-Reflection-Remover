from flask import Flask, render_template, request, jsonify, send_from_directory
import os
import time
import base64
from PIL import Image
import io
import subprocess
import shutil
from werkzeug.utils import secure_filename
import webbrowser
from threading import Timer, Event

app = Flask(__name__)

INPUT_FOLDER = 'images/defaultDataset/input'
OUTPUT_FOLDER = 'images/defaultDataset/output'
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif', 'mp4', 'avi', 'mov', 'wmv'}
UPLOAD_FOLDER = os.path.join(os.getcwd(), 'uploads')
MAX_CONTENT_LENGTH = 16 * 1024 * 1024

app.config['INPUT_FOLDER'] = INPUT_FOLDER
app.config['OUTPUT_FOLDER'] = OUTPUT_FOLDER
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
app.config['MAX_CONTENT_LENGTH'] = MAX_CONTENT_LENGTH

processing_event = Event()
current_process = None

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

def setup_folders():
    for folder in [INPUT_FOLDER, OUTPUT_FOLDER, UPLOAD_FOLDER]:
        if os.path.exists(folder):
            shutil.rmtree(folder)
        os.makedirs(folder)

def open_browser():
    webbrowser.open('http://127.0.0.1:5000/')

def get_file_type(filename):
    ext = filename.rsplit('.', 1)[1].lower()
    return 'video' if ext in {'mp4', 'avi', 'mov', 'wmv'} else 'image'

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/upload', methods=['POST'])
def upload_file():
    setup_folders()
    
    if 'files[]' not in request.files:
        return jsonify({'error': 'No file part'}), 400
    
    files = request.files.getlist('files[]')
    uploaded_files = []
    
    for file in files:
        if file.filename == '' or not allowed_file(file.filename):
            continue
        
        if file:
            filename = secure_filename(file.filename)
            file_type = get_file_type(filename)
            input_path = os.path.join(INPUT_FOLDER, filename)
            file.save(input_path)
            
            file_info = {
                'filename': filename,
                'type': file_type,
                'path': input_path,
                'size': os.path.getsize(input_path),
                'timestamp': time.time()
            }
            uploaded_files.append(file_info)
    
    if not uploaded_files:
        return jsonify({'error': 'No valid files uploaded'}), 400
    
    return jsonify({
        'files': uploaded_files,
        'status': 'success',
        'message': f'Successfully uploaded {len(uploaded_files)} files'
    })

@app.route('/capture', methods=['POST'])
def capture():
    if not request.json or 'image' not in request.json:
        return jsonify({'error': 'No image data received'}), 400

    try:
        setup_folders()
        image_data = request.json['image'].split(',')[1]
        image_bytes = base64.b64decode(image_data)
        
        filename = f"capture_{int(time.time())}.jpg"
        input_path = os.path.join(INPUT_FOLDER, filename)
        
        with open(input_path, 'wb') as f:
            f.write(image_bytes)
        
        file_info = {
            'filename': filename,
            'type': 'image',
            'path': input_path,
            'size': os.path.getsize(input_path),
            'timestamp': time.time()
        }
        
        return jsonify({'file': file_info, 'status': 'success'})
    
    except Exception as e:
        return jsonify({'error': f'Capture failed: {str(e)}'}), 500

@app.route('/stop-capture', methods=['POST'])
def stop_capture():
    try:
        if 'video_stream' in app.config:
            app.config['video_stream'].release()
            del app.config['video_stream']
        return jsonify({'status': 'success', 'message': 'Capture stopped'})
    except Exception as e:
        return jsonify({'error': f'Failed to stop capture: {str(e)}'}), 500

@app.route('/process', methods=['POST'])
def process_image():
    global current_process
    processing_event.clear()
    
    try:
        if not os.listdir(INPUT_FOLDER):
            return jsonify({'error': 'No input files to process'}), 400

        current_process = subprocess.Popen(['python', 'main.py'])
        
        while current_process.poll() is None:
            if processing_event.is_set():
                current_process.terminate()
                return jsonify({'status': 'cancelled', 'message': 'Processing cancelled'}), 200
            time.sleep(0.1)
        
        if current_process.returncode != 0:
            return jsonify({'error': 'Processing failed'}), 500
            
        output_files = []
        for filename in os.listdir(OUTPUT_FOLDER):
            file_path = os.path.join(OUTPUT_FOLDER, filename)
            output_files.append({
                'filename': filename,
                'type': get_file_type(filename),
                'path': file_path,
                'size': os.path.getsize(file_path),
                'timestamp': time.time()
            })
        
        if not output_files:
            return jsonify({'error': 'No output generated'}), 500
            
        return jsonify({
            'status': 'success',
            'output_files': output_files
        })
            
    except Exception as e:
        return jsonify({'error': f'Processing failed: {str(e)}'}), 500

@app.route('/cancel', methods=['POST'])
def cancel_processing():
    global current_process
    try:
        processing_event.set()
        if current_process:
            current_process.terminate()
        return jsonify({'status': 'success', 'message': 'Processing cancelled'})
    except Exception as e:
        return jsonify({'error': f'Failed to cancel processing: {str(e)}'}), 500

@app.route('/input/<filename>')
def input_file(filename):
    try:
        return send_from_directory(INPUT_FOLDER, filename)
    except Exception as e:
        return jsonify({'error': f'Failed to retrieve input file: {str(e)}'}), 404

@app.route('/output/<filename>')
def output_file(filename):
    try:
        return send_from_directory(OUTPUT_FOLDER, filename)
    except Exception as e:
        return jsonify({'error': f'Failed to retrieve output file: {str(e)}'}), 404

@app.errorhandler(413)
def request_entity_too_large(error):
    return jsonify({'error': 'File too large'}), 413

@app.errorhandler(500)
def internal_server_error(error):
    return jsonify({'error': 'Internal server error'}), 500

@app.errorhandler(404)
def not_found_error(error):
    return jsonify({'error': 'Resource not found'}), 404

if __name__ == '__main__':
    setup_folders()
    Timer(1.5, open_browser).start()
    app.run(debug=True, host='0.0.0.0', port=5000)

@app.route('/input/<filename>', methods=['DELETE'])
def delete_input_file(filename):
    try:
        file_path = os.path.join(INPUT_FOLDER, filename)
        if os.path.exists(file_path):
            os.remove(file_path)
            return jsonify({'status': 'success', 'message': 'File deleted successfully'})
        else:
            return jsonify({'error': 'File not found'}), 404
    except Exception as e:
        return jsonify({'error': f'Failed to delete file: {str(e)}'}), 500
