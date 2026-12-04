ARG BASE_IMAGE=python:3.10-slim
FROM ${BASE_IMAGE}

ARG PIP_INDEX_URL=https://pypi.org/simple
ARG TORCH_INDEX_URL=https://download.pytorch.org/whl/cpu
ARG APT_MIRROR=deb.debian.org

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PYTHONPATH=/app \
    MODEL_PATH=/models/yolo11n.pt \
    INFERENCE_DEVICE=cpu

RUN if [ "${APT_MIRROR}" != "deb.debian.org" ]; then \
      for f in /etc/apt/sources.list /etc/apt/sources.list.d/*.sources; do \
        [ -f "$f" ] && sed -i "s|http://deb.debian.org|https://${APT_MIRROR}|g" "$f"; \
      done; \
    fi \
    && apt-get update \
    && apt-get install -y --no-install-recommends libgl1 libglib2.0-0 libgomp1 \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

COPY services/inference/requirements.txt /tmp/requirements.txt
# CPU-only torch keeps the image small and avoids pulling multi-GB CUDA wheels
# that ModelArts CPU inference does not need. Install its pure-Python deps from
# the normal PyPI mirror first, then the CPU wheels with --no-deps so pip does
# not go back to the PyTorch index for packages it does not host.
RUN pip install --no-cache-dir --index-url "${PIP_INDEX_URL}" \
      typing-extensions sympy networkx jinja2 filelock fsspec
RUN pip install --no-cache-dir --index-url "${TORCH_INDEX_URL}" --no-deps torch torchvision
RUN pip install --no-cache-dir --index-url "${PIP_INDEX_URL}" -r /tmp/requirements.txt

COPY schemas /app/schemas
COPY ml /app/ml
COPY services /app/services

# ModelArts custom-image specification uses uid=1000/gid=100 and port 8080.
# Debian slim may already have gid 100 (users); tolerate that and reuse it.
RUN (groupadd -g 100 ma-user || true) \
    && (useradd -u 1000 -g 100 -m -s /bin/bash ma-user || true) \
    && chown -R 1000:100 /app

USER 1000:100

EXPOSE 8080

# The model is mounted at /models/yolo11n.pt (or downloaded from OBS by the
# deployment platform). It is intentionally not baked into the image.
CMD ["uvicorn", "services.inference.app:app", "--host", "0.0.0.0", "--port", "8080", "--workers", "1"]
