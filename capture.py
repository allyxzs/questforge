"""Capturas do QuestForge para o README (estados reais)."""
import asyncio
import functools
import hashlib
import http.server
import threading
from pathlib import Path

from PIL import Image
from playwright.async_api import async_playwright

ROOT = Path("/home/hatch/workspace/questforge")
OUT = ROOT / "capturas"
CHROME = "/home/hatch/workspace/mazora-run/chrome-headless-shell-linux64/chrome-headless-shell"
PORT = 8337


def serve():
    handler = functools.partial(http.server.SimpleHTTPRequestHandler, directory=str(ROOT))
    httpd = http.server.ThreadingHTTPServer(("127.0.0.1", PORT), handler)
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    return httpd


async def main():
    serve()
    errors = []
    async with async_playwright() as p:
        browser = await p.chromium.launch(executable_path=CHROME, args=["--no-sandbox"])
        ctx = await browser.new_context(viewport={"width": 1600, "height": 1000})
        page = await ctx.new_page()
        page.on("console", lambda m: errors.append(m.text) if m.type == "error" and "Failed to load resource" not in m.text else None)
        page.on("pageerror", lambda e: errors.append(str(e)))
        await page.goto(f"http://127.0.0.1:{PORT}/index.html", wait_until="networkidle")
        await page.wait_for_timeout(500)

        # Frame 1: editor inicial
        await page.evaluate("window.scrollTo(0,0)")
        await page.screenshot(path=str(OUT / "gif-editor.png"), full_page=True)
        await page.screenshot(path=str(OUT / "print-editor.png"), full_page=True)

        # Frame 2: modo Jogar — q1 selecionada com progresso 3/5
        await page.locator("#btnPlayTop").click()
        await page.wait_for_timeout(300)
        await page.locator('.playquest[data-id="q1"]').click()
        await page.wait_for_timeout(200)
        for _ in range(3):
            await page.locator("#btnPlus1").click()
            await page.wait_for_timeout(150)
        await page.evaluate("window.scrollTo(0,0)")
        await page.screenshot(path=str(OUT / "gif-jogar.png"), full_page=True)
        await page.screenshot(path=str(OUT / "print-jogar.png"), full_page=True)

        # Frame 3: cadeia de quests (editor)
        await page.locator("#btnBackEditor").click()
        await page.wait_for_timeout(300)
        await page.locator("#chainCard").scroll_into_view_if_needed()
        await page.wait_for_timeout(200)
        await page.locator("#chainCard").screenshot(path=str(OUT / "gif-cadeia.png"))

        # Frame 4: biblioteca com um conjunto salvo
        await page.locator("#libName").fill("A Semente de Elarien")
        await page.locator("#btnSaveLib").click()
        await page.wait_for_timeout(300)
        await page.locator("#libCard").scroll_into_view_if_needed()
        await page.wait_for_timeout(200)
        await page.locator("#libCard").screenshot(path=str(OUT / "gif-biblioteca.png"))

        # GIF com os 4 frames distintos
        names = ["gif-editor.png", "gif-jogar.png", "gif-cadeia.png", "gif-biblioteca.png"]
        frames = []
        hashes = []
        for name in names:
            path = OUT / name
            img = Image.open(path).convert("RGB")
            img.thumbnail((800, 500))
            frames.append(img)
            hashes.append(hashlib.md5(path.read_bytes()).hexdigest())
        frames[0].save(OUT / "demo.gif", save_all=True, append_images=frames[1:],
                        duration=1400, loop=0, optimize=True)
        print("demo.gif", (OUT / "demo.gif").stat().st_size, "bytes; frames distintos:", len(set(hashes)))
        for name in names + ["print-editor.png", "print-jogar.png", "demo.gif"]:
            print(name, (OUT / name).stat().st_size, "bytes")
        print("erros de JS:", errors if errors else "0")


if __name__ == "__main__":
    asyncio.run(main())
