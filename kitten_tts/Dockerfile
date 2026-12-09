FROM python:3.13-slim

ARG BUILD_VERSION=dev
ENV PIP_NO_CACHE_DIR=1 \
    PYTHONUNBUFFERED=1 \
    HF_HOME=/data/hf \
    KITTEN_APP_VERSION=${BUILD_VERSION}

COPY requirements.txt requirements-nodeps.txt /tmp/
RUN pip install --no-deps -r /tmp/requirements-nodeps.txt \
 && pip install -r /tmp/requirements.txt

# Fail the build early if the ONNX path needs something that was skipped.
RUN python -c "from kittenml import KittenTTS; print('kittenml import ok')"

COPY server.py /server.py

CMD ["python3", "/server.py"]
