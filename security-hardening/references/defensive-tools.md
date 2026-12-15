# Defensive Review Tools

## Surface Checklist

- Select categories for the requested trust boundaries. The checklist covers the OWASP Top 10:2025 (including its Software Supply Chain Failures and Mishandling of Exceptional Conditions categories) and, for LLM features, the OWASP Top 10 for LLM Applications.
- Check for newer OWASP editions with `internet-research`.

### Application Controls

- **Secrets:** in code, config, tests, notebooks, images, CI, docs, and history. Never logged, returned, or bundled client-side.
- **Authentication:** Argon2id, scrypt, or bcrypt, brute-force limits, reset and email-change flows, session fixation, expiry, and revocation, cookie flags, JWT algorithm, expiry, audience, and issuer, OAuth `state`, PKCE, and redirect URIs, MFA where accounts hold value.
- **Authorisation:** server-side, deny by default. IDOR, function-level checks, tenant isolation, mass assignment, exposed admin or debug routes.
- **Injection:** SQL, NoSQL, raw ORM, OS command, `eval`, template, LDAP, XPath, GraphQL, CRLF, log, CSV formula.
- **Web client:** XSS and unsafe HTML sinks, CSP, CSRF, clickjacking, open redirects, `postMessage` origins, prototype pollution, SRI.
- **Server parsing:** SSRF (including metadata endpoints), XXE, unsafe deserialisation, ReDoS, zip slip, decompression bombs.
- **Files:** path traversal, upload type and size, storage outside web root, content type, symlinks.
- **API:** schema validation, excess data exposure, rate limits, pagination caps, GraphQL depth, CORS, webhook signatures and replay, idempotency.
- **Logic and concurrency:** races, TOCTOU, double spend, negative or overflowing values, skipped steps, trusted client prices or roles.
- **Crypto:** no custom crypto or MD5/SHA-1 for security, authenticated encryption, secure randomness, constant-time comparison, TLS verification on.
- **Errors and exceptional conditions:** no internals in responses, failures fail closed (an exception in an auth or validation path denies, never allows), resources released on error paths.
  - Security events logged and alerted on without secrets or PII, and PII minimised.

### Supply Chain and Runtime

- **Supply chain:** CVEs, typosquats, dependency confusion, lockfiles, install scripts, unpinned versions.
- **CI/CD:** `pull_request_target` misuse, script injection from event fields, secrets exposed to forks, broad `GITHUB_TOKEN`, unpinned actions.
- **Containers and infrastructure:** root users, unpinned images, secrets in layers, public buckets, open ports, broad IAM, unencrypted storage, privileged pods.
- **Config:** debug off in production, secure defaults, HSTS, CSP, `X-Content-Type-Options`, `Referrer-Policy`, startup validation.
- **DoS:** unbounded bodies, queries, recursion, and memory, and missing outbound timeouts.
- **LLM and agents:** prompt injection, over-privileged tools, model output reaching shell, SQL, HTML, or paths, cross-user leakage.
- **Mobile and extensions:** insecure storage, exported components, deep links, broad permissions.

## Tool Selection

- **Scope and inventory.** Inspect manifests, lockfiles, tracked configuration, and documented data flows. Use a stack-specific SBOM generator such as `cyclonedx-py` for Python component inventory where needed. Compare OpenAPI declarations with the app's registered routes. Review trust boundaries and ownership with the system context. [CycloneDX Python](https://github.com/CycloneDX/cyclonedx-python), [OpenAPI specification](https://spec.openapis.org/oas/latest.html).
- **Secrets and dependencies.** Use Gitleaks on the authorised staged, working-tree, or history scope. Use OSV-Scanner or the existing package manager audit for dependencies. Record advisory database freshness or snapshot when relevant. Confirm package versions and affected use against the manifest and code. [Gitleaks](https://github.com/gitleaks/gitleaks), [OSV-Scanner](https://google.github.io/osv-scanner/).
- **Code, infrastructure, and CI.** Use Semgrep with a matching ruleset for static code checks, Trivy for container image or supported configuration checks, Checkov for supported IaC policy, and zizmor for GitHub Actions security. Pin the scanner and rules or advisory inputs when comparing results. [Semgrep rules](https://docs.semgrep.dev/writing-rules/overview), [Trivy](https://trivy.dev/docs/latest/guide/), [Checkov](https://www.checkov.io/), [zizmor](https://docs.zizmor.sh/).

## Confirming Fixes

- **Confirm and repair.** Trace findings to configuration, actual callers, and the relevant control. Use CWE to label confirmed weaknesses where useful. Update affected packages through the project's package manager and inspect the lockfile diff. Review authorisation, tenant isolation, privacy, and business logic directly. [CWE](https://cwe.mitre.org/), [Git diff](https://git-scm.com/docs/git-diff).
- **Verify the defensive contract.** Use the existing test runner, such as parametrised pytest in Python, to assert allowed and denied cases at the relevant boundary with controlled fixtures. Rerun the affected scanner and compare findings with the same inputs and settings. Record verified controls and gaps in the existing review or security docs. [pytest parametrisation](https://docs.pytest.org/en/stable/how-to/parametrize.html).
