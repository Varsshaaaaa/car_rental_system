@echo off
echo Setting up backend...
python -m venv env || exit /b 1
call env\Scripts\activate || exit /b 1
pip install -r requirements.txt || exit /b 1
pip install --ignore-requires-python .\car_rental_sdk || exit /b 1
alembic upgrade head || exit /b 1
python scripts\seed_if_empty.py || exit /b 1

echo Setting up frontend...
cd frontend || exit /b 1
call npm install || exit /b 1
cd .. || exit /b 1

echo Setup complete.
