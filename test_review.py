"""Check model scopes, brush history and export review with generated files."""

import json
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile

from playwright.sync_api import sync_playwright
from test_workflow import rgba, exported_pixels


def test_review():
    with TemporaryDirectory() as tmp, sync_playwright() as pw:
        root = Path(tmp)
        folder = "assets/minecraft/textures/item/"
        target = folder + "atlas.png"
        red = (211, 35, 17, 255)
        blue = (20, 92, 217, 255)
        data = rgba(red, red, (212, 36, 18, 126), (50, 70, 40, 0))
        (root / "blue.png").write_bytes(rgba(blue))
        with ZipFile(root / "test.zip", "w") as pack:
            pack.writestr(target, data)
            for i in range(30):
                pack.writestr(folder + f"item{i:02}.png", data)
            pack.writestr(folder + "unchanged.png", rgba(blue))
            pack.writestr(folder + "unreadable.png", b"bad")
            for i in range(12):
                x = 4 if i == 11 else 0
                face = {"texture": "minecraft:item/atlas", "uv": [x + 4, 16, x, 0]}
                cube = {"from": [0, 0, 0], "to": [8, 8, 8], "faces": {"south": face}}
                pack.writestr(f"assets/minecraft/models/item/view{i:02}.json",
                              json.dumps({"elements": [cube]}))
        browser = pw.chromium.launch(channel="chrome", headless=True)
        page = browser.new_page(viewport={"width": 1280, "height": 850})
        page.set_default_timeout(7000)
        errors = []
        page.on("pageerror", lambda e: errors.append(str(e)))

        def idle():
            page.locator("body:not(.busy)").wait_for()

        def load(name):
            page.set_input_files("#load", root / name)
            idle()

        def download(selector, name):
            with page.expect_download() as dl:
                page.click(selector)
            dl.value.save_as(root / name)
            idle()

        def open_inputs():
            page.goto(Path(__file__).with_name("PaletteForge.html").resolve().as_uri())
            page.set_input_files("#a", root / "test.zip")
            idle()

        open_inputs()
        page.set_input_files("#b", root / "blue.png")
        idle()
        page.click("#model")
        page.fill("#modelQuery", "view11")
        page.press("#modelQuery", "Enter")
        idle()
        assert page.input_value("#variant").endswith("view11.json")
        page.click("#useRegion")
        assert page.evaluate("cur.region.rects") == [[1, 0, 2, 1]]
        assert page.evaluate("dst.diff") == 1
        page.select_option("#variant", index=0)
        idle()
        assert page.evaluate("cur.region.label") == "view11"
        page.click("#useRegion")
        assert page.evaluate("cur.region.rects") == [[0, 0, 1, 1]]
        page.click("#uv")
        page.evaluate("""() => {
          defaults.toneOn=true;defaults.brightness=15;
          defaults.gradient=true;defaults.channel='light';update()
        }""")
        assert page.evaluate("dst.diff") == 1
        assert page.evaluate("""() => {
          const mask=regionMask({w:8,h:4,fw:4,fh:1},cur.region);
          return [...mask].every((v,i)=>v===Number(i%4===0))
        }""")
        page.evaluate("() => {setAct('paint');paint=0x123456;edit(2,-1)}")
        assert page.evaluate("dst.diff") == 2
        page.evaluate("async()=>{await select(rows[1]);await select(rows[0])}")
        page.keyboard.press("Control+z")
        assert page.evaluate("dst.diff") == 1
        page.keyboard.press("Control+Shift+z")
        assert page.evaluate("dst.diff") == 2
        page.evaluate("() => {panel(true);$('reset').click()}")
        page.click("#undo")
        assert page.evaluate("cur.pix[2]") == 0x123456
        page.click("#redo")
        assert page.evaluate("dst.diff") == 1
        page.click("#undo")
        page.click("details.settings summary")
        download("#save", "session.json")
        page.click("details.settings summary")
        project = json.loads((root / "session.json").read_text("utf8"))
        assert project["v"] == 9
        page.click("#releaseRegion")
        assert page.evaluate("dst.diff") == 3
        load("session.json")
        assert page.evaluate("dst.diff===2 && !strokes.size && !!cur.region")
        expected = page.evaluate("Array.from(dst.p)")
        assert expected[4:8] == list(red) and expected[8:12] == [18, 52, 86, 126]
        assert expected[12:] == [50, 70, 40, 0]
        page.select_option("#lang", "en")
        assert page.inner_text("#auditOpen") == "Review changes"
        page.click("#auditOpen")
        page.wait_for_selector("#audit[open]")
        assert page.is_disabled("#auditSave")
        assert page.locator(".auditCard").count() == 24
        page.click("#auditNext")
        assert page.locator(".auditCard").count() == 9
        page.fill("#auditSearch", "item/item")
        page.click("#auditExclude")
        assert page.evaluate("auditRows.filter(a=>a.off).length") == 30
        page.keyboard.press("Escape")
        assert page.evaluate("rows.every(r=>r.on)")
        page.click("#auditOpen")
        page.select_option("#auditKind", "error")
        assert page.locator(".auditCard").count() == 1
        page.click("#auditExclude")
        assert page.is_enabled("#auditSave")
        page.select_option("#auditKind", "")
        page.fill("#auditSearch", "item/item")
        page.click("#auditExclude")
        page.fill("#auditSearch", "atlas")
        assert page.evaluate("auditMatches[0].visible===3 && auditMatches[0].pixels===2")
        download("#auditSave", "checked.zip")
        with ZipFile(root / "checked.zip") as result:
            assert exported_pixels(result.read(target)) == expected
            assert result.read(folder + "item29.png") == data
            assert result.read(folder + "unreadable.png") == b"bad"
        project["v"] = 8
        del project["rows"][0]["region"]
        (root / "old.json").write_text(json.dumps(project), "utf8")
        load("old.json")
        assert page.evaluate("!cur.region && cur.pix[2]===0x123456")
        page.evaluate("""async()=>{
          const pending=$('auditOpen').onclick();$('jobStop').click();await pending
        }""")
        assert not page.is_visible("#audit") and "Stopped" in page.inner_text("#info")
        page.reload()
        page.set_input_files("#a", root / "test.zip")
        idle()
        page.click("#toneStart")
        idle()
        page.evaluate("() => {defaults.brightness=15;setAct('keep');edit(0,-1)}")
        assert page.evaluate("cur.pix[0]==='keep' && dst.diff===2")
        assert not errors, errors
        browser.close()
    print("Passed: model selection, restricted UVs, stroke undo and redo, v8/v9, review and export.")


if __name__ == "__main__":
    test_review()
