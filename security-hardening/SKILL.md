---
name: security-hardening
description: Audits and hardens the requested security surface. Use for security reviews, vulnerability or secret scans, dependency audits, threat models, OWASP checks, and defensive fixes across code, infrastructure, CI, history, or LLM features.
---

# Security Hardening

## Process

1. Scope the review to the requested components, risks, and trust boundaries. Include shared controls that influence them.
2. Reuse applicable scanner results and threat models. For uncovered categories, use fitting tools: gitleaks for secrets, OSV or a native dependency audit, Semgrep for code, and Trivy, Checkov, or zizmor for infrastructure and CI. See [references/scanner-fixes.md](references/scanner-fixes.md).
3. Confirm findings against code and controls. Review relevant logic and authorisation manually. Record location, impact, severity, and CWE where useful.
4. Fix authorised findings by severity. Test the defensive contract at the affected boundary and report behaviour changes.
5. Recheck the finding and affected controls. Update security docs only when scope or an existing claim changes.

## Checklist

- Select relevant categories. The list covers the OWASP Top 10:2025 (including its Software Supply Chain Failures and Mishandling of Exceptional Conditions categories) and, for LLM features, the OWASP Top 10 for LLM Applications.
- Check for newer OWASP editions with `internet-research`.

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
- **Supply chain:** CVEs, typosquats, dependency confusion, lockfiles, install scripts, unpinned versions.
- **CI/CD:** `pull_request_target` misuse, script injection from event fields, secrets exposed to forks, broad `GITHUB_TOKEN`, unpinned actions.
- **Containers and infrastructure:** root users, unpinned images, secrets in layers, public buckets, open ports, broad IAM, unencrypted storage, privileged pods.
- **Config:** debug off in production, secure defaults, HSTS, CSP, `X-Content-Type-Options`, `Referrer-Policy`, startup validation.
- **DoS:** unbounded bodies, queries, recursion, and memory, and missing outbound timeouts.
- **LLM and agents:** prompt injection, over-privileged tools, model output reaching shell, SQL, HTML, or paths, cross-user leakage.
- **Mobile and extensions:** insecure storage, exported components, deep links, broad permissions.

## Fix Rules

- Fix once, centrally (validator, auth guard, query layer, encoder), not per call site.
- Prefer framework protections. Allowlist input at boundaries, encode output by context, grant least privilege.
- A committed secret is compromised: move it to config and tell the user to rotate it.
- Upgrade dependencies via the package manager after checking changelogs. Otherwise mitigate or replace and record why.
- Never silence scanners or weaken security assertions to hide a vulnerability.
- When a fix intentionally changes response codes or rejection paths, update affected tests to assert the new secure contract, and name the rule and reason inline on any justified suppression.

## Verification

- [ ] Requested surface reviewed. Record confirmed findings, defensive checks, and residual risks.
- [ ] Authorised fixes verified. Report uncovered checks and actions requiring the user's approval.
