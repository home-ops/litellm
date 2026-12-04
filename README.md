# LiteLLM Copilot Responses-bridge fix

This repository publishes `ghcr.io/home-ops/litellm`, a non-root wrapper around
the official LiteLLM `1.110.4` image. It backports upstream fix
[`9cbcd5b`](https://github.com/BerriAI/litellm/commit/9cbcd5bf4c41d0602efdfe92aa4905af8abe7975)
for [issue #45883](https://github.com/BerriAI/litellm/issues/45883): preserve
`litellm_credential_name` when GitHub Copilot Responses models pass through the
Chat Completions-to-Responses bridge.

The image keeps upstream LiteLLM code and runtime behavior otherwise unchanged.
It does not contain API keys, create LLM credentials, or connect a user's GitHub
account. Keep `github-copilot` configured as a per-user OAuth credential and
reference it from each Copilot model in LiteLLM config.

## Use

Current published and deployed image:

```yaml
image: ghcr.io/home-ops/litellm:1.110.4-copilot-bridge-20261204T012647Z-df76a6e5bf9b-47243500951@sha256:df1ec31719ecb825dd760e48d9d25ea8ee1699c71812d64c61c6ee3426ffe8cb
```

The image defaults to UID/GID `65534:65534`, matching the official upstream
non-root image. The GHCR package is public; keep it public for unauthenticated
pulls.

The image build is separate from the Flux deployment repository. Update the
LiteLLM Deployment there to the published immutable reference, then reconcile
Flux. This repository does not change cluster state. The fix was confirmed after
[Flux PR #1379](https://github.com/ebCrypto/flux-kustomize-helm/pull/1379).

If the destination cluster verifies image signatures, trust this repository's
Cosign identity and the `ghcr.io/home-ops/litellm` image path before deploying.

## Patch and maintenance

`scripts/patch_litellm.py` applies the two allowlist additions from upstream
commit `9cbcd5b` to the digest-pinned base image. The patch fails closed if
upstream source layout changes. CI tests both the patch behavior and the built
image's parameter forwarding.

Renovate may propose a newer upstream image version and digest. Review each
update: keep the backport while the upstream image lacks the fix, and remove
the patch once an official base image contains it. Do not automerge base-image
updates.

## Publishing

- Pull requests run patch tests, build the image, smoke-test it under UID/GID
  `65534:65534` with a read-only root filesystem, and scan the result.
- Merges to `main` build and publish an immutable, commit-derived tag.
- The publishing workflow signs the image digest with keyless Cosign.
- GitHub Actions uses `GITHUB_TOKEN` with `packages: write`; the workflow must
  run in this `home-ops` repository to publish under `ghcr.io/home-ops`.

Published digests use signing identity
`https://github.com/home-ops/litellm/.github/workflows/build.yaml@refs/heads/main`
and issuer `https://token.actions.githubusercontent.com`.

Verify the deployed digest with:

```sh
repository='https://github.com/home-ops/litellm'
identity="${repository}/.github/workflows/build.yaml@refs/heads/main"
issuer='https://token.actions.githubusercontent.com'
digest='sha256:df1ec31719ecb825dd760e48d9d25ea8ee1699c71812d64c61c6ee3426ffe8cb'

cosign verify \
  --certificate-identity="$identity" \
  --certificate-oidc-issuer="$issuer" \
  "ghcr.io/home-ops/litellm@${digest}"
```
