---
name: security-hardening
description: Reviews and hardens a defined security surface. Use for threat modelling, defensive code or configuration review, vulnerability or secret scans, dependency audits, OWASP checks, or fixes to security controls.
---

# Security Hardening

## Process

1. Scope the review to the requested components, risks, and trust boundaries. Include shared controls that influence them.
2. Reuse applicable scanner results and threat models. For coverage gaps, match the [surface checklist](references/defensive-tools.md#surface-checklist) to the scope and select [defensive checks](references/defensive-tools.md#tool-selection). Open [references/scanner-fixes.md](references/scanner-fixes.md) when tool output or CI failures interfere with verification.
3. Confirm findings against code and controls. Review relevant logic and authorisation manually. Record location, impact, severity, and CWE where useful.
4. Fix authorised findings by severity. Test the defensive contract at the affected boundary and report behaviour changes.
5. Recheck the finding and affected controls. Update security docs only when scope or an existing claim changes.

## Fix Rules

- Fix once, centrally (validator, auth guard, query layer, encoder), not per call site.
- Prefer framework protections. Allowlist input at boundaries, encode output by context, grant least privilege.
- A committed secret is compromised: move it to config and tell the user to rotate it.
- Upgrade dependencies via the package manager after checking changelogs. Otherwise mitigate or replace and record why.
- Never silence scanners or weaken security assertions to hide a vulnerability.
- When a fix intentionally changes response codes or rejection paths, update affected tests to assert the new secure contract, and name the rule and reason inline on any justified suppression.

## Verification

- [ ] Record checked trust boundaries, evidence for confirmed findings, residual risks, and any scanner or review gaps.
- [ ] For an authorised fix, record the result at the affected boundary. Where access or validation changes, check allowed and denied cases. Rerun affected checks with comparable inputs.
