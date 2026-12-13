# Playwright Suite

Contents: Packages, Guard Fixture, Coverage Gate, Explorer, CI Job, Fixes.

Setup for a web app, run end to end on a small app with planted bugs. Last verified: 2026-12-13.

## Packages

```bash
npm install --save-dev @playwright/test @axe-core/playwright playwright-ui-coverage buttonmash
npx playwright install chromium
```

- `playwright-ui-coverage` (MIT) records which buttons, links, and inputs the tests use, and fails below a threshold. `buttonmash` (MIT) crawls the app and uses every control it finds with a seeded random order. Both are young, with one maintainer each: pin exact versions, commit the lockfile, and recheck maintenance with `internet-research` before adopting. Without them, record clicked elements in the guard fixture, and write the explorer as a Playwright test.
- `npx playwright init-agents --loop=claude` adds planner, generator, and healer agents. The planner helps draft flows. The healer may end with a skipped test when it believes the product is broken, so treat every skip as a bug report and review each assertion it changed.
- Playwright's own JavaScript and CSS coverage works only in Chromium.

## Guard Fixture

Every test imports `test` from this file instead of `@playwright/test`:

```ts
import AxeBuilder from "@axe-core/playwright";
import { expect, mergeTests, test as base } from "@playwright/test";
import { uiCoverage } from "playwright-ui-coverage";

const guarded = base.extend<{ expectedFailure: string; guard: void }>({
	// Text of the one failure a test causes on purpose, set with test.use().
	expectedFailure: ["", { option: true }],
	guard: [
		async ({ page, expectedFailure }, use) => {
			const failures: string[] = [];
			const report = (failure: string) => {
				if (expectedFailure && failure.includes(expectedFailure)) return;
				failures.push(failure);
			};
			page.on("pageerror", (error) => report(`Uncaught: ${error.message}`));
			page.on("console", (message) => {
				if (message.type() === "error") report(`Console: ${message.text()}`);
			});
			page.on("requestfailed", (request) => {
				const reason = request.failure()?.errorText ?? "";
				// The browser cancels open requests when the page navigates.
				if (reason !== "net::ERR_ABORTED")
					report(`Request Failed: ${request.url()} ${reason}`);
			});
			page.on("response", (response) => {
				if (response.status() >= 500)
					report(`HTTP ${response.status()}: ${response.url()}`);
			});
			await use();
			expect(failures, "The Page Reported Runtime Errors").toEqual([]);
			// API tests never open a page, and a blank page fails the accessibility rules.
			if (page.url() === "about:blank") return;
			const { violations } = await new AxeBuilder({ page }).analyze();
			expect(violations.map((violation) => violation.id)).toEqual([]);
		},
		{ auto: true },
	],
});

export const test = mergeTests(guarded, uiCoverage);
export { expect };
```

A test that causes an error on purpose (offline, a forced 500) names that error's text, and every other failure still counts:

```ts
test.describe("when the server fails", () => {
	test.use({ expectedFailure: "500" });
	// tests that force the failure and assert the message the user sees
});
```

Keep the option a string. An array value reached the fixture as `{}` in Playwright 1.66.0.

## Coverage Gate

The threshold lives in `ui-coverage.config.json`, where both the reporter and its command line read it:

```json
{ "threshold": 100 }
```

```ts
import { defineConfig } from "@playwright/test";

export default defineConfig({
	forbidOnly: true,
	retries: 0,
	reporter: [["list"], ["playwright-ui-coverage/reporter"]],
	use: { baseURL: "http://localhost:4173", trace: "retain-on-failure" },
	webServer: { command: "npm run start:test", url: "http://localhost:4173" },
});
```

- The report knows only the pages the tests opened, so a screen nobody visits is missing from it, not counted as zero. The route inventory test closes that gap.
- A run of some tests fails the gate, because it uses only some controls. While working on one test, add `--reporter=list`, which replaces the configured reporters and so switches the gate off. Never use it in CI.
- Controls used only by a failing test count as unused. Read coverage after the suite is green.
- Not recorded: hover-only controls, and elements with a click handler but no role or `tabindex`. Give them a role, which accessibility needs anyway.
- A navigation link to the current page is a control too. Cover it in one shared test.
- On an app far below 100 percent, use the reporter's baseline option so that only new gaps fail, and shrink the baseline to nothing.

## Explorer

```bash
npx buttonmash run http://localhost:4173 --seed ci --max-actions 800
npx buttonmash replay buttonmash-report/results.json
```

It fails on uncaught errors, 5xx responses, crashes, and blank screens, and skips destructive controls, so cover those in step 5. Read why it stopped: a budget that ran out with pages queued did not reach the whole app. Turn every finding into a named Playwright test, then fix it.

## CI Job

One job with a shard matrix, then one that merges the reports:

```yaml
e2e:
  runs-on: ubuntu-latest
  timeout-minutes: 20
  strategy:
    fail-fast: false
    matrix:
      shard: [1, 2, 3, 4]
  steps:
    # check out, set up Node.js, npm ci, install Chromium, seed the disposable database
    - run: npx playwright test --shard=${{ matrix.shard }}/4 --reporter=blob
    # upload blob-report as an artefact, kept for a few days
```

A shard sees only its own tests, so the threshold applies in the merge job, after it has downloaded every shard's report into `all-blob-reports`:

```bash
npx playwright merge-reports --config playwright.config.ts all-blob-reports
npx playwright-ui-coverage report
```

The second command is the gate. `merge-reports` prints `UI coverage below threshold` and still exits 0 (seen with Playwright 1.66.0 and playwright-ui-coverage 0.2.1), so a job with only the first command never fails.

## Fixes

- **`ConfigError: [playwright-ui-coverage] ... thresholds: unknown key`**: the option is `threshold` (a number, or `overall` and `views`). Check: the run prints `UI coverage:` with a percentage.
