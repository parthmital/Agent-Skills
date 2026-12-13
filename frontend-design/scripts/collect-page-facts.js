/**
 * Collect the Countable Facts of One Rendered Screen.
 *
 * Runs in the page: `await page.evaluate(source)` in Playwright, where source is this file's
 * text. Returns the strings a user can read, every visible control, the controls that repeat
 * an action, and elements that overflow, are clipped, or are too small to tap.
 */
(() => {
	const isVisible = (element) =>
		element.checkVisibility({
			opacityProperty: true,
			visibilityProperty: true,
		});
	const describe = (element) => {
		const id = element.id ? `#${element.id}` : "";
		const text = (element.innerText ?? "").trim().split("\n")[0].slice(0, 40);
		return `${element.tagName.toLowerCase()}${id} "${text}"`;
	};
	const nameOf = (element) =>
		(
			element.getAttribute("aria-label") ||
			element.innerText ||
			element.labels?.[0]?.innerText ||
			element.title ||
			""
		).trim();
	const elements = [...document.body.querySelectorAll("*")].filter(isVisible);

	const selector =
		"a[href], button, input, select, textarea, [role=button], [role=link]";
	const controls = elements.filter((element) => element.matches(selector));

	const attributes = ["placeholder", "aria-label", "alt", "title"];
	const strings = [
		document.title,
		...document.body.innerText.split("\n"),
		// Inline neighbours share one line of innerText, so add each control by itself.
		...controls.map(nameOf),
		...elements.flatMap((element) =>
			attributes.map((name) => element.getAttribute(name)),
		),
	]
		.map((text) => text?.trim())
		.filter(Boolean);

	const actions = controls.map((element) => ({
		name: nameOf(element),
		destination: element.href ?? null,
	}));
	const repeated = (key) => {
		const counts = new Map();
		for (const action of actions) {
			if (action[key])
				counts.set(action[key], (counts.get(action[key]) ?? 0) + 1);
		}
		return [...counts]
			.filter(([, count]) => count > 1)
			.map(([value, count]) => ({ value, count }));
	};

	const overflow = elements.filter((element) => {
		const { left, right } = element.getBoundingClientRect();
		return (
			right > document.documentElement.clientWidth + 1 || left + scrollX < -1
		);
	});
	const clipped = elements.filter((element) => {
		const { overflowX, overflowY } = getComputedStyle(element);
		const hides = (value) => value === "hidden" || value === "clip";
		return (
			(hides(overflowX) && element.scrollWidth > element.clientWidth + 1) ||
			(hides(overflowY) && element.scrollHeight > element.clientHeight + 1)
		);
	});
	// WCAG 2.2, 2.5.8: 24 by 24 CSS pixels. Links inside a sentence are exempt.
	const small = controls.filter((element) => {
		const { width, height } = element.getBoundingClientRect();
		const isInline =
			getComputedStyle(element).display === "inline" &&
			element.closest("p, li");
		return !isInline && (width < 24 || height < 24);
	});
	return {
		strings: [...new Set(strings)],
		actions,
		repeatedNames: repeated("name"),
		repeatedDestinations: repeated("destination"),
		overflow: overflow.map(describe),
		clipped: clipped.map(describe),
		smallTargets: small.map(describe),
	};
})();
