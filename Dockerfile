# Sandbox image for --docker: python:3.11-slim + pytest, run with --network none
FROM python:3.11-slim
RUN pip install --no-cache-dir pytest
WORKDIR /work
