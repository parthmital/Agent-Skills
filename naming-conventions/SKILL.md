---
name: naming-conventions
description: Defines and applies descriptive repository names using language and project conventions. Use when establishing or enforcing a naming standard, adding a kind of identifier without precedent, or renaming files, modules, symbols, config keys, database objects, branches, or tests.
---

# Naming Conventions

## When to Use

- Setting conventions for a new repository, or auditing and unifying an existing one.
- Adding a kind of file, module, or identifier with no precedent in the repository.
- Any rename. Restructuring itself belongs to `production-architecture`, which uses this skill for the names.
- Not for prose style or Markdown headings of other repositories unless asked.

## Precedence

- Use the first applicable source below.

1. Follow external contracts.
   - Required framework and tool names include `page.tsx`, `Dockerfile`, `SKILL.md`, `__init__.py`, and `pyproject.toml`.
   - External contracts also include published APIs, URLs, production database objects, and environment variables other systems read.
   - Keep them. Get approval and retain a compatibility path if requested.
2. Follow repository conventions and configured linters. Resolve conflicts using the project guide and affected contracts.
3. Where the project is silent, follow the language's official style.
   - Use Python PEP 8 and Ruff `N` rules, Effective Go, and Rust RFC 430 as applicable.
   - Use Java and Kotlin conventions or the established TypeScript `@typescript-eslint/naming-convention` rule.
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

1. Find conventions for the affected kinds in linter config, tracked paths, and nearby identifiers.
   - Count patterns when an audit needs to resolve inconsistent usage.
2. Choose names by [Precedence](#precedence).
   - When establishing standards, record affected name kinds in the project's `AGENTS.md` under `Conventions`.
   - Give reasons for exceptions. Follow the `project-docs` format.
3. For requested enforcement, use the repository's existing linter when one supports the language.
   - Use ls-lint for paths. [ls-lint](https://ls-lint.org/2.3/getting-started/introduction.html).
   - Use Ruff `N` rules for Python. [Ruff](https://docs.astral.sh/ruff/rules/#pep8-naming-n).
   - Use `@typescript-eslint/naming-convention` for TypeScript. [typescript-eslint](https://typescript-eslint.io/rules/naming-convention/).
   - Use a configured naming rule in `golangci-lint` for Go. [golangci-lint linters](https://golangci-lint.run/docs/linters/).
   - Use Stylelint `selector-class-pattern` for CSS. [Stylelint rule](https://stylelint.io/user-guide/rules/selector-class-pattern/).
   - Add each to the repository's check command and CI.
4. Rename only what breaks a convention or a semantic rule.
   - Use `git mv` for tracked files.
   - Use TypeScript language service or clangd for symbol renames.
   - Use jscodeshift for repeated JS or TS AST edits where appropriate.
   - Use `git grep` to check imports, config, scripts, CI, docs, links, and tests.
   - Review public names and responsibility manually. [Git command reference](https://git-scm.com/docs/git), [VS Code TypeScript refactoring](https://code.visualstudio.com/docs/languages/typescript#_refactoring), [clangd rename](https://clangd.llvm.org/features#rename), [jscodeshift](https://github.com/facebook/jscodeshift).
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

- [ ] For a new or revised standard, verify the documented rules against representative names and any configured enforcement.
- [ ] For a rename, search for the old names, account for intentional compatibility references, and run the affected build or tests.
- [ ] Record every approved contract change and naming exception with its reason.
