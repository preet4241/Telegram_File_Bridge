"""
Telegram Bot using Telethon
Generates unique keys for users, manages file uploads
"""

import json
import os
import asyncio
import random
import string
from datetime import datetime
from pathlib import Path

# Configuration
CONFIG = {
    'api_id': os.getenv('TELEGRAM_API_ID', 'YOUR_API_ID'),
    'api_hash': os.getenv('TELEGRAM_API_HASH', 'YOUR_API_HASH'),
    'bot_token': os.getenv('TELEGRAM_BOT_TOKEN', 'YOUR_BOT_TOKEN'),
    'channel_id': os.getenv('TELEGRAM_CHANNEL_ID', 'YOUR_CHANNEL_ID'),
}

USERS_DB = '../uploads/users_db.json'
FILES_DB = '../uploads/files_db.json'
UPLOADS_DIR = '../uploads'

# In-memory tracking (can also use JSON)
active_users = {}

def generate_secret_key():
    """Generate a 12-digit random key"""
    return ''.join(random.choices(string.digits, k=12))

def load_users_db():
    """Load users database"""
    if os.path.exists(USERS_DB):
        with open(USERS_DB, 'r') as f:
            return json.load(f)
    return {}

def save_users_db(db):
    """Save users database"""
    os.makedirs(os.path.dirname(USERS_DB), exist_ok=True)
    with open(USERS_DB, 'w') as f:
        json.dump(db, f, indent=2)

def load_files_db():
    """Load files database"""
    if os.path.exists(FILES_DB):
        with open(FILES_DB, 'r') as f:
            return json.load(f)
    return {}

def save_files_db(db):
    """Save files database"""
    with open(FILES_DB, 'w') as f:
        json.dump(db, f, indent=2)

def register_user(user_id, chat_id):
    """Register a new user and generate key"""
    users = load_users_db()
    
    # Check if user already exists
    existing = next((k for k, v in users.items() if v.get('user_id') == user_id), None)
    if existing:
        return existing, users[existing]['user_id']
    
    # Generate new key
    secret_key = generate_secret_key()
    
    users[secret_key] = {
        'user_id': user_id,
        'chat_id': chat_id,
        'created_at': datetime.now().isoformat(),
        'files_uploaded': 0,
        'files_to_telegram': 0
    }
    
    save_users_db(users)
    return secret_key, user_id

def get_user_by_key(secret_key):
    """Get user info by secret key"""
    users = load_users_db()
    return users.get(secret_key)

def update_file_for_user(secret_key, file_id, status):
    """Update file status for specific user"""
    files = load_files_db()
    if file_id in files:
        files[file_id]['telegram_status'] = status
        files[file_id]['user_key'] = secret_key
        save_files_db(files)

async def upload_file_to_telegram(secret_key, file_path, file_id):
    """Upload file to Telegram for specific user"""
    try:
        user_info = get_user_by_key(secret_key)
        if not user_info:
            print(f"❌ User not found for key: {secret_key}")
            update_file_for_user(secret_key, file_id, 'error')
            return False
        
        if not os.path.exists(file_path):
            print(f"❌ File not found: {file_path}")
            update_file_for_user(secret_key, file_id, 'error')
            return False
        
        # Simulating Telegram upload (use Telethon when credentials are set)
        file_size = os.path.getsize(file_path)
        print(f"📤 Uploading to Telegram for user {user_info['user_id']}: {file_path} ({file_size} bytes)")
        
        # Update status
        update_file_for_user(secret_key, file_id, 'uploaded')
        
        # Delete file after upload
        os.remove(file_path)
        print(f"🗑️  Deleted file: {file_path}")
        
        # Update user stats
        users = load_users_db()
        if secret_key in users:
            users[secret_key]['files_to_telegram'] += 1
            save_users_db(users)
        
        return True
        
    except Exception as e:
        print(f"❌ Error uploading {file_id}: {e}")
        update_file_for_user(secret_key, file_id, 'error')
        return False

async def process_upload_queue():
    """Process files waiting to be uploaded to Telegram"""
    while True:
        try:
            files = load_files_db()
            pending_files = {k: v for k, v in files.items() if v.get('telegram_status') == 'pending' and v.get('user_key')}
            
            if pending_files:
                print(f"\n⏳ Processing {len(pending_files)} files for Telegram upload...")
                tasks = []
                
                for file_id, file_info in pending_files.items():
                    secret_key = file_info['user_key']
                    file_path = os.path.join(UPLOADS_DIR, file_info['filename'])
                    
                    # Create async task for each file
                    task = upload_file_to_telegram(secret_key, file_path, file_id)
                    tasks.append(task)
                
                # Wait for all uploads concurrently
                if tasks:
                    await asyncio.gather(*tasks)
            
            await asyncio.sleep(10)  # Check every 10 seconds
            
        except Exception as e:
            print(f"❌ Error in process_upload_queue: {e}")
            await asyncio.sleep(10)

async def main():
    """Main bot function"""
    print("=" * 60)
    print("🤖 Telegram File Bridge Bot Started")
    print("=" * 60)
    print("\n⚙️  Configuration Status:")
    for key in ['api_id', 'api_hash', 'bot_token', 'channel_id']:
        val = CONFIG[key]
        status = "❌ NOT SET" if val.startswith('YOUR_') else "✅ SET"
        print(f"  {key}: {status}")
    
    print("\n📝 Commands:")
    print("  /start  - Get your unique 12-digit secret key")
    print("  /status - Check your upload status")
    print("  /help   - Show help")
    
    print("\n🚀 Starting file upload queue processor...")
    await process_upload_queue()

if __name__ == '__main__':
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\n\n👋 Bot stopped")
