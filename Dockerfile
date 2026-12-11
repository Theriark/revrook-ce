# Multi-stage image: python:3.12-slim, uid 10001, read-only root
# filesystem friendly (writable paths: /tmp as tmpfs and the /data volume).

FROM python:3.12-slim AS builder
ENV PIP_DISABLE_PIP_VERSION_CHECK=1 \
    PIP_NO_CACHE_DIR=1
WORKDIR /build
RUN python -m venv /opt/venv
# Only the hashed runtime lock is installed: no development package can enter
# the image, and --require-hashes refuses anything not in the lock.
COPY requirements.txt ./
RUN /opt/venv/bin/pip install --require-hashes --no-deps -r requirements.txt
# The pinned three.js build (PINNED.json): downloaded from the npm registry and
# verified (tarball sha512 and shasum, sha256 and size of each file) in this stage.
# The build fails on any mismatch. Nothing is loaded from a CDN at run time. The
# helper is only mounted for this step (it is in no layer); the final image receives
# just the two verified files.
RUN --mount=type=bind,source=tools/fetch_three.py,target=/mnt/fetch_three.py \
    --mount=type=bind,source=app/static/vendor/three,target=/mnt/pins \
    mkdir /build/three \
    && cp /mnt/pins/PINNED.json /mnt/pins/LICENSE /build/three/ \
    && python /mnt/fetch_three.py --dest /build/three \
    && python /mnt/fetch_three.py --dest /build/three --check

FROM python:3.12-slim
# Static OCI metadata. CI adds version, source and revision when it builds the one
# image that is later promoted to Stage and released (never rebuilt).
LABEL org.opencontainers.image.title="Revrook-CE" \
      org.opencontainers.image.description="Client security posture, insurance evidence and QBR reports for small MSPs (Community Edition)." \
      org.opencontainers.image.vendor="Theriark" \
      org.opencontainers.image.licenses="MIT"
ENV PATH=/opt/venv/bin:$PATH \
    PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    ROLE=all \
    EVIDENCE_DIR=/data/evidence
# A headless Chromium prints a report to PDF (app/reports/pdf.py). DejaVu draws the
# letters the typeface inside a report does not hold.
RUN apt-get update \
    && apt-get install -y --no-install-recommends \
        chromium-headless-shell fonts-dejavu-core \
    && rm -rf /var/lib/apt/lists/*
RUN groupadd --system --gid 10001 revrook \
    && useradd --system --uid 10001 --gid 10001 --no-create-home \
        --shell /usr/sbin/nologin revrook \
    && mkdir -p /data/evidence \
    && chown -R 10001:10001 /data
COPY --from=builder /opt/venv /opt/venv
WORKDIR /srv/revrook
COPY alembic.ini ./
COPY alembic ./alembic
COPY app ./app
# The two verified three.js files (not committed; see tools/fetch_three.py).
COPY --from=builder /build/three/three.module.js /build/three/three.core.js ./app/static/vendor/three/
# The control library and the NIST reference names (read by app.checks).
COPY data ./data
# The commit the image is built from (CI passes the source SHA), shown on the System
# page beside the version. Last, so a new commit keeps every layer above cached.
ARG REVISION=""
ENV REVROOK_REVISION=${REVISION}
USER 10001:10001
EXPOSE 8080
HEALTHCHECK --interval=30s --timeout=5s --start-period=20s --retries=3 \
    CMD ["python", "-c", "import sys, urllib.request; sys.exit(0 if urllib.request.urlopen('http://127.0.0.1:8080/healthz', timeout=3).status == 200 else 1)"]
# ROLE=all (default) starts web and worker as two processes. Use ROLE=web or
# ROLE=worker, or pass a subcommand, to run one role.
ENTRYPOINT ["python", "-m", "app.cli"]
