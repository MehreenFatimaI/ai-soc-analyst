FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1

WORKDIR /app
COPY requirements.txt requirements-api.txt ./
RUN pip install -r requirements.txt

COPY socanalyst ./socanalyst
COPY scripts ./scripts
COPY samples ./samples
COPY knowledge_docs ./knowledge_docs
COPY threat_intel ./threat_intel
COPY .streamlit ./.streamlit

# Run as an unprivileged user; it owns /app so the knowledge base can be built on first use.
RUN useradd --create-home --uid 1000 soc && chown -R soc /app
USER soc

EXPOSE 8501
HEALTHCHECK --interval=30s --timeout=5s --start-period=30s \
    CMD python -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8501/_stcore/health')"
CMD ["python", "-m", "streamlit", "run", "scripts/dashboard.py", "--server.port=8501", "--server.address=0.0.0.0"]
