FROM ghcr.io/berriai/litellm-non_root:1.110.4@sha256:c626bac46847bc539118c252a63c430728088e1cd0707ca39ff4ed5f7868057a

LABEL org.opencontainers.image.source="https://github.com/home-ops/litellm" \
      org.opencontainers.image.description="LiteLLM 1.110.4 with the GitHub Copilot Responses-bridge credential fix" \
      io.home-ops.litellm.upstream-fix-commit="9cbcd5bf4c41d0602efdfe92aa4905af8abe7975"

USER 0:0

COPY scripts/patch_litellm.py /tmp/patch_litellm.py
COPY tests/smoke_patched_image.py /tmp/smoke_patched_image.py

RUN /app/.venv/bin/python /tmp/patch_litellm.py \
      --root /app/.venv/lib/python3.13/site-packages/litellm \
    && /app/.venv/bin/python /tmp/smoke_patched_image.py \
    && rm -f /tmp/patch_litellm.py /tmp/smoke_patched_image.py

USER 65534:65534
