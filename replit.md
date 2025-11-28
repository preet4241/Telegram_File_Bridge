# Telegram File Upload Bridge

## Project Overview
A web application that serves as a bridge for fast file uploads to Telegram. Users upload files on the website, and a bot automatically sends them to Telegram. This overcomes Telegram's slow upload speeds by batching uploads via a bot.

## Architecture

### Frontend (Web UI)
- **Location**: `app/frontend/`
- **Technology**: HTML5, CSS3, Vanilla JavaScript
- **Features**:
  - Drag & drop file upload with progress tracking
  - Multiple sections: Upload, Files, Telegram Status, Statistics
  - Responsive design with modern gradient UI
  - Real-time file management

### Backend API
- **Location**: `app/backend/app.py`
- **Framework**: Flask with CORS
- **Port**: 5000
- **Features**:
  - File upload with validation (2GB max)
  - File metadata storage (JSON database)
  - REST API endpoints for file management
  - Statistics tracking

### Telegram Bot
- **Location**: `app/bot/telegram_bot.py`
- **Library**: Telethon 1.42.0
- **Status**: Template ready for configuration
- **Features**:
  - Async file upload queue processing
  - Status tracking
  - Background service

## File Structure
```
app/
├── backend/
│   └── app.py          # Flask API server
├── bot/
│   └── telegram_bot.py # Telegram bot service
├── frontend/
│   ├── index.html      # Main UI
│   └── static/
│       ├── style.css   # Styling
│       └── script.js   # Frontend logic
├── uploads/            # File storage directory
├── requirements.txt    # Python dependencies
└── .gitignore
```

## API Endpoints

### Upload File
`POST /api/upload`
- Upload a new file
- Returns: file_id, filename, size

### List Files
`GET /api/files`
- Get all uploaded files with status
- Returns: array of file objects

### Get File Status
`GET /api/file/<file_id>/status`
- Check individual file status and Telegram upload progress

### Delete File
`DELETE /api/file/<file_id>/delete`
- Remove file from storage

### Get Statistics
`GET /api/stats`
- Overall upload statistics

## Setup Instructions

### 1. Basic Setup (Already Done)
```bash
pip install -r requirements.txt
python backend/app.py
```

### 2. Telegram Bot Configuration (Required)
To enable automatic Telegram uploads, you need:

1. **Get Telegram Credentials**:
   - Go to https://my.telegram.org
   - Create an app to get `API_ID` and `API_HASH`

2. **Create Bot Token**:
   - Message @BotFather on Telegram
   - Create a new bot
   - Get the bot `TOKEN`

3. **Find Channel ID**:
   - Create a Telegram channel or group
   - Get the channel ID

4. **Set Environment Variables** (in Replit Secrets):
   ```
   TELEGRAM_API_ID=your_api_id
   TELEGRAM_API_HASH=your_api_hash
   TELEGRAM_BOT_TOKEN=your_bot_token
   TELEGRAM_CHANNEL_ID=your_channel_id
   ```

### 3. Start Bot Service
```bash
python bot/telegram_bot.py
```

## Supported File Types
PDF, TXT, PNG, JPG, JPEG, GIF, ZIP, RAR, MP4, MKV, AVI, DOC, DOCX, XLS, XLSX

## Features Implemented
✅ Web UI with multiple sections
✅ Fast file uploads with progress
✅ File management (list, delete)
✅ Real-time statistics
✅ Responsive design
✅ File storage system
✅ Telegram bot template
✅ Status tracking

## Next Steps
1. Configure Telegram credentials in environment variables
2. Implement Telethon client in bot/telegram_bot.py
3. Add queue monitoring
4. Deploy to production

## User Preferences
- Hindustani/Hindi friendly project
- Clean, modern UI with gradient design
- Fast upload speeds priority
- Telegram integration as core feature
