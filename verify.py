"""Verificação headless do QuestForge: editor, cadeia, simulação, JSON, biblioteca."""
import asyncio
import functools
import http.server
import json
import threading
from pathlib import Path

from playwright.async_api import async_playwright

ROOT = Path("/home/hatch/workspace/questforge")
CHROME = "/home/hatch/workspace/mazora-run/chrome-headless-shell-linux64/chrome-headless-shell"
PORT = 8336
URL = f"http://127.0.0.1:{PORT}/index.html"

CHECKS = []


def check(name, ok, detail=""):
    CHECKS.append((name, ok, detail))
    print(("PASS " if ok else "FAIL ") + name + (f" — {detail}" if detail else ""))


def serve():
    handler = functools.partial(http.server.SimpleHTTPRequestHandler, directory=str(ROOT))
    httpd = http.server.ThreadingHTTPServer(("127.0.0.1", PORT), handler)
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    return httpd


async def state(page):
    return await page.evaluate("() => window.QF.getState()")


async def main():
    serve()
    errors = []
    async with async_playwright() as pw:
        browser = await pw.chromium.launch(executable_path=CHROME, args=["--no-sandbox"])
        page = await browser.new_page(viewport={"width": 1600, "height": 1000})
        page.on("console", lambda m: errors.append(m.text) if m.type == "error" and "Failed to load resource" not in m.text else None)
        page.on("pageerror", lambda e: errors.append(str(e)))
        page.on("dialog", lambda d: asyncio.ensure_future(d.accept("Conjunto Teste")))
        await page.goto(URL)
        await page.wait_for_timeout(600)

        # 1. conjunto de exemplo abre com 3 quests encadeadas
        st = await state(page)
        check("conjunto de exemplo com 3 quests", st["questCount"] == 3 and st["name"] == "A Semente de Elarien",
              f"{st['questCount']} quests, nome={st['name']}")
        check("cadeia do exemplo: q1 disponível, q2 e q3 bloqueadas",
              st["quests"][0]["status"] == "disponivel" and st["quests"][1]["status"] == "bloqueada"
              and st["quests"][2]["status"] == "bloqueada",
              str([(q["id"], q["status"]) for q in st["quests"]]))

        # 2. mascote Lia desenhado
        px = await page.evaluate("""() => {
          const c = document.getElementById('mascot');
          const d = c.getContext('2d').getImageData(0,0,16,16).data;
          let n=0; for(let i=3;i<d.length;i+=4) if(d[i]>0) n++;
          return n; }""")
        check("mascote Lia desenhado", px == 166, f"{px} pixels opacos")

        # 3. galeria com 5 personagens
        g = await page.locator("#charGallery canvas").count()
        check("galeria com 5 personagens", g == 5, f"{g} retratos")

        # 4. estatísticas batem
        stats = await page.locator("#stats").inner_text()
        check("estatísticas do conjunto de exemplo", "3" in stats and "1" in stats and "2" in stats,
              stats.replace("\n", " | "))

        # 5. grafo de cadeia mostra quem desbloqueia quem
        chain = await page.locator("#chainList").inner_text()
        check("cadeia mostra desbloqueios", "Colher sementes brilhantes" in chain and "Afastar os besouros" in chain
              and "Entregar a semente" in chain and "desbloqueia" in chain, chain[:120].replace("\n", " "))

        # 6. criar quest nova
        await page.locator("#btnAddQuest").click()
        await page.wait_for_timeout(200)
        st = await state(page)
        check("criar quest nova", st["questCount"] == 4, f"{st['questCount']} quests")
        check("quest nova nasce disponível", st["quests"][3]["status"] == "disponivel",
              st["quests"][3]["status"])

        # 7. editar nome e meta da quest nova
        await page.locator("#fName").fill("Quest Editada de Teste")
        await page.locator("#fGoal").fill("3")
        await page.locator("#fGoal").dispatch_event("change")
        await page.wait_for_timeout(200)
        st = await state(page)
        check("editar nome e meta da quest", st["quests"][3]["name"] == "Quest Editada de Teste",
              st["quests"][3]["name"])
        # 8. duplicar quest
        await page.locator("#btnDupQuest").click()
        await page.wait_for_timeout(200)
        st = await state(page)
        check("duplicar quest", st["questCount"] == 5 and "cópia" in st["quests"][4]["name"],
              f"{st['questCount']} quests, última={st['quests'][4]['name']}")

        # 9. excluir a cópia
        await page.locator("#btnDelQuest").click()
        await page.wait_for_timeout(200)
        st = await state(page)
        check("excluir quest", st["questCount"] == 4, f"{st['questCount']} quests")

        # 10. filtro por status: só bloqueadas
        await page.locator("#filterStatus").select_option("bloqueada")
        await page.wait_for_timeout(200)
        vis = await page.locator(".quest").count()
        check("filtro por status bloqueada", vis == 2, f"{vis} quests visíveis")
        await page.locator("#filterStatus").select_option("")
        # 11. filtro por tipo: só derrotar
        await page.locator("#filterType").select_option("derrotar")
        await page.wait_for_timeout(200)
        vis = await page.locator(".quest").count()
        check("filtro por tipo derrotar", vis == 1, f"{vis} quests visíveis")
        await page.locator("#filterType").select_option("")

        # 12. modo Jogar: q2 bloqueada não abre
        await page.locator("#btnPlayTop").click()
        await page.wait_for_timeout(200)
        await page.locator('.playquest[data-id="q2"]').click()
        await page.wait_for_timeout(200)
        toast = await page.locator("#toast").inner_text()
        check("quest bloqueada não abre na simulação", "bloqueada" in toast, toast)

        # 13. simulação: avançar progresso da q1 até a meta
        await page.locator('.playquest[data-id="q1"]').click()
        await page.wait_for_timeout(200)
        for _ in range(5):
            await page.locator("#btnPlus1").click()
            await page.wait_for_timeout(120)
        st = await state(page)
        check("progresso avança até a meta (5/5, em andamento)", st["quests"][0]["count"] == 5 and st["quests"][0]["status"] == "andamento",
              f"count={st['quests'][0]['count']} status={st['quests'][0]['status']}")
        check("botão Completar aparece na meta", await page.locator("#btnComplete").count() == 1)

        # 14. completar q1 dá recompensa e desbloqueia q2
        await page.locator("#btnComplete").click()
        await page.wait_for_timeout(200)
        st = await state(page)
        check("completar quest marca concluída e soma recompensa",
              st["quests"][0]["done"] and st["totals"]["xp"] == 50 and st["totals"]["gold"] == 20,
              f"xp={st['totals']['xp']} ouro={st['totals']['gold']}")
        check("concluir q1 desbloqueia q2", st["quests"][1]["status"] == "disponivel",
              st["quests"][1]["status"])
        check("q3 continua bloqueada", st["quests"][2]["status"] == "bloqueada",
              st["quests"][2]["status"])

        # 15. clicar na barra de progresso também avança
        await page.locator('.playquest[data-id="q2"]').click()
        await page.wait_for_timeout(200)
        await page.locator("#playBar").click()
        await page.wait_for_timeout(200)
        st = await state(page)
        check("clique na barra avança +1", st["quests"][1]["count"] == 1,
              f"count={st['quests'][1]['count']}")

        # 16. reiniciar progresso zera tudo
        await page.locator("#btnResetPlay").click()
        await page.wait_for_timeout(200)
        st = await state(page)
        check("reiniciar progresso zera XP e status",
              st["totals"]["xp"] == 0 and st["quests"][0]["status"] == "disponivel"
              and st["quests"][1]["status"] == "bloqueada",
              f"xp={st['totals']['xp']}")

        # 17. voltar ao editor
        await page.locator("#btnBackEditor").click()
        await page.wait_for_timeout(200)
        check("volta ao editor", await page.locator("#editorView").is_visible())

        # 18. ciclo: q1 depende de q2 e q2 depende de q1
        await page.evaluate("() => window.QF.setPrereq('q1', 'q2')")
        await page.wait_for_timeout(200)
        st = await state(page)
        warn = await page.locator("#chainWarnings").inner_text()
        check("ciclo detectado e avisado", len(st["cycle"]) > 0 and "Ciclo" in warn,
              f"cycle={st['cycle']} aviso={warn[:60]}")
        # 19. desfazer o ciclo
        await page.evaluate("() => window.QF.setPrereq('q1', null)")
        await page.wait_for_timeout(200)
        st = await state(page)
        check("ciclo some ao remover o pré-requisito", len(st["cycle"]) == 0, f"cycle={st['cycle']}")

        # 20. órfã: pré-requisito inexistente
        await page.evaluate("() => window.QF.setField('q4', 'prereq', 'qx-inexistente')")
        await page.wait_for_timeout(200)
        st = await state(page)
        warn = await page.locator("#chainWarnings").inner_text()
        check("quest órfã avisada (pré-requisito inexistente)",
              "q4" in st["orphans"] and "órfã" in warn, f"orphans={st['orphans']}")
        await page.evaluate("() => window.QF.setField('q4', 'prereq', null)")
        await page.wait_for_timeout(200)

        # 21. export JSON válido (download real)
        async with page.expect_download() as dl_info:
            await page.locator("#btnExportJson").click()
        dl = await dl_info.value
        path = ROOT / "capturas" / "_verify-export.json"
        await dl.save_as(path)
        data = json.loads(path.read_text())
        check("export JSON válido", data.get("app") == "questforge" and len(data.get("quests", [])) == 4
              and data.get("name") == "A Semente de Elarien",
              f"app={data.get('app')} quests={len(data.get('quests', []))}")
        path.unlink()

        # 22. import JSON de outro app rejeitado sem alterar nada
        before = await page.evaluate("() => JSON.stringify(window.QF.exportJSON())")
        res = await page.evaluate("() => window.QF.importJSON({app: 'storyforge', quests: []})")
        after = await page.evaluate("() => JSON.stringify(window.QF.exportJSON())")
        check("JSON de outro app é rejeitado", not res["ok"] and before == after, res.get("error", ""))

        # 23. texto que não é JSON é rejeitado
        res = await page.evaluate("() => window.QF.importJSON('não é json')")
        check("texto que não é JSON é rejeitado", not res["ok"], res.get("error", ""))

        # 24. import JSON válido via arquivo cria conjunto novo
        good = ROOT / "capturas" / "_verify-good.json"
        good.write_text(json.dumps({"app": "questforge", "version": "1.0.0", "name": "Conjunto Importado",
                                    "counter": 3, "progress": {}, "totals": {"xp": 0, "gold": 0, "items": []},
                                    "quests": [{"id": "a1", "name": "Quest importada", "desc": "Teste.",
                                                "npc": "lari", "type": "explorar", "goal": 2, "xp": 30, "gold": 5,
                                                "item": "", "unlock": "", "prereq": None, "diff": "facil"},
                                               {"id": "a2", "name": "Quest importada 2", "desc": "Teste 2.",
                                                "npc": "yume", "type": "falar", "goal": 1, "xp": 10, "gold": 0,
                                                "item": "", "unlock": "", "prereq": "a1", "diff": "media"}]}))
        await page.set_input_files("#fileImport", good)
        await page.wait_for_timeout(300)
        sel = await page.locator("#setSelect").input_value()
        st = await state(page)
        check("import JSON válido cria conjunto", sel == "Conjunto Importado" and st["questCount"] == 2,
              f"conjunto={sel} quests={st['questCount']}")
        good.unlink()

        # 25. biblioteca salva e sobrevive a reload
        await page.locator("#libName").fill("Biblio Teste")
        await page.locator("#btnSaveLib").click()
        await page.wait_for_timeout(300)
        items = await page.locator("#libList li").all_inner_texts()
        check("salvar na biblioteca lista o conjunto", any("Biblio Teste" in t for t in items), str(items))
        await page.reload()
        await page.wait_for_timeout(500)
        items = await page.locator("#libList li").all_inner_texts()
        check("biblioteca sobrevive a reload", any("Biblio Teste" in t for t in items), str(items))

        # 26. autosave sobrevive a reload
        st = await state(page)
        check("conjunto importado sobrevive a reload", st["name"] == "Conjunto Importado" and st["questCount"] == 2,
              f"nome={st['name']} quests={st['questCount']}")

        # 27. novo conjunto via prompt
        await page.locator("#btnNewSet").click()
        await page.wait_for_timeout(300)
        sel = await page.locator("#setSelect").input_value()
        check("novo conjunto criado", sel == "Conjunto Teste", f"conjunto={sel}")

        # 28. layout sem overflow em 390 px
        await page.set_viewport_size({"width": 390, "height": 844})
        await page.wait_for_timeout(300)
        overflow = await page.evaluate("() => document.documentElement.scrollWidth - document.documentElement.clientWidth")
        check("sem overflow horizontal em 390 px", overflow == 0, f"overflow={overflow}px")

        # 29. zero erros de JS
        check("zero erros de JS", not errors, "; ".join(errors) if errors else "")

    fails = [c for c in CHECKS if not c[1]]
    print()
    print(f"{len(CHECKS)-len(fails)}/{len(CHECKS)} checks OK — erros de JS: {len(errors)}")
    if fails:
        print("FALHAS:", [f[0] for f in fails])
    else:
        print("TUDO OK — zero erros de JS")


if __name__ == "__main__":
    asyncio.run(main())
