# End-to-End Testing

Read to add, audit, or complete tests, to find hidden bugs, or for step 7 of a whole-repository pass. A request for tests alone follows this file without restructuring the repository.

In a large app nobody can click through everything by hand, so bugs hide in the screens nobody opened. This workflow inventories every reachable interaction with tools, proves by measurement that a test exercises each one, and explores the combinations between them with generated input. Every combination of every interaction is not finite, so "complete" means three measured things: every control on every screen is used and its result asserted, every pair of options that interact is covered, and a seeded explorer finds nothing new.

## Hard Constraints

- Run only against a disposable environment with seeded, invented data, test-mode payments, and captured email. Use it instead of production, a shared staging database, or a copy of real personal data, which are never acceptable. If none exists, create a local one first.
- Replace only services outside the product (payments, email, third-party APIs), at the network edge. The product's own server and database run for real.
- A test that finds a bug stays red until the bug is fixed. Never loosen its assertion, skip it, retry it into passing, or let a healing tool do so.

## Process

### Map

1. **Critique the current tests**, or the app itself when it has none. Run the suite, then list screens, controls, and endpoints no test reaches, assertions that cannot fail, skipped and flaky tests, and over-mocked boundaries, in `.agent-local/output/<task>/critique.md`.
2. **Inventory** what exists from code, not memory, and commit it beside the tests as data the tests loop over:
   - Routes from the router or framework manifest, and endpoints from the OpenAPI schema or route table.
   - Roles, feature flags, locales, themes, and viewports that change behaviour.
   - States per screen: empty, one item, many items, loading, error, offline, no permission, expired session.

   Add a test that compares the list with the router, so a new route without tests fails CI. An app without a router compares it with the links a crawl finds. Check: that test fails when a route is removed from the list.

### Cover

For a web app, read [playwright-suite.md](playwright-suite.md) first: packages, the guard fixture, coverage gate, explorer, and CI job.

3. **Guard every test.** One shared fixture fails any test on an uncaught error, console error, failed request, 5xx response, or accessibility violation, so each click also checks the app's health.
4. **Visit** every route in every role. Assert the page's main content, or the refusal when the role may not see it.
5. **Exercise every control** and assert its visible result and its stored effect after a reload, never only that the click worked. For each form: valid input, each invalid field, boundary lengths, double submission, cancel, browser back, refresh half-way, and keyboard only. For each destructive action: cancel and confirm.
6. **Walk the journeys** that cross screens (sign up to first result, order to refund), including two users changing the same record.
7. **Combine.** Generate pairwise sets for options that interact (role, plan, filter, locale) with PICT or `allpairspy`, use property-based tests (`fast-check`, `hypothesis`) for rules over many inputs, and `schemathesis` for every API operation. Then run the seeded explorer for random sequences.

### Prove

8. **Measure.** UI coverage reaches 100 percent of recorded controls, or each exclusion is listed with its reason. Read code coverage for branches no test reached, and mutation-test the core rules (`stryker`, `mutmut`): a surviving mutant means an assertion is missing.
9. **Fix every bug found** at its root cause, each with the failing test that reproduces it, and search the code for the same mistake elsewhere. Repeat steps 5 to 9 until a full round and a fresh explorer seed find nothing.
   A flaky test is a bug too: run it alone with `--repeat-each=20`, read the trace of a failing run, and look for the race in the product first, then in the test. If the cause stays unknown, leave the test red and report it.

10. **Gate in CI.** Full suite and coverage gate on every pull request, sharded to stay under about 15 minutes. The explorer runs with a fixed seed on pull requests and a new seed on a schedule. Fail on `test.only` and on skipped tests. Keep traces of failures only, for a short time, because they hold page contents.

Other surfaces follow the same steps with their own driver: every subcommand and flag of a command-line tool, every operation of an API, Maestro or Appium for mobile, Playwright's Electron support for Electron.

## Examples

Bad (proves only that a click did not crash):

```ts
test("settings", async ({ page }) => {
	await page.goto("/settings");
	await page.locator(".btn").nth(2).click();
});
```

Good (user-facing locators, visible result, stored effect):

```ts
test("keeps the new display name after a reload", async ({ page }) => {
	await page.goto("/settings");
	await page.getByLabel("Display Name").fill("Asha Rao");
	await page.getByRole("button", { name: "Save Changes" }).click();
	await expect(page.getByRole("status")).toHaveText("Changes Saved.");
	await page.reload();
	await expect(page.getByLabel("Display Name")).toHaveValue("Asha Rao");
});
```

Good report (illustrative):

```text
Inventory: 38 routes, 4 roles, 61 endpoints. UI coverage 41% -> 100% (412 of 412 controls, 6 excluded, reasons in ui-coverage.config.ts).
Found and fixed 9 bugs, such as E2E-03: double submission created two orders (src/orders/create.ts:57), same flaw fixed in refunds.
Explorer: seeds 1 to 5, 4,000 actions, no findings. CI: 4 shards, 9 minutes. Not verified: card payments beyond the provider's test mode.
```

## Common Rationalisations

| Rationalisation                           | Reality                                                                  |
| ----------------------------------------- | ------------------------------------------------------------------------ |
| "The main flows are covered"              | Hidden bugs live in the other flows. Measure what no test touched.       |
| "90 percent line coverage is enough"      | Lines run without being checked, and unvisited screens count as nothing. |
| "Testing everything is impossible"        | Every control and pair is finite. The explorer samples the rest.         |
| "It only fails sometimes, so add a retry" | Flakiness is usually a race that users also hit. Find the cause.         |
| "Full coverage makes CI slow"             | Shard and cache. Dropping tests moves the cost to production.            |

## Red Flags

- A test with no assertion on an outcome, or a fixed `waitForTimeout`.
- A coverage figure quoted without the list of routes it was measured on.
- A skipped, retried, or loosened test beside an open bug.
- Real customer data, a production URL, or live keys in the test configuration.

## Verification

- [ ] Critique and inventory saved, and the inventory test fails when a route is missing.
- [ ] Guard fixture shown to fail on a planted error, then the plant removed.
- [ ] UI coverage report at 100 percent, or every exclusion listed with its reason.
- [ ] Pairwise, property-based, API schema, and explorer runs named with their seeds and results, or why one does not apply.
- [ ] No retries configured, and each flaky test traced to its cause or reported.
- [ ] Every bug found has a root cause, a fix, and a test that failed before it.
- [ ] CI job runs the gate on pull requests, and its run time is reported.
- [ ] Report says what is not covered, and no real data or live service was used.
