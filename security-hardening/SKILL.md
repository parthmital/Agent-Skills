---
name: security-hardening
description: Reviews and hardens a defined security surface. Use for threat modelling, defensive code or configuration review, vulnerability or secret scans, dependency audits, OWASP checks, or fixes to security controls.
---

# Security Hardening

## Process

1. Scope the review to the requested components, risks, and trust boundaries. Include shared controls that influence them.
2. Reuse applicable scanner results and threat models.
   - For coverage gaps, match the [surface checklist](#surface-checklist) to the scope and select [defensive checks](#tool-selection).
   - Open [Scanner Fixes](#scanner-fixes) when tool output or CI failures interfere with verification.
3. Confirm findings against code and controls. Review relevant logic and authorisation manually. Record location, impact, severity, and CWE where useful.
4. Fix authorised findings by severity. Test the defensive contract at the affected boundary and report behaviour changes.
5. Recheck the finding and affected controls. Update security docs only when scope or an existing claim changes.

## Fix Rules

- Fix once, centrally (validator, auth guard, query layer, encoder), not per call site.
- Prefer framework protections. Allowlist input at boundaries, encode output by context, grant least privilege.
- A committed secret is compromised: move it to config and tell the user to rotate it.
- Upgrade dependencies via the package manager after checking changelogs. Otherwise mitigate or replace and record why.
- Never silence scanners or weaken security assertions to hide a vulnerability.
- Update tests when a fix intentionally changes response codes or rejection paths.
- Record the rule and reason inline for each justified suppression.

## Defensive Review Tools

### Surface Checklist

- Select categories for the requested trust boundaries.
- Cover OWASP Top 10:2025, including Software Supply Chain Failures and Mishandling of Exceptional Conditions.
- For LLM features, include the OWASP Top 10 for LLM Applications.
- Check for newer OWASP editions with `internet-research`.

#### Application Controls

- **Secrets:** in code, config, tests, notebooks, images, CI, docs, and history. Never logged, returned, or bundled client-side.
- **Authentication.**
  - Check password hashing (Argon2id, scrypt, or bcrypt), brute-force limits, and reset and email-change flows.
  - Check session fixation, expiry, revocation, and cookie flags.
  - Check JWT algorithm, expiry, audience, and issuer.
  - Check OAuth `state`, PKCE, and redirect URIs.
  - Check MFA for accounts that hold value.
- **Authorisation:** server-side, deny by default. IDOR, function-level checks, tenant isolation, mass assignment, exposed admin or debug routes.
- **Injection:** SQL, NoSQL, raw ORM, OS command, `eval`, template, LDAP, XPath, GraphQL, CRLF, log, CSV formula.
- **Web client:** XSS and unsafe HTML sinks, CSP, CSRF, clickjacking, open redirects, `postMessage` origins, prototype pollution, SRI.
- **Server parsing:** SSRF (including metadata endpoints), XXE, unsafe deserialisation, ReDoS, zip slip, decompression bombs.
- **Files:** path traversal, upload type and size, storage outside web root, content type, symlinks.
- **API:** schema validation, excess data exposure, rate limits, pagination caps, GraphQL depth, CORS, webhook signatures and replay, idempotency.
- **Logic and concurrency:** races, TOCTOU, double spend, negative or overflowing values, skipped steps, trusted client prices or roles.
- **Crypto:** no custom crypto or MD5/SHA-1 for security, authenticated encryption, secure randomness, constant-time comparison, TLS verification on.
- **Errors and exceptional conditions.**
  - Keep internals out of responses.
  - Deny access when authentication or validation raises an exception.
  - Release resources on error paths.
  - Security events logged and alerted on without secrets or PII, and PII minimised.

#### Supply Chain and Runtime

- **Supply chain:** CVEs, typosquats, dependency confusion, lockfiles, install scripts, unpinned versions.
- **CI/CD:** `pull_request_target` misuse, script injection from event fields, secrets exposed to forks, broad `GITHUB_TOKEN`, unpinned actions.
- **Containers and infrastructure:** root users, unpinned images, secrets in layers, public buckets, open ports, broad IAM, unencrypted storage, privileged pods.
- **Config:** debug off in production, secure defaults, HSTS, CSP, `X-Content-Type-Options`, `Referrer-Policy`, startup validation.
- **DoS:** unbounded bodies, queries, recursion, and memory, and missing outbound timeouts.
- **LLM and agents:** prompt injection, over-privileged tools, model output reaching shell, SQL, HTML, or paths, cross-user leakage.
- **Mobile and extensions:** insecure storage, exported components, deep links, broad permissions.

### Tool Selection

- **Scope and inventory.** Inspect manifests, lockfiles, tracked configuration, and documented data flows.
- Use a stack-specific SBOM generator such as `cyclonedx-py` for Python component inventory where needed.
- Compare OpenAPI declarations with the app's registered routes.
- Review trust boundaries and ownership with the system context. [CycloneDX Python](https://github.com/CycloneDX/cyclonedx-python), [OpenAPI specification](https://spec.openapis.org/oas/latest.html).
- **Secrets and dependencies.** Use Gitleaks on the authorised staged, working-tree, or history scope.
- Use OSV-Scanner or the existing package manager audit for dependencies.
- Record advisory database freshness or snapshot when relevant.
- Confirm package versions and affected use against the manifest and code. [Gitleaks](https://github.com/gitleaks/gitleaks), [OSV-Scanner](https://google.github.io/osv-scanner/).
- Use Semgrep with a matching ruleset for static code checks.
- Use Trivy for container images and supported configurations.
- Use Checkov for supported IaC policies.
- Use zizmor for GitHub Actions security.
- Pin the scanner and rules or advisory inputs when comparing results. [Semgrep rules](https://docs.semgrep.dev/writing-rules/overview), [Trivy](https://trivy.dev/docs/latest/guide/), [Checkov](https://www.checkov.io/), [zizmor](https://docs.zizmor.sh/).

### Confirming Fixes

- **Confirm and repair.** Trace findings to configuration, actual callers, and the relevant control.
- Use CWE to label confirmed weaknesses where useful.
- Update affected packages through the project's package manager and inspect the lockfile diff.
- Review authorisation, tenant isolation, privacy, and business logic directly. [CWE](https://cwe.mitre.org/), [Git diff](https://git-scm.com/docs/git-diff).
- **Verify the defensive contract.** Test allowed and denied cases at the relevant boundary with controlled fixtures.
- Rerun the affected scanner and compare findings with the same inputs and settings.
- Record verified controls and gaps in the existing review or security docs. [pytest parametrisation](https://docs.pytest.org/en/stable/how-to/parametrize.html).

## Scanner Fixes

- Search scanner and CI fixes by symptom.

### `checkov`

- **`checkov: error: Invalid frameworks specified: docker_compose`**: checkov 3.3.30 has no Compose framework.
  - Drop it from `--framework`, and validate the Compose file with `docker compose config --quiet`.
  - Check: `checkov --framework dockerfile,github_actions --directory .` exits 0.
- **Checkov flags missing or root defaults in a Dockerfile.**
  - `CKV_DOCKER_2` checks `HEALTHCHECK`.
  - `CKV_DOCKER_3` checks user creation.
  - `CKV_DOCKER_8` checks whether the last `USER` is root.
  - Declare the required settings explicitly. A base image's default user does not count.
  - Add `USER <non-root user>` in the final stage and a `HEALTHCHECK` instruction.
  - Check: the dockerfile summary shows `Failed checks: 0`.
- **`ModuleNotFoundError: No module named 'checkov'` from `checkov.cmd` in a venv**: the `.cmd` launcher runs whichever `python` is first on PATH.
  - Call the venv interpreter: `<venv>\Scripts\python.exe -m checkov.main ...`. Check: the scan prints its results.

### `gitleaks`

- **gitleaks-action on a pull request returns HTTP 403 on `/repos/<owner>/<repo>/pulls/<n>/commits`.**
  - The response is `Resource not accessible by integration`.
  - The job's `GITHUB_TOKEN` needs `pull-requests: read`. Top-level `contents: read` does not grant it.
  - Add `pull-requests: read` to that job's `permissions`. Push runs do not need it.
  - Check: the gitleaks step passes on a `pull_request` run.

### `zizmor`

- **zizmor prints `(N suppressed)` with no `zizmor: ignore` comment in the workflows**: the default persona hides pedantic findings.
  - Run `zizmor --persona pedantic` to list them.
  - A `permissions` entry with no comment is flagged (`undocumented-permissions`). Put the reason on the same line.
  - Check: `zizmor --persona pedantic` reports no findings.

## Verification

- [ ] Record checked trust boundaries, evidence for confirmed findings, residual risks, and any scanner or review gaps.
- [ ] For an authorised fix, record the result at the affected boundary.
  - Where access or validation changes, check allowed and denied cases.
  - Rerun affected checks with comparable inputs.
