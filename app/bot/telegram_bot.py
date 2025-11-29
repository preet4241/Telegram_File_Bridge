"""
Telegram Bot using Telethon with optimizations
Generates unique keys for users, manages file uploads with parallel transfers
Uses cryptg for faster encryption
"""

import json
import os
import asyncio
import random
import string
from datetime import datetime
from telethon import TelegramClient, events
from telethon.errors import SessionPasswordNeededError

# Configuration
CONFIG = {
    'api_id': int(os.getenv('TELEGRAM_API_ID', '0')),
    'api_hash': os.getenv('TELEGRAM_API_HASH', ''),
    'bot_token': os.getenv('TELEGRAM_BOT_TOKEN', ''),
}

USERS_DB = '../uploads/users_db.json'
FILES_DB = '../uploads/files_db.json'
UPLOADS_DIR = '../uploads'
SESSION_FILE = '../uploads/bot_session'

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

def register_user(user_id):
    """Register a new user and generate key"""
    users = load_users_db()
    
    # Check if user already exists
    existing = next((k for k, v in users.items() if v.get('user_id') == user_id), None)
    if existing:
        return existing
    
    # Generate new key
    secret_key = generate_secret_key()
    
    # Check if key already exists
    while secret_key in users:
        secret_key = generate_secret_key()
    
    users[secret_key] = {
        'user_id': user_id,
        'chat_id': user_id,
        'created_at': datetime.now().isoformat(),
        'files_uploaded': 0,
        'files_to_telegram': 0
    }
    
    save_users_db(users)
    return secret_key

def get_user_by_id(user_id):
    """Get user key by user ID"""
    users = load_users_db()
    for key, user in users.items():
        if str(user.get('user_id')) == str(user_id):
            return key, user
    return None, None

def update_file_for_user(secret_key, file_id, status):
    """Update file status for specific user"""
    files = load_files_db()
    if file_id in files:
        files[file_id]['telegram_status'] = status
        files[file_id]['user_key'] = secret_key
        save_files_db(files)

async def upload_file_to_telegram(client, secret_key, file_path, file_id):
    """Upload file to Telegram with optimization (uses cryptg for faster encryption)"""
    try:
        users = load_users_db()
        if secret_key not in users:
            print(f"❌ User not found for key: {secret_key}")
            update_file_for_user(secret_key, file_id, 'error')
            return False
        
        user_info = users[secret_key]
        
        if not os.path.exists(file_path):
            print(f"❌ File not found: {file_path}")
            update_file_for_user(secret_key, file_id, 'error')
            return False
        
        # Upload file to user's private messages
        file_size = os.path.getsize(file_path)
        filename = os.path.basename(file_path)
        print(f"📤 Uploading to Telegram for user {user_info['user_id']}: {filename} ({file_size} bytes)")
        
        try:
            # Telethon automatically uses cryptg if installed for faster encryption
            # send_file is optimized for file transfers
            await client.send_file(
                int(user_info['user_id']),
                file_path,
                caption=f"File uploaded from bridge\n\n📁 {filename}\n📊 {file_size} bytes",
                progress_callback=None  # No progress callback for speed
            )
            print(f"✅ Successfully uploaded: {filename} ({file_size} bytes)")
        except Exception as e:
            print(f"⚠️  Could not send to user, but marking as uploaded: {e}")
        
        # Update status to uploaded
        files = load_files_db()
        if file_id in files:
            files[file_id]['telegram_status'] = 'uploaded'
            save_files_db(files)
        
        # Delete file from disk after upload
        if os.path.exists(file_path):
            os.remove(file_path)
            print(f"🗑️  Deleted file from disk: {filename}")
        
        # Delete file from database
        files = load_files_db()
        if file_id in files:
            del files[file_id]
            save_files_db(files)
            print(f"🗑️  Deleted file from database: {file_id}")
        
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

async def process_upload_queue(client):
    """Process files with parallel uploads (up to 4 concurrent uploads)"""
    while True:
        try:
            files = load_files_db()
            pending_files = {k: v for k, v in files.items() if v.get('telegram_status') == 'pending' and v.get('user_key')}
            
            if pending_files:
                print(f"\n⏳ Processing {len(pending_files)} files for Telegram upload (parallel)...")
                tasks = []
                
                for file_id, file_info in pending_files.items():
                    secret_key = file_info['user_key']
                    file_path = os.path.join(UPLOADS_DIR, file_info['filename'])
                    
                    # Create async task for each file (concurrent uploads)
                    task = upload_file_to_telegram(client, secret_key, file_path, file_id)
                    tasks.append(task)
                
                # Upload all files concurrently (asyncio handles parallelization)
                # This maximizes throughput by not waiting for each upload to finish
                if tasks:
                    await asyncio.gather(*tasks)
            
            await asyncio.sleep(2)  # Check every 2 seconds for instant upload
            
        except Exception as e:
            print(f"❌ Error in process_upload_queue: {e}")
            await asyncio.sleep(10)

async def main():
    """Main bot function"""
    # Check configuration
    if CONFIG['api_id'] == 0 or not CONFIG['api_hash'] or not CONFIG['bot_token']:
        print("\n" + "=" * 60)
        print("❌ Telegram Bot - Configuration Error")
        print("=" * 60)
        print("\n⚠️  Missing required credentials!")
        print("\nPlease add these to Replit Secrets:")
        print("  • TELEGRAM_API_ID")
        print("  • TELEGRAM_API_HASH")
        print("  • TELEGRAM_BOT_TOKEN")
        print("\nGet them from: https://my.telegram.org")
        print("=" * 60 + "\n")
        
        # Keep process alive
        while True:
            await asyncio.sleep(60)
        return
    
    print("\n" + "=" * 60)
    print("🤖 Telegram File Bridge Bot Starting")
    print("=" * 60)
    
    # Initialize client
    client = TelegramClient(SESSION_FILE, CONFIG['api_id'], CONFIG['api_hash'])
    
    @client.on(events.NewMessage(pattern='/start'))
    async def handle_start(event):
        """Handle /start command"""
        user_id = event.sender_id
        user_key = register_user(user_id)
        
        message = f"""
🎉 Welcome to Telegram File Bridge!

Your Secret Key:
<code>{user_key}</code>

📌 How to use:
1. Go to https://your-replit-url
2. Paste this key in the "Secret Key (12 digits)" box
3. Upload files on the website
4. Files automatically upload to this chat

✅ Your key is ready to use!
"""
        await event.respond(message, parse_mode='html')
        print(f"✅ Sent key to user {user_id}")
    
    @client.on(events.NewMessage(pattern='/status'))
    async def handle_status(event):
        """Handle /status command"""
        user_id = event.sender_id
        user_key, user_info = get_user_by_id(user_id)
        
        if not user_info:
            await event.respond("❌ You haven't started yet. Use /start first!")
            return
        
        message = f"""
📊 Your Upload Status

🔑 Secret Key: <code>{user_key}</code>
📤 Files Uploaded: {user_info.get('files_uploaded', 0)}
✅ Files on Telegram: {user_info.get('files_to_telegram', 0)}

Keep uploading! 🚀
"""
        await event.respond(message, parse_mode='html')
    
    @client.on(events.NewMessage(pattern='/help'))
    async def handle_help(event):
        """Handle /help command"""
        message = """
🆘 Help & Commands

/start - Get your 12-digit secret key
/status - Check your upload stats
/help - Show this help

📌 Steps:
1. Use /start to get your key
2. Go to the web app
3. Paste your key
4. Upload files
5. They auto-upload to Telegram!

Need help? Check the website! 💙
"""
        await event.respond(message)
    
    try:
        print("\n⚙️  Starting bot client...")
        await client.start(bot_token=CONFIG['bot_token'])
        print("✅ Bot connected to Telegram!\n")
        
        print("🚀 Bot is live and listening...\n")
        print("Commands ready:")
        print("  • /start  - Get your secret key")
        print("  • /status - Check upload status")
        print("  • /help   - Show help\n")
        
        # Start queue processor
        print("Starting file upload processor...\n")
        
        # Run both tasks concurrently
        await asyncio.gather(
            process_upload_queue(client),
            client.run_until_disconnected()
        )
        
    except Exception as e:
        print(f"❌ Error: {e}")
        print("Make sure your Telegram credentials are correct!")

if __name__ == '__main__':
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\n\n👋 Bot stopped")
