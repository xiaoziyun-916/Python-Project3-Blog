@echo off
cd /d "%~dp0"
if not exist .venv\Scripts\python.exe python -m venv .venv
call .venv\Scripts\activate.bat || goto end
python -m pip install -r requirements.txt || goto end
python manage.py migrate || goto end
python verify.py || goto end
python manage.py seed_demo || goto end
set BLOG_DEBUG=1
python manage.py runserver 127.0.0.1:8000
:end
pause
