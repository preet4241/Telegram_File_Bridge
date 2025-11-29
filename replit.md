# Telegram File Upload Bridge

## Overview
This project is a secure web application designed to overcome slow Telegram upload speeds by bridging file uploads. Users receive a unique secret key from a Telegram bot, which they use on a web interface to upload files. The system then automatically uploads these files to the user's Telegram chat, processes them in the background, and deletes them from the server after successful transfer. The project aims to provide a fast, secure, and efficient file transfer solution with advanced file analysis capabilities, including malware and DRM detection.

## User Preferences
- Hindustani/Hindi friendly project
- Clean, modern UI with gradient design
- Fast upload speeds priority
- Secure user-key system
- Non-blocking background processing

## System Architecture

### Frontend (Web UI)
The frontend, located in `app/frontend/`, is built with HTML5, CSS3, and Vanilla JavaScript. It features a two-step upload process (Select & Preview → Upload to Telegram), file preview, drag & drop functionality, and real-time file management across multiple tabs (Upload, Files, Telegram Status, Statistics). It also includes an "Analysis file" button for advanced scanning and a secret key input for authentication.

### Backend API
The backend, `app/backend/app.py`, uses Flask with CORS and runs on port 5000. It handles key validation, file uploads (max 2GB), user-key tracking, file metadata storage, and provides REST API endpoints for key validation, file upload, listing files, checking file status, deleting files, and retrieving statistics.

### Telegram Bot
The Telegram bot, located in `app/bot/telegram_bot.py`, uses Telethon 1.42.0 with cryptg for optimized performance. It generates unique 12-digit secret keys, manages an async file upload queue with parallel concurrent uploads, and automatically deletes files post-upload. It's designed as a non-blocking background service with user-specific uploads and uses only the filename as a caption.

### File Storage and Metadata
Files are temporarily stored in the `uploads/` directory. Metadata is managed via `uploads/files_db.json` and user keys/statistics in `uploads/users_db.json`.

### File Analysis System
The system integrates 21+ advanced scanning tools for comprehensive file analysis, including:
- **Core Scanners**: PIL/Pillow (Images), mutagen (Audio/Video), openpyxl (Spreadsheets), zipfile/tarfile (Archives), PyPDF2/python-docx/python-pptx/pdfplumber (Documents), ast (Code).
- **Advanced Security**: python-magic (MIME verification), pefile (PE executables), oletools (Office VBA macros), PyCryptodome (Encryption detection), yara (Malware pattern matching), Cryptographic Hashing (MD5, SHA256).
- **Malware & Virus Detection**: Incorporates malware pattern matching (14+ signatures), string analysis, behavioral analysis, YARA rule matching, and dynamic threat analysis for risk assessment.
- **DRM Detection**: Identifies DRM protections like Widevine, PlayReady, FairPlay, AACS, BD+, and CSS, classifying them into protection levels.
The analysis system employs ultra-fast chunk-based reading for large files and runs all relevant tools without artificial limits, ensuring real analysis and graceful fallbacks.

## External Dependencies
- **Flask**: Web framework for the backend API.
- **Telethon (1.42.0)**: Python library for Telegram bot interaction.
- **cryptg**: C-based encryption library for Telethon performance optimization.
- **PIL/Pillow**: Image processing library.
- **exifread, piexif**: Libraries for EXIF data handling.
- **mutagen**: Audio and video metadata handler.
- **openpyxl**: Library for reading/writing Excel files.
- **zipfile, tarfile**: Python's built-in archive handling.
- **PyPDF2, python-docx, python-pptx, pdfplumber**: Libraries for PDF, Word, and PowerPoint document parsing.
- **ast**: Python's abstract syntax tree module for code analysis.
- **FFprobe**: External tool for video/audio stream analysis.
- **python-magic**: Library for file type identification.
- **pefile**: Library for parsing PE (Portable Executable) files.
- **oletools**: Tools to analyze OLE files (Microsoft Office documents).
- **PyCryptodome**: Cryptographic library for encryption detection.
- **YARA**: Pattern matching tool for malware research (requires system installation).
- **Telegram API**: For bot communication and file uploads (requires API_ID, API_HASH, BOT_TOKEN).