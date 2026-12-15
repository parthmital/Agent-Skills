---
name: naming-conventions
description: Sets, applies, and enforces one consistent, descriptive naming standard across a repository for directories, files, modules, types, functions, variables, constants, config keys, environment variables, database objects, branches, and tests, following each language's official style. Use when starting a project, adding a new kind of file or module, renaming anything, auditing or unifying names, or when the user mentions naming, casing, inconsistent or unclear names, or naming conventions.
---

# Naming Conventions

## When to Use

- Setting conventions for a new repository, or auditing and unifying an existing one.
- Adding a kind of file, module, or identifier with no precedent in the repository.
- Any rename. Restructuring itself belongs to `production-architecture`, which uses this skill for the names.
- Not for prose style or Markdown headings of other repositories unless asked.

## Precedence

- Use the first applicable source below.

1. External contracts: names a framework or tool requires (`page.tsx`, `Dockerfile`, `SKILL.md`, `__init__.py`, `pyproject.toml`), published APIs, URLs, database objects in production, and environment variables other systems read.
   - Keep them. Get approval and retain a compatibility path if requested.
2. The language's official style and its linter: PEP 8 (ruff `N` rules), Effective Go, Rust RFC 430, the Java and Kotlin conventions, and the established TypeScript style (`@typescript-eslint/naming-convention`).
3. The repository's recorded conventions in the `Conventions` section of its `AGENTS.md`.
4. The defaults below.

## Defaults

- **Directories**. Kebab-case (`payment-service/`).
- **Docs, assets, and other non-code files**. Kebab-case, root docs UPPERCASE (`deploy-guide.md`, `ARCHITECTURE.md`).
- **Python modules, scripts, tests**. Snake_case, single-purpose scripts start with a verb, tests `test_<module>.py` (`parse_invoice.py`).
- **JavaScript and TypeScript files**. Kebab-case, PascalCase component files only where the framework or repo does this (`date-format.ts`, `UserCard.tsx`).
- **Go packages and files**. Short lowercase package, snake_case file (`invoice/invoice_parser.go`).
- **Classes, types, interfaces, enums**. PascalCase noun (`InvoiceParser`).
- **Functions and methods**. The language's case, verb phrase (`parse_invoice`, `fetchUser`).
- **Variables and parameters**. The language's case, noun phrase (`retry_count`, `activeUsers`).
- **Booleans**. `is`, `has`, `can`, or `should` prefix, stated positively (`is_enabled`, `hasAccess`).
- **Constants and environment variables**. UPPER_SNAKE_CASE, environment variables carry an app prefix (`MAX_RETRIES`, `BILLING_API_URL`).
- **JSON, YAML, and config keys**. The format's or API's existing convention, one per file (`camelCase` in a JSON API).
- **Database tables and columns**. Snake_case, table plurality as the repository already uses (`order_items.created_at`).
- **CSS classes, CLI flags, URL paths**. Kebab-case, or the repository's CSS methodology (`card-header`, `--dry-run`, `/user-files`).
- **Git branches**. `<type>/<kebab-summary>` (`fix/login-timeout`).
- **Test names**. The behaviour under test (`test_rejects_expired_token`).

## Semantic Rules

- Name by responsibility, what it is or does, never by where it lives or when it was written.
- Banned in durable names: `utils`, `helpers`, `common`, `misc`, `stuff`, `data2`, `new`, `old`, `v2`, `final`, `temp`, `tmp`.
- Full words over abbreviations, except universal ones (`id`, `url`, `http`, `db`, `config`). Acronym casing follows the language (`HttpClient` in TypeScript, `userID` in Go).
- Units and formats in the name when the type does not carry them: `timeout_seconds`, `price_cents`, `created_at_utc`.
- Plural for collections, singular for items, `<value>_by_<key>` for maps: `users`, `user`, `user_by_id`.
- One term per concept across code, files, docs, and UI: pick `customer` or `client`, `fetch` or `load`, and never mix them.
- Visible side effects: a function that writes is not called `get_*`.
- Length matches scope: a loop index may be `i`, a module-level name is fully descriptive.
- No type prefixes (`strName`), negated booleans (`is_not_ready`), or names that differ only in case or a number.

## Process

1. Detect: list each kind's current conventions with counts from `git ls-files`, linter config, and a sample of identifiers.
   - The majority that agrees with the language style is the candidate.
2. Decide in-scope kinds by Precedence.
   - Record only the kinds that occur, as a compact table in the target repository's `AGENTS.md` `Conventions` section (format owned by `project-docs`), with every exception and its reason.
3. For requested enforcement, use the repository's existing linter when one supports the language. Use ls-lint for paths, Ruff `N` rules for Python identifiers, `@typescript-eslint/naming-convention` for TypeScript identifiers, `golangci-lint` with a configured naming rule for Go, or Stylelint `selector-class-pattern` for CSS classes. [ls-lint](https://ls-lint.org/2.3/getting-started/introduction.html), [Ruff](https://docs.astral.sh/ruff/rules/#pep8-naming-n), [typescript-eslint](https://typescript-eslint.io/rules/naming-convention/), [golangci-lint linters](https://golangci-lint.run/docs/linters/), [Stylelint rule](https://stylelint.io/user-guide/rules/selector-class-pattern/).
   - Add each to the repository's check command and CI.
4. Rename only what breaks a convention or a semantic rule. Use `git mv` for tracked files, the TypeScript language service or clangd for symbol renames, and jscodeshift for repeated JS/TS AST edits where appropriate. Use `git grep` to check imports, config, scripts, CI, docs, links, and tests. Review public names and responsibility manually. [Git command reference](https://git-scm.com/docs/git), [VS Code TypeScript refactoring](https://code.visualstudio.com/docs/languages/typescript#_refactoring), [clangd rename](https://clangd.llvm.org/features#rename), [jscodeshift](https://github.com/facebook/jscodeshift).
   - For a case-only rename on Windows or macOS, go through a temporary name (`git mv a.py tmp.py`, then `git mv tmp.py A.py`).

## Examples

- Bad `utils/helpers.ts`. Good `date-format.ts`. Names the responsibility.
- Bad `data2`, `tmp_list`. Good `unpaid_invoices`. Says what it holds.
- Bad `process()`. Good `send_reminder_emails()`. Verb plus object.
- Bad `flag`, `archived_status`. Good `is_archived`. Reads as a yes or no.
- Bad `timeout = 30`. Good `timeout_seconds = 30`. Unit in the name.
- Bad `getUser()` that inserts a row. Good `findOrCreateUser()`. Side effect visible.
- Bad `UserService`, `user_srv`, `usersMgr` together. Good `UserService` everywhere. One pattern per kind.
- Bad `Final_Report-v2.md`. Good `quarterly-sales-summary.md`. kebab-case, content named.

## Verification

- [ ] Conventions recorded once in the target repository's `AGENTS.md` and matching the code.
- [ ] Every enforceable convention has a configured linter, and it passes.
- [ ] `git grep -n <old-name>` shows no stale reference for any renamed item, and tests and build pass.
- [ ] Contract names unchanged unless approved, and each exception recorded with its reason.
