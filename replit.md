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
  - Two-step upload: Select & Preview → Upload to Telegram
  - File preview section shows all selected files before upload
  - "Analysis file" button (ready for custom function)
  - "Upload to telegram" button for individual file upload
  - Secret key input at bottom of upload section
  - Drag & drop file selection
  - Multiple tabs: Upload, Files, Telegram Status, Statistics
  - Real-time file management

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
  - **Caption Format**: Only filename (no extra metadata)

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

### 2. Use Web UI (New Two-Step Flow)
1. Click Upload area or drag files (no key required yet)
2. Select files (1 or multiple)
3. Files appear in "Selected Files" preview section
4. For each file:
   - **🔍 Analysis file** - Analyze file details (function customizable)
   - **📤 Upload to telegram** - Click this button to upload
5. When uploading:
   - System checks for valid secret key at bottom
   - Enter 12-digit key if not already entered
   - File uploads to web, then bot sends to Telegram
6. File status updates in real-time
7. Completed files shown in "My Files" tab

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

## File Analysis System - Advanced Real Scanning Tools (Nov 29, 2025)

### 10+ Real Scanning Tools Integrated:

1. **🖼️ Images** - PIL/Pillow + exifread + piexif
   - Dimensions, color mode, format detection
   - EXIF tag extraction (advanced with exifread)
   - Entropy analysis for steganography detection
   - File size and color profile analysis

2. **🎵 Audio** - mutagen
   - Codec detection (MP3, FLAC, OGG, etc)
   - Duration and sample rate
   - Bitrate analysis
   - ID3 tag scanning

3. **📊 Spreadsheets** - openpyxl
   - Sheet enumeration and naming
   - Formula detection and counting
   - Macro detection
   - Multi-type cell analysis

4. **📦 Archives** - zipfile/tarfile (Advanced)
   - File enumeration and listing
   - Compression ratio analysis
   - **ZIP Bomb detection** (expansion ratio > 100x)
   - **Path traversal vulnerability** check
   - Nested archive detection
   - Integrity validation

5. **📄 Documents** - PyPDF2 + python-docx + python-pptx + chardet
   - PDF: Page count + encryption detection
   - DOCX: Paragraph count, table count, embedded images
   - PPTX: Slide count, video detection
   - TXT: Encoding detection + URL scanning

6. **💻 Code** - ast (Python), regex patterns
   - Python syntax validation using AST
   - Line counting
   - Vulnerability pattern detection

7. **🎬 Videos** - mutagen + format validation
   - Duration detection
   - Format validation
   - Codec analysis

### Advanced Security Features:
- **Cryptographic Hashing**: MD5 + SHA256 for integrity verification
- **Magic Byte Analysis**: Binary signature detection (16 file type signatures)
- **Entropy Analysis**: Detects compression/encryption anomalies
- **Bomb Detection**: Identifies ZIP/RAR compression attacks
- **Path Traversal Check**: Detects malicious archive paths

### Scanning Philosophy:
- ✅ **Only use tools that work for that file type** - No wasted resources
- ✅ **Real data, not mock** - Actual file analysis happens
- ✅ **Smart error handling** - Graceful fallbacks for corrupted files
- ✅ **Performance focused** - Fast analysis without overheads
- ✅ **Security first** - Detects real threats and vulnerabilities

### API Endpoint:
- `POST /api/analyze-file` - Real analysis with 10+ specialized tools per file type

## Completed Features
1. ✅ Key generation and validation
2. ✅ Web UI with two-step upload (preview → upload)
3. ✅ File preview section before upload
4. ✅ "Analysis file" button with full DRM/security scanning implementation
5. ✅ "Upload to telegram" button per file
6. ✅ Secret key input moved to bottom
7. ✅ User-file association
8. ✅ Telethon client for Telegram uploads (caption: filename only)
9. ✅ Performance optimizations (cryptg + parallel uploads)
10. ✅ Auto-delete files after upload
11. ✅ Real-time statistics & status tracking
12. ✅ File analysis with animated modal and typewriter effects
13. ✅ Multi-type file scanning (DRM, security, metadata)
14. ✅ Ready for production deployment

## User Preferences
- Hindustani/Hindi friendly project
- Clean, modern UI with gradient design
- Fast upload speeds priority
- Secure user-key system
- Non-blocking background processing
