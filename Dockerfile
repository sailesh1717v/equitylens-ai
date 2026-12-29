FROM python:3.12-slim

WORKDIR /app

COPY requirements.txt .

RUN pip install --no-cache-dir -r requirements.txt

COPY . .

EXPOSE 8501

CMD ["sh", "-c", "python -m streamlit run market_intelligence/dashboard.py --server.port=$PORT --server.address=0.0.0.0"]