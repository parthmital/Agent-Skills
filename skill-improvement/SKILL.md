---
name: skill-improvement
description: Authors and maintains agent skills and AGENTS.md. Use when creating, revising, or reviewing agent instructions, including when a skill triggers on the wrong task, skips an important step, or duplicates guidance.
---

# Skill Improvement

## Skill Anatomy

- Use `name` and `description` in front matter.
- Match the name to the lowercase, hyphenated folder name.
- Describe the outcome in third person and name the requests or symptoms that should trigger the skill.
- Keep the description within 1,024 characters and put workflow steps in the body.
- Write an actionable workflow with observable completion criteria.
- Give the agent discretion when several approaches work.
- Specify commands, decision points, and required evidence where they protect an invariant or prevent a known failure.
- Add a warning beside a step when observed omissions have caused a meaningful failure.
- Name the symptom and the check or correction that resolves it.
- Keep `SKILL.md` under 12,000 characters.
- Link directly to `references/` at the step that needs the detail.
- Reuse an existing helper or bundle a tested script when repeated logic benefits from deterministic execution.
- Put harness-specific settings in the harness metadata.

## Process

1. Start from a real task, existing procedure, or observed failure.
   - Reuse prior evidence and define the expected decision or output before editing.
   - For routing changes, identify realistic prompts that should trigger the skill and similar prompts that belong to another workflow.
2. Choose one home for each instruction.
   - Keep project facts in project docs, cross-skill rules in AGENTS.md, and skill-specific rules in the owning skill or its references.
   - Use [references/environment-fixes.md](references/environment-fixes.md) for unowned tool or environment fixes.
3. Write the smallest workflow or correction that meets the expected outcome.
   - Replace conflicting rules, examples, prompts, and docs.
   - Give troubleshooting entries a searchable symptom, fix, and check.
4. Check the changed behaviour against the cases from step 1.
   - For routing tests, observe whether the harness loads the skill without naming it in the prompt.
   - For workflow tests, check the resulting actions or artefacts on a representative task.
   - When measuring improvement, compare against the previous version or no skill under the same conditions.
   - Record which checks ran and which remain unverified.
5. Run the structural checks and confirm installed links or copies match where affected.

## Skill Maintenance Tools

- **Find and edit the owner.** Use `rg` for trigger terms, rules, examples, and inbound references.
- Use `git diff --ignore-cr-at-eol` to review moved instructions, changed examples, and metadata.
- Decide ownership and review changed decisions against representative tasks. [ripgrep](https://github.com/BurntSushi/ripgrep), [Git diff](https://git-scm.com/docs/git-diff).
- **Validate structure and references.** Use Skillsaw for Agent Skills checks. Use `scripts/check_repo.py` where present for local rules and inspect affected [agent metadata](agents/openai.yaml) prompts. [Agent Skills specification](https://agentskills.io/specification), [Skillsaw rules](https://skillsaw.org/rules/).
- **Verify installation.** Use PowerShell `Get-Item` to inspect link targets on Windows.
- Use `git diff --no-index` or matching file checksums for copies, and the harness's discovery listing when discovery is affected. [Get-Item](https://learn.microsoft.com/en-us/powershell/module/microsoft.powershell.management/get-item), [Git diff](https://git-scm.com/docs/git-diff).

## Verification

- [ ] Representative cases cover the changed decisions. Verification records identify the available evidence and any untested behaviour.
- [ ] Changed skills follow Skill Anatomy and pass applicable structural checks.
- [ ] Affected references, docs, and [agent metadata](agents/openai.yaml) agree with the workflow. Affected installed links or copies resolve to the checked content.
