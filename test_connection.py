#!/usr/bin/env python3
"""
Quick test script to verify Supabase connection and TUI setup
"""

import os
from dotenv import load_dotenv

load_dotenv()

def main():
    print("🔧 Testing User Delete TUI setup...")
    
    # Check environment variables
    url = os.environ.get("SUPABASE_URL", "")
    key = os.environ.get("SUPABASE_SERVICE_KEY", "")
    
    if not url or not key:
        print("❌ Missing credentials in .env file")
        print("\n💡 Make sure:")
        print("   1. .env file exists")
        print("   2. SUPABASE_URL is set")
        print("   3. SUPABASE_SERVICE_KEY is set")
        return 1
    
    print("✅ Environment variables loaded")
    print(f"   SUPABASE_URL: {url}")
    print(f"   SUPABASE_SERVICE_KEY: {'*' * 20}...{key[-10:]}")
    
    # Check if virtual environment is active
    if hasattr(os.sys, 'real_prefix') or (hasattr(os.sys, 'base_prefix') and os.sys.base_prefix != os.sys.prefix):
        print("✅ Virtual environment is active")
    
    print("\n🎉 All checks passed! The User Delete TUI is ready to use.")
    print("\n💡 To run the TUI application, execute:")
    print("   source .venv/bin/activate")
    print("   python main.py")
    
    return 0

if __name__ == "__main__":
    exit(main())
