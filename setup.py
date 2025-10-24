#!/usr/bin/env python
"""
Setup script for AI Platform Backend
"""
import os
import sys
import subprocess
import django
from django.core.management import execute_from_command_line

def run_command(command, description):
    """Run a command and handle errors."""
    print(f"\n🔄 {description}...")
    try:
        result = subprocess.run(command, shell=True, check=True, capture_output=True, text=True)
        print(f"✅ {description} completed successfully")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ {description} failed: {e.stderr}")
        return False

def setup_django():
    """Setup Django environment."""
    os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'ai_platform.settings')
    django.setup()

def main():
    """Main setup function."""
    print("🚀 Setting up AI Platform Backend...")
    
    # Check if we're in the right directory
    if not os.path.exists('manage.py'):
        print("❌ Please run this script from the project root directory")
        sys.exit(1)
    
    # Install dependencies
    if not run_command("pip install -r requirements.txt", "Installing dependencies"):
        sys.exit(1)
    
    # Setup Django
    setup_django()
    
    # Run migrations
    if not run_command("python manage.py migrate", "Running database migrations"):
        sys.exit(1)
    
    # Setup AI providers
    if not run_command("python manage.py setup_ai_providers", "Setting up AI providers"):
        print("⚠️  AI providers setup failed, but continuing...")
    
    # Setup subscription plans
    if not run_command("python manage.py setup_plans", "Setting up subscription plans"):
        print("⚠️  Plans setup failed, but continuing...")
    
    # Create superuser if it doesn't exist
    try:
        from django.contrib.auth import get_user_model
        User = get_user_model()
        if not User.objects.filter(is_superuser=True).exists():
            print("\n🔐 Creating superuser...")
            print("Please enter the following information for the admin user:")
            execute_from_command_line(['manage.py', 'createsuperuser'])
    except Exception as e:
        print(f"⚠️  Superuser creation failed: {e}")
    
    print("\n🎉 Setup completed successfully!")
    print("\n📋 Next steps:")
    print("1. Copy env.example to .env and configure your environment variables")
    print("2. Set up your AI provider API keys in .env")
    print("3. Configure your database and Redis settings")
    print("4. Run 'python manage.py runserver' to start the development server")
    print("5. Visit http://localhost:8000/api/docs/ for API documentation")

if __name__ == '__main__':
    main()
