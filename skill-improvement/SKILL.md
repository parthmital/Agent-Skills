---
name: skill-improvement
description: Creates, edits, merges, reviews, or trims skills and AGENTS.md. Use after hard or repeated failures, workflow corrections, scope creep, or duplicated work. Records a verified fix in the smallest instruction surface that needs it.
---

# Skill Improvement

## Skill Anatomy

- Use `name` and `description` in front matter. Describe triggers and outcome in third person, within 1,024 characters.
- Keep a concise Process and Verification. Add an example or reference only where it resolves ambiguity.
- Make each step conditional when its need depends on task scope. Give each rule one owner and reuse prior evidence.
- Keep `SKILL.md` under 12,000 characters and put conditional detail in linked `references/`.

## Process

1. Find the instruction or missing boundary responsible for the problem. Reuse prior investigation.
2. Generalise a verified correction. Keep project facts in project docs, cross-skill rules in AGENTS.md, and skill-specific rules in the owning skill or its references. Use [references/environment-fixes.md](references/environment-fixes.md) for unowned tool or environment fixes.
3. Replace the old rule, including conflicting examples, prompts, and docs. Use searchable symptom, fix, and check for troubleshooting entries. Avoid adding a second version of the same rule.
4. Check the changed decisions against representative scenarios. Research existing practice or run a fresh trial only when it resolves a material uncertainty.
5. Run applicable repository checks and confirm installed links or copies match where affected.

## Skill Maintenance Tools

- **Find and edit the owner.** Use `rg` for trigger terms, rules, examples, and inbound references. Use `git diff --ignore-cr-at-eol` to review moved instructions, changed examples, and metadata. Decide ownership and review changed decisions against representative tasks. [ripgrep](https://github.com/BurntSushi/ripgrep), [Git diff](https://git-scm.com/docs/git-diff).
- **Validate structure and references.** Use Skillsaw for Agent Skills checks. Use `scripts/check_repo.py` where present for local rules and inspect affected [agent metadata](agents/openai.yaml) prompts. Use the existing real task check when a tool command or workflow behaviour changes. [Agent Skills specification](https://agentskills.io/specification), [Skillsaw rules](https://skillsaw.org/rules/).
- **Verify installation.** Use PowerShell `Get-Item` to inspect link targets on Windows. Use `git diff --no-index` or matching file checksums for copies, and the harness's discovery listing when discovery is affected. [Get-Item](https://learn.microsoft.com/en-us/powershell/module/microsoft.powershell.management/get-item), [Git diff](https://git-scm.com/docs/git-diff).

## Verification

- [ ] Fix verified before it was recorded, and skills searched first so an existing entry was corrected rather than duplicated.
- [ ] Entry sits in the cheapest location loaded when the problem recurs, in the entry format.
- [ ] Changed skills follow Skill Anatomy and the budgets, and `scripts/check_repo.py` passes where it exists.
- [ ] Affected docs and [agent metadata](agents/openai.yaml) agree with the workflow.
- [ ] Installed skills match the source repository.
