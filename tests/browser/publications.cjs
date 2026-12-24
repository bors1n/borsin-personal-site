// Use a disposable database and a staff account with publication permissions.
const assert = require("node:assert/strict");
const { chromium } = require(process.env.PLAYWRIGHT_MODULE || "playwright");
const baseUrl = process.env.PLAYWRIGHT_BASE_URL || "http://127.0.0.1:8000";
const username = process.env.PLAYWRIGHT_ADMIN_USERNAME;
const password = process.env.PLAYWRIGHT_ADMIN_PASSWORD;

async function checkPublishing() {
    assert.ok(username && password, "Set credentials for the disposable admin");
    assert.ok(["127.0.0.1", "localhost"].includes(new URL(baseUrl).hostname));
    const browser = await chromium.launch({ channel: process.env.PLAYWRIGHT_CHANNEL });
    try {
        const editor = await browser.newPage();
        const guest = await browser.newPage({ viewport: { width: 390, height: 900 } });
        const slug = "browser-lifecycle";
        const publicUrl = "/notes/" + slug + "/";
        await editor.goto(baseUrl + "/admin/publications/publication/add/");
        await editor.locator("#id_username").fill(username);
        await editor.locator("#id_password").fill(password);
        await editor.locator("#login-form input[type=submit]").click();
        await editor.locator("#id_title").fill("Проверка публикации");
        await editor.locator("#id_slug").fill(slug);
        await editor.locator("#id_description").fill("Тестовая публикация");
        await editor.locator("#id_content").fill("**Точное** слово: ёж.");
        await editor.locator("#markdown-result strong").waitFor();
        await editor.locator("[name=_continue]").click();

        assert.equal((await guest.goto(baseUrl + publicUrl)).status(), 404);
        const image = await editor.evaluate(() => {
            const canvas = document.createElement("canvas");
            canvas.width = canvas.height = 32;
            return canvas.toDataURL("image/png").split(",")[1];
        });
        await editor.locator("#publication-image-alt").fill("Обложка теста");
        await editor.locator("#publication-image-cover").check();
        await editor.locator("#publication-image-file").setInputFiles({
            name: "test-cover.png",
            mimeType: "image/png",
            buffer: Buffer.from(image, "base64"),
        });
        await editor.getByText("Обложка обновлена.", { exact: true }).waitFor();
        const editUrl = editor.url();
        await editor.getByRole("link", { name: "Предпросмотр", exact: true }).click();
        const coverUrl = await editor.getByAltText("Обложка теста").getAttribute("src");
        assert.equal((await guest.request.get(baseUrl + coverUrl)).status(), 404);

        await editor.goto(editUrl);
        await editor.locator("#id_status").selectOption("published");
        await editor.locator("[name=_continue]").click();
        await guest.goto(baseUrl + "/search/?q=" + encodeURIComponent("ЁЖ"));
        await guest.locator('.publication-card[href="' + publicUrl + '"]').click();
        await guest.getByRole("heading", { name: "Проверка публикации" }).waitFor();
        assert.equal((await guest.request.get(baseUrl + coverUrl)).status(), 200);
        await guest.context().grantPermissions(["clipboard-read", "clipboard-write"]);
        await guest.getByRole("button", { name: "Поделиться" }).click();
        await guest.waitForFunction(
            () => document.querySelector(".share-status").textContent === "Ссылка скопирована"
                || !document.querySelector(".share-panel").hidden,
        );
        const shared = await guest.evaluate(async () =>
            document.querySelector(".share-panel").hidden
                ? navigator.clipboard.readText()
                : document.querySelector("#share-url").value,
        );
        assert.equal(shared, baseUrl + publicUrl);
        await guest.goBack();
        await guest.locator('.publication-card[href="' + publicUrl + '"]').waitFor();

        for (const width of [320, 390, 720, 721, 1000, 1001, 1440]) {
            await guest.setViewportSize({ width, height: 900 });
            await guest.goto(baseUrl + "/");
            const card = guest.locator('.publication-card[href="' + publicUrl + '"]');
            await card.waitFor();
            const bounds = await card.evaluate(element => {
                const main = document.querySelector(".site-main");
                return {
                    left: element.getBoundingClientRect().left,
                    right: element.getBoundingClientRect().right,
                    mainLeft: main.getBoundingClientRect().left,
                    mainRight: main.getBoundingClientRect().right,
                    overflow: main.scrollWidth > main.clientWidth,
                };
            });
            assert.equal(bounds.overflow, false, "published home overflow at " + width);
            assert.ok(bounds.left >= bounds.mainLeft && bounds.right <= bounds.mainRight);
        }

        for (const width of [390, 1440]) {
            await guest.setViewportSize({ width, height: 360 });
            await guest.goto(baseUrl + "/");
            const card = guest.locator('.publication-card[href="' + publicUrl + '"]');
            await card.scrollIntoViewIfNeeded();
            const expected = await guest.locator(".site-main").evaluate(main => main.scrollTop);
            assert.ok(expected > 0, "test requires scrollable home at " + width);
            await card.click();
            await guest.getByRole("heading", { name: "Проверка публикации" }).waitFor();
            await guest.goBack();
            await guest.waitForFunction(
                scrollTop => document.querySelector(".site-main").scrollTop === scrollTop,
                expected,
            );
        }

        await editor.locator("#id_status").selectOption("draft");
        await editor.locator("[name=_continue]").click();
        assert.equal((await guest.request.get(baseUrl + publicUrl)).status(), 404);
        assert.equal((await guest.request.get(baseUrl + coverUrl)).status(), 404);
        console.log("Admin publish and withdraw, cover privacy, mobile search and history OK");
    } finally {
        await browser.close();
    }
}

checkPublishing().catch((error) => {
    console.error(error);
    process.exitCode = 1;
});
