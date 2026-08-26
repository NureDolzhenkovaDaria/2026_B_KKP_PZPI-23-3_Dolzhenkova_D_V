@echo off
start cmd /k "python -m uvicorn backend:app --reload"
timeout /t 3
python -m streamlit run frontend.py