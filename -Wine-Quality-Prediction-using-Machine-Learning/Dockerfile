FROM python:3.10-slim
WORKDIR /app

# copy backend and frontend
COPY backend ./backend
COPY frontend ./frontend

# install requirements from backend folder
RUN pip install --no-cache-dir -r backend/requirements.txt

EXPOSE 8000

CMD ["uvicorn", "backend.app:app", "--host", "0.0.0.0", "--port", "8000"]
