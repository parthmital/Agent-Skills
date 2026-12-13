# CSS Consistency

Read for the critique's CSS inventory (step 2), the token plan (step 4), and before finishing the build (step 5). Commands run on real CSS. Last verified: 2026-12-13.

## Inventory

[Project Wallace](https://www.projectwallace.com/) counts and lists every value in a stylesheet. Run its CLI on the built CSS the browser receives (Tailwind, Sass, and CSS-in-JS need a build first), and save the JSON as the baseline:

```bash
cat dist/assets/*.css | npx --yes wallace-cli@5.0.0 --json > .agent-local/output/<task>/css-before.json
```

- Without `--json` it prints a summary table. With it, `colors`, `font_sizes`, `font_families`, `line_heights`, `box_shadows`, `border_radiuses`, `z_indexes`, `durations`, and `atrules.media` each hold `total_unique` and the `unique` values with counts. `properties.custom` lists `defined`, `unused`, and `unknown` custom properties.
- Spacing has no group of its own: read `margin`, `padding`, and `gap` values from `declarations.unique`.
- **`wallace <file>` hangs with no output in an agent shell**: the CLI reads stdin to the end before anything else, even for `--help`. Pipe the CSS in, or add `</dev/null`. Check: it exits within seconds.

## Token Budgets

A small product needs a handful of each. Start from these ceilings, set lower ones when the design allows, and record a reason in `DESIGN.md` for any raise:

| Token                  | At most               | Token            | At most |
| ---------------------- | --------------------- | ---------------- | ------- |
| Colour roles per theme | 12, neutrals included | Corner radii     | 3       |
| Font families          | 2                     | Shadows          | 3       |
| Font sizes             | 6                     | Stacking levels  | 5       |
| Font weights           | 3                     | Motion durations | 3       |
| Line heights           | 3                     | Breakpoints      | 4       |
| Spacing steps          | 8                     | Button variants  | 4       |

Merge near-duplicates into the nearest token (`#fe0000` into `#ff0000`, 15px into 14px or 16px) instead of adding a token for each old value.

## Enforcement

Two stylelint plugins keep the result. Run the first config on source files and the second on the built CSS, both in the repository's check command. Set each number from the token plan. Colours in both themes count, so the ceiling is roles times themes.

```json
{
	"plugins": ["stylelint-declaration-strict-value"],
	"rules": {
		"scale-unlimited/declaration-strict-value": [
			[
				"/color$/",
				"font-size",
				"font-family",
				"/^margin/",
				"/^padding/",
				"gap",
				"border-radius",
				"box-shadow",
				"z-index"
			],
			{
				"ignoreValues": [
					"inherit",
					"transparent",
					"currentColor",
					"none",
					"auto",
					"0"
				]
			}
		]
	}
}
```

```json
{
	"plugins": ["@projectwallace/stylelint-plugin"],
	"rules": {
		"projectwallace/max-unique-colors": 24,
		"projectwallace/max-unique-font-sizes": 6,
		"projectwallace/max-unique-font-families": 2,
		"projectwallace/max-unique-line-heights": 3,
		"projectwallace/max-unique-border-radiuses": 3,
		"projectwallace/max-unique-box-shadows": 3,
		"projectwallace/max-unique-z-indexes": 5,
		"projectwallace/max-unique-durations": 3,
		"projectwallace/max-unique-media-queries": 4,
		"projectwallace/no-unused-custom-properties": true
	}
}
```

- The first fails on any raw value where a token belongs. The second fails when the number of unique values grows.
- Utility-class frameworks: restrict the theme to the tokens, and fail the check on arbitrary values (a search for `-\[` in class names).
- Duplicated component code: `npx --yes jscpd` (see `production-architecture`). Unused components: `npx --yes knip`.

Finish by running the inventory again and reporting each count before and after.
