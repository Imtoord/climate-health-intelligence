FROM python:3.12-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt && useradd --system --uid 10001 chi
COPY chi_data.py .
USER 10001
EXPOSE 8090
CMD ["python","chi_data.py","serve"]
