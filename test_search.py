"""Generated-only checks for cross-pack search and shared model selection."""

import json
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile

from playwright.sync_api import sync_playwright
from test_workflow import rgba


def test_search():
    with TemporaryDirectory() as tmp, sync_playwright() as pw:
        root = Path(tmp)
        item = "assets/minecraft/textures/item/"
        model = "assets/minecraft/models/item/"
        image = rgba((210, 52, 24, 255), (60, 105, 43, 255))
        with ZipFile(root / "source.zip", "w") as z:
            z.writestr(item + "shared.png", image)
            z.writestr(item + "copper_sword.png", image)
            z.writestr(model + "base.json", json.dumps({"elements": [
                {"from": [0, 0, 0], "to": [16, 16, 16], "faces": {"south": {"texture": "#skin"}}}]}))
            for name in ("left_sword", "right_sword"):
                z.writestr(model + name + ".json", json.dumps({
                    "parent": "minecraft:item/base", "textures": {"skin": "item/shared"}}))
            z.writestr("assets/minecraft/items/duelist.json", json.dumps({"model": {
                "type": "minecraft:select", "cases": [
                    {"model": {"type": "minecraft:model", "model": "minecraft:item/right_sword"}}]}}))
        with ZipFile(root / "base.jar", "w") as z:
            z.writestr(item + "copper_sword.png", image)
            z.writestr(item + "sprite.png", image)
            z.writestr(model + "sword_alias.json", json.dumps({
                "parent": "item/handheld", "textures": {"layer0": "item/sprite"}}))
            for i in range(301):
                z.writestr(item + f"sample_{i:03}.png", image)
        with ZipFile(root / "extra.zip", "w") as z:
            z.writestr(item + "copper_sword.png", rgba((20, 30, 211, 255)))
            z.writestr(model + "sword_mesh.json", json.dumps({"elements": [
                {"from": [0, 0, 0], "to": [16, 16, 16],
                 "faces": {"south": {"texture": "item/copper_sword", "uv": [0, 0, 16, 16]}}}]}))
        browser = pw.chromium.launch(channel="chrome", headless=True)
        page = browser.new_page()
        page.set_default_timeout(8000)
        errors = []
        page.on("pageerror", lambda e: errors.append(str(e)))
        page.goto(Path(__file__).with_name("PaletteForge.html").resolve().as_uri())

        def choose(key, path):
            page.set_input_files("#" + key, path)
            page.locator("body:not(.busy)").wait_for()

        choose("a", root / "source.zip")
        choose("b", [root / "base.jar", root / "extra.zip"])
        page.fill("#search", "SWoRd")
        assert page.locator("#list [data-model]").count() == 3
        assert page.locator("#list .file input").count() == 2
        assert page.locator("#list [data-source=sample]:not([data-model])").count() == 3
        page.click("#modelsGroup")
        assert page.locator("#list .file input").count() == 0
        assert not page.is_visible("#all")
        for key in ("left_sword", "right_sword"):
            page.click(f'[data-model$="/{key}.json"]')
            page.locator("body:not(.busy)").wait_for()
            assert page.input_value("#variant") == model + key + ".json"
            assert page.evaluate("three && cur.n.endsWith('/shared.png') && faces.length===1")
        page.click("#originalsGroup")
        page.locator("#list .file").filter(has_text="shared").click()
        page.locator("body:not(.busy)").wait_for()
        assert page.evaluate("!three && want3D")
        page.fill("#search", "duelist")
        assert page.locator("[data-model]").count() == 1
        assert page.locator("#list .file input").count() == 1
        page.fill("#search", "sword")
        snapshot = page.evaluate("JSON.stringify(projectData())")
        page.click("[data-model$='/sword_mesh.json']")
        page.wait_for_selector("#sampleDialog[open]")
        assert "extra.zip" in page.inner_text("#samplePath")
        assert page.evaluate("sampleScene.modelFaces.length===1 && sampleScene.image.p[2]===211")
        page.click("#sampleClose")
        page.click("#samplesGroup")
        page.locator(".searchHit").filter(has_text="extra.zip").click()
        page.click("#sampleUse")
        assert page.input_value("#find") == "sword"
        assert page.evaluate("[...selection][0]") == "@2/" + item + "copper_sword.png"
        page.click("#dismiss")
        assert snapshot == page.evaluate("JSON.stringify(projectData())")
        page.locator(".searchHit").filter(has_text="extra.zip").click()
        page.click("#sampleUse")
        page.click("#acceptRefs")
        page.locator("body:not(.busy)").wait_for()
        assert page.evaluate("cur.ref") == "@2/" + item + "copper_sword.png"
        page.click("#choose")
        page.fill("#find", "sample_")
        assert page.locator("#matches input").count() == 300
        page.click("#moreMatches")
        assert page.locator("#matches input").count() == 301
        page.click("#dismiss")
        page.fill("#search", "")
        assert not page.is_visible("#searchGroups") and page.locator("#list .file").count() == 2
        assert not errors, errors
        browser.close()
    print("Passed: shared and inherited models, item aliases, reference previews, multi-pack paths and paging.")


if __name__ == "__main__":
    test_search()
