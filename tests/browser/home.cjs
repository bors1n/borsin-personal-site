// Run against the local Django server with DJANGO_DEMO_CONTENT=1.
const assert = require("node:assert/strict");
const { chromium } = require(process.env.PLAYWRIGHT_MODULE || "playwright");
const baseUrl = process.env.PLAYWRIGHT_BASE_URL || "http://127.0.0.1:8000";

async function checkHome() {
    const browser = await chromium.launch({ channel: process.env.PLAYWRIGHT_CHANNEL });
    try {
        const page = await browser.newPage({ reducedMotion: "reduce" });
        for (const width of [320, 390, 720, 721, 1000, 1001, 1440]) {
            await page.setViewportSize({ width, height: 900 });
            await page.goto(baseUrl);
            await page.getByRole("heading", { name: /Александр Борсин/ }).waitFor();
            const sizes = await page.evaluate(() => {
                const grid = document.querySelector(".home-grid");
                const main = document.querySelector(".site-main");
                return {
                    columns: getComputedStyle(grid).gridTemplateColumns.split(" ").length,
                    fits: main.scrollWidth === main.clientWidth,
                    cardCount: grid.querySelectorAll(".demo-card").length,
                };
            });
            assert.equal(sizes.columns, width <= 720 ? 2 : 4, `grid at ${width}px`);
            assert.equal(sizes.fits, true, `page fits at ${width}px`);
            assert.equal(sizes.cardCount, 6);
            const menu = page.getByRole("button", { name: "Разделы" });
            const navigation = page.getByRole("navigation", { name: "Разделы" });
            if (width <= 720) {
                assert.equal(await navigation.isVisible(), false);
                await menu.focus();
                await page.keyboard.press("Enter");
                assert.equal(await menu.getAttribute("aria-expanded"), "true");
                assert.equal(await navigation.getByRole("link").count(), 3);
                await page.keyboard.press("Escape");
                assert.equal(await menu.getAttribute("aria-expanded"), "false");
                assert.equal(await menu.evaluate((el) => el === document.activeElement), true);
            } else {
                assert.equal(await navigation.isVisible(), true);
            }
            const transition = await page.locator("a.card").first().count()
                ? await page.locator("a.card").first().evaluate((el) => getComputedStyle(el).transitionDuration)
                : await page.locator(".demo-card").first().evaluate((el) => getComputedStyle(el).transitionDuration);
            assert.equal(transition, "0s");
            console.log(`Home layout and navigation OK at ${width}px`);
        }
    } finally {
        await browser.close();
    }
}

checkHome().catch((error) => {
    console.error(error);
    process.exitCode = 1;
});
