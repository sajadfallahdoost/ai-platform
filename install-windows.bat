@echo off
echo Installing AI Platform Backend Dependencies for Windows...

echo.
echo Step 1: Upgrading pip...
python -m pip install --upgrade pip

echo.
echo Step 2: Installing core dependencies (without Pillow)...
pip install -r requirements-minimal.txt

echo.
echo Step 3: Installing Pillow separately (this may take a while)...
pip install Pillow==10.0.1

echo.
echo Step 4: Installing Google Cloud AI Platform (optional)...
pip install google-cloud-aiplatform==1.38.1

echo.
echo Installation completed!
echo.
echo Next steps:
echo 1. Copy env.example to .env and configure your settings
echo 2. Run: python manage.py migrate
echo 3. Run: python manage.py setup_ai_providers
echo 4. Run: python manage.py setup_plans
echo 5. Run: python manage.py runserver
echo.
pause
