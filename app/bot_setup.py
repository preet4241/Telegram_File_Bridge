#!/usr/bin/env python3
"""
Bot Setup Helper - Generate user keys for testing
Run this to generate a sample 12-digit key for a user
"""

import json
import os
import random
import string
from datetime import datetime

USERS_DB_FILE = 'uploads/users_db.json'

def generate_secret_key():
    """Generate a 12-digit random key"""
    return ''.join(random.choices(string.digits, k=12))

def create_test_user():
    """Create a test user and return the secret key"""
    users = {}
    if os.path.exists(USERS_DB_FILE):
        with open(USERS_DB_FILE, 'r') as f:
            users = json.load(f)
    
    secret_key = generate_secret_key()
    
    # Check if key already exists
    while secret_key in users:
        secret_key = generate_secret_key()
    
    users[secret_key] = {
        'user_id': f'user_{len(users) + 1}',
        'chat_id': f'chat_{len(users) + 1}',
        'created_at': datetime.now().isoformat(),
        'files_uploaded': 0,
        'files_to_telegram': 0
    }
    
    os.makedirs('uploads', exist_ok=True)
    with open(USERS_DB_FILE, 'w') as f:
        json.dump(users, f, indent=2)
    
    return secret_key, users[secret_key]

if __name__ == '__main__':
    print("=" * 60)
    print("🤖 Telegram File Bridge - Bot Setup Helper")
    print("=" * 60)
    
    key, user = create_test_user()
    
    print("\n✅ User Created Successfully!")
    print(f"\n📝 Secret Key (12 digits): {key}")
    print(f"👤 User ID: {user['user_id']}")
    print(f"💬 Chat ID: {user['chat_id']}")
    print("\n" + "=" * 60)
    print("📌 Instructions:")
    print("  1. Copy the secret key above")
    print("  2. Go to web UI (Upload tab)")
    print("  3. Paste the key in the 'Secret Key (12 digits)' box")
    print("  4. Upload files - they will go to this user's Telegram")
    print("=" * 60)
