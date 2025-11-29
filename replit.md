# Telegram File Upload Bridge

## Project Overview
A secure web application that bridges file uploads to Telegram. Users get a unique 12-digit secret key from the bot, use it on the website to upload files, and the bot automatically uploads them to the user's Telegram chat. This overcomes Telegram's slow upload speeds.

## 🔐 User-Key System

### How It Works
1. **Bot generates**: `/start` → Bot generates unique 12-digit key per user
2. **User enters key**: Paste key in web UI Upload section
3. **Upload files**: Files go to the specific user's Telegram
4. **Auto-process**: Bot queues and uploads to Telegram in background
5. **Auto-delete**: Files deleted after successful Telegram upload

### Key Tracking
- Each user gets ONE unique 12-digit key
- Files uploaded with a key go to that user's Telegram
- Backend validates key before accepting uploads
- User stats tracked (files uploaded, sent to Telegram)

## Architecture

### Frontend (Web UI)
- **Location**: `app/frontend/`
- **Technology**: HTML5, CSS3, Vanilla JavaScript
- **Features**:
  - Secret key input with validation
  - Drag & drop file upload with progress tracking
  - Multiple sections: Upload, Files, Telegram Status, Statistics
  - Real-time file management
  - Concurrent file uploads

### Backend API
- **Location**: `app/backend/app.py`
- **Framework**: Flask with CORS
- **Port**: 5000
- **Features**:
  - Key validation before upload
  - File upload with validation (2GB max)
  - User-key tracking database
  - File metadata storage (JSON)
  - REST API endpoints
  - Statistics per user

### Telegram Bot
- **Location**: `app/bot/telegram_bot.py`
- **Library**: Telethon 1.42.0 with cryptg optimization
- **Status**: Ready for Telegram integration
- **Features**:
  - Generates 12-digit secret keys
  - Async file upload queue processing
  - Parallel concurrent uploads (asyncio.gather)
  - Auto-delete files after Telegram upload
  - User-specific uploads
  - Non-blocking background service
  - **Performance Optimized**: Uses cryptg for 5-10x faster encryption

## File Structure
```
app/
├── backend/
│   └── app.py              # Flask API server
├── bot/
│   └── telegram_bot.py     # Telegram bot service
├── frontend/
│   ├── index.html          # Main UI
│   └── static/
│       ├── style.css       # Styling
│       └── script.js       # Frontend logic
├── bot_setup.py            # Generate test keys
├── uploads/                # File storage directory
├── requirements.txt        # Python dependencies
└── .gitignore
```

## API Endpoints

### Validate Secret Key
`POST /api/validate-key`
- Check if key is valid
- Returns: user_id, files_uploaded count

### Upload File
`POST /api/upload`
- Upload a new file with secret key
- Returns: file_id, filename, size
- **Requires**: secret_key in form data

### List Files
`GET /api/files`
- Get all uploaded files
- Returns: array of file objects with status

### Get File Status
`GET /api/file/<file_id>/status`
- Check individual file status

### Delete File
`DELETE /api/file/<file_id>/delete`
- Remove file from storage

### Get Statistics
`GET /api/stats`
- Overall statistics

## Setup Instructions

### 1. Generate Test Key
```bash
cd app
python bot_setup.py
```
This creates a test user and prints a 12-digit secret key to use.

### 2. Use Web UI
1. Copy the secret key
2. Go to Upload section
3. Paste key - it validates in real-time
4. Upload files (single or multiple)
5. Files appear in "My Files" tab

### 3. Telegram Bot Configuration (Required for actual Telegram uploads)
Get credentials from https://my.telegram.org:
- Create app → `API_ID`, `API_HASH`
- Message @BotFather → create bot → `BOT_TOKEN`

**Set in Replit Secrets:**
```
TELEGRAM_API_ID=your_api_id
TELEGRAM_API_HASH=your_api_hash
TELEGRAM_BOT_TOKEN=your_bot_token
```

### 4. Run Bot Service
```bash
cd app
python bot/telegram_bot.py
```

## Supported File Types
PDF, TXT, PNG, JPG, JPEG, GIF, ZIP, RAR, MP4, MKV, AVI, DOC, DOCX, XLS, XLSX

## Features Implemented
✅ Unique 12-digit secret keys per user
✅ Web UI with secret key input
✅ Key validation (real-time backend check)
✅ User-key tracking database
✅ Fast file uploads with progress
✅ Multiple concurrent file uploads
✅ File management (list, delete)
✅ User-specific Telegram uploads
✅ Async bot processing (non-blocking)
✅ Auto-delete files after upload
✅ Real-time statistics
✅ Responsive design with gradient UI

## Data Files
- `uploads/files_db.json` - File metadata and status
- `uploads/users_db.json` - User keys and statistics

## Performance Optimizations (Nov 29, 2025)

### Telethon Upload Speed Improvements:
1. **cryptg Library** (v0.5.0+)
   - C-based encryption instead of Python
   - 5-10x faster encryption performance
   - Automatically used by Telethon when installed

2. **Parallel Uploads**
   - Multiple files upload concurrently using asyncio.gather
   - Non-blocking asynchronous operations
   - Efficient resource utilization

3. **Async/Await Optimization**
   - Proper async/await patterns throughout
   - No progress callbacks (reduces overhead)
   - I/O-bound operations optimized for concurrency

## Completed Features
1. ✅ Key generation and validation
2. ✅ Web UI with key input + responsive design
3. ✅ User-file association
4. ✅ Telethon client for Telegram uploads
5. ✅ Performance optimizations (cryptg + parallel uploads)
6. ✅ Auto-delete files after upload
7. ✅ Real-time statistics & status tracking
8. ✅ Ready for production deployment

## User Preferences
- Hindustani/Hindi friendly project
- Clean, modern UI with gradient design
- Fast upload speeds priority
- Secure user-key system
- Non-blocking background processing
