from flask import Flask, request, jsonify, render_template, send_from_directory
from flask_cors import CORS
import os
from werkzeug.utils import secure_filename
from datetime import datetime
import json
import threading

app = Flask(__name__, template_folder='../frontend', static_folder='../frontend/static', static_url_path='/static')
CORS(app)

UPLOAD_FOLDER = '../uploads'
ALLOWED_EXTENSIONS = {'pdf', 'txt', 'png', 'jpg', 'jpeg', 'gif', 'zip', 'rar', 'mp4', 'mkv', 'avi', 'doc', 'docx', 'xls', 'xlsx'}
MAX_FILE_SIZE = 2147483648  # 2GB

os.makedirs(UPLOAD_FOLDER, exist_ok=True)

# Store file metadata
FILES_DB = {}
USERS_DB = {}
DB_FILE = '../uploads/files_db.json'
USERS_DB_FILE = '../uploads/users_db.json'

def load_files_db():
    global FILES_DB
    if os.path.exists(DB_FILE):
        with open(DB_FILE, 'r') as f:
            FILES_DB = json.load(f)
    return FILES_DB

def save_files_db():
    with open(DB_FILE, 'w') as f:
        json.dump(FILES_DB, f, indent=2)

def load_users_db():
    global USERS_DB
    if os.path.exists(USERS_DB_FILE):
        with open(USERS_DB_FILE, 'r') as f:
            USERS_DB = json.load(f)
    return USERS_DB

def save_users_db():
    with open(USERS_DB_FILE, 'w') as f:
        json.dump(USERS_DB, f, indent=2)

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/static/<path:filename>')
def serve_static(filename):
    return send_from_directory(app.static_folder, filename)

@app.route('/api/validate-key', methods=['POST'])
def validate_key():
    """Validate if secret key exists in users database"""
    secret_key = request.json.get('secret_key', '')
    load_users_db()
    
    if secret_key in USERS_DB:
        user_info = USERS_DB[secret_key]
        return jsonify({
            'valid': True,
            'user_id': user_info.get('user_id'),
            'files_uploaded': user_info.get('files_uploaded', 0)
        }), 200
    
    return jsonify({'valid': False, 'error': 'Invalid secret key'}), 403

@app.route('/api/upload', methods=['POST'])
def upload_file():
    # Validate secret key
    provided_key = request.form.get('secret_key', '')
    load_users_db()
    
    if provided_key not in USERS_DB:
        return jsonify({'error': 'Invalid secret key'}), 403
    
    if 'file' not in request.files:
        return jsonify({'error': 'No file part'}), 400
    
    file = request.files['file']
    if file.filename == '':
        return jsonify({'error': 'No selected file'}), 400
    
    if not allowed_file(file.filename):
        return jsonify({'error': 'File type not allowed'}), 400
    
    if file.content_length > MAX_FILE_SIZE:
        return jsonify({'error': 'File too large (max 2GB)'}), 400
    
    filename = secure_filename(file.filename)
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S_')
    filename = timestamp + filename
    
    filepath = os.path.join(UPLOAD_FOLDER, filename)
    file.save(filepath)
    
    file_size = os.path.getsize(filepath)
    
    file_id = filename
    FILES_DB[file_id] = {
        'original_name': file.filename,
        'filename': filename,
        'size': file_size,
        'upload_time': datetime.now().isoformat(),
        'telegram_status': 'pending',
        'telegram_file_id': None,
        'user_key': provided_key,
        'user_id': USERS_DB[provided_key].get('user_id')
    }
    save_files_db()
    
    # Update user stats
    USERS_DB[provided_key]['files_uploaded'] = USERS_DB[provided_key].get('files_uploaded', 0) + 1
    save_users_db()
    
    return jsonify({
        'success': True,
        'file_id': file_id,
        'filename': filename,
        'original_name': file.filename,
        'size': file_size,
        'status': 'uploaded_to_web',
        'telegram_status': 'pending'
    }), 200

@app.route('/api/files', methods=['GET'])
def list_files():
    load_files_db()
    files_list = []
    for file_id, file_info in FILES_DB.items():
        files_list.append({
            'id': file_id,
            'original_name': file_info['original_name'],
            'size': file_info['size'],
            'upload_time': file_info['upload_time'],
            'telegram_status': file_info['telegram_status'],
            'has_telegram_id': bool(file_info.get('telegram_file_id'))
        })
    
    files_list.sort(key=lambda x: x['upload_time'], reverse=True)
    return jsonify({'files': files_list}), 200

@app.route('/api/file/<file_id>/status', methods=['GET'])
def get_file_status(file_id):
    load_files_db()
    if file_id not in FILES_DB:
        return jsonify({'error': 'File not found'}), 404
    
    file_info = FILES_DB[file_id]
    return jsonify({
        'id': file_id,
        'original_name': file_info['original_name'],
        'size': file_info['size'],
        'upload_time': file_info['upload_time'],
        'telegram_status': file_info['telegram_status'],
        'telegram_file_id': file_info.get('telegram_file_id')
    }), 200

@app.route('/api/file/<file_id>/delete', methods=['DELETE'])
def delete_file(file_id):
    load_files_db()
    if file_id not in FILES_DB:
        return jsonify({'error': 'File not found'}), 404
    
    file_info = FILES_DB[file_id]
    filepath = os.path.join(UPLOAD_FOLDER, file_info['filename'])
    
    if os.path.exists(filepath):
        os.remove(filepath)
    
    del FILES_DB[file_id]
    save_files_db()
    
    return jsonify({'success': True, 'message': 'File deleted'}), 200

@app.route('/api/stats', methods=['GET'])
def get_stats():
    load_files_db()
    total_files = len(FILES_DB)
    total_size = sum(f['size'] for f in FILES_DB.values())
    telegram_pending = sum(1 for f in FILES_DB.values() if f['telegram_status'] == 'pending')
    telegram_uploaded = sum(1 for f in FILES_DB.values() if f['telegram_status'] == 'uploaded')
    
    return jsonify({
        'total_files': total_files,
        'total_size': total_size,
        'telegram_pending': telegram_pending,
        'telegram_uploaded': telegram_uploaded
    }), 200

if __name__ == '__main__':
    load_files_db()
    load_users_db()
    app.run(host='0.0.0.0', port=5000, debug=False)
