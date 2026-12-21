"""Check automatic palette selection using synthetic Java resource layouts."""

import json
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile

from playwright.sync_api import sync_playwright
from test_workflow import rgba


def test_matching():
    base = "assets/minecraft/"
    textures = base + "textures/"

    def png(key):
        return textures + key + ".png"

    # Multiple possible sources, a decoration with the wrong role, an older
    # bed layout, and an unsupported item with a cyclic texture variable.
    expected = {
        "banner/red_banner": ["block/red_wool", "item/stick"],
        "bed/red_bed": ["block/head", "block/foot"],
        "bed/blue_bed": ["entity/bed/blue"],
        "boat/bamboo_chest": ["item/bamboo_chest_raft"],
        "boat/oak_boat_chest": ["entity/chest/normal"],
        "bucket/water": ["item/water_bucket"],
        "candle/candle": ["item/candle"],
        "chain/waxed_copper_chain": ["item/copper_chain"],
        "door/oak_door": ["item/oak_door"],
        "tools/other": [],
        "tools/cycle": [],
        "tools/test": ["item/tools/test_3d"],
    }
    with TemporaryDirectory() as tmp, sync_playwright() as pw:
        root = Path(tmp)
        with ZipFile(root / "original.zip", "w") as pack:
            for key in expected:
                pack.writestr(png("item/" + key + "_3d"), rgba((1, 7, 48, 255)))
        with ZipFile(root / "colors.zip", "w") as pack:
            sources = {name for refs in expected.values() for name in refs}
            sources.update(["map/decorations/red_banner", "block/candle", "block/other",
                            "item/other", "block/copper_chain", "item/test", "block/oak_door"])
            for i, name in enumerate(sorted(sources)):
                pack.writestr(png(name), rgba((10 * i, 30, 10, 255)))

            def model(path, data):
                pack.writestr(base + path + ".json", json.dumps(data))

            model("items/red_bed", {"model": {"type": "minecraft:composite", "models": [
                {"type": "model", "model": "minecraft:block/" + side}
                for side in ("head", "foot")]}})
            model("models/block/common", {
                "textures": {"top": "#color", "color": "block/unused"},
                "elements": [{"faces": {"up": {"texture": "#top"}}}]})
            for side in ("head", "foot"):
                model("models/block/" + side, {
                    "parent": "block/common", "textures": {"color": "block/" + side}})
            model("models/item/cycle", {"textures": {"layer0": "#layer0"}})
            model("models/item/candle", {"textures": {"layer0": "item/candle"}})

        browser = pw.chromium.launch(channel="chrome", headless=True)
        page = browser.new_page()
        page.set_default_timeout(8000)
        errors = []
        page.on("pageerror", lambda exc: errors.append(str(exc)))
        page.goto(Path(__file__).with_name("PaletteForge.html").resolve().as_uri())

        def idle():
            page.locator("body:not(.busy)").wait_for()

        for field, name in (("#a", "original.zip"), ("#b", "colors.zip")):
            page.locator(field).set_input_files(root / name)
            idle()

        actual = page.evaluate("Object.fromEntries(rows.map(r => [r.n, refsOf(r)]))")
        assert actual == {png("item/" + k + "_3d"): list(map(png, v))
                          for k, v in expected.items()}, actual
        assert page.evaluate("rows.filter(edited).length") == 0
        for lang, label in (("en", "Estimated only"), ("zh-Hans", "仅估算匹配"), ("ja", "推定のみ")):
            page.select_option("#lang", lang)
            assert page.text_content("#filter option[value=approx]") == label
        page.select_option("#filter", "approx")
        assert page.evaluate("shown().length") == 4
        page.click("#openBatch")
        assert page.evaluate("batchRows().chosen.length") == 4
        page.click("#batchClose")
        page.click("#none")
        assert page.evaluate("rows.every(r => r.on === (!!r.ref && !estimated(r)))")
        page.select_option("#filter", "")
        page.evaluate("select(rows.find(r => r.n.endsWith('/red_bed_3d.png')))")
        page.evaluate("change([cur.ref])")
        idle()
        assert page.evaluate("refsOf(cur).length") == 1
        page.click("#auto")
        idle()
        assert page.evaluate("refsOf(cur)") == [png("block/head"), png("block/foot")]
        page.click(".settings summary")
        with page.expect_download() as result:
            page.click("#save")
        result.value.save_as(root / "project.json")
        project = json.loads((root / "project.json").read_text("utf-8"))
        page.locator("#load").set_input_files(root / "project.json")
        idle()
        assert page.evaluate("rows.filter(edited).length") == 0
        assert page.evaluate("rows.filter(r => r.on && estimated(r)).length") == 0

        # Previously unmatched textures gain suggestions, never an export check.
        bed = next(r for r in project["rows"] if r["n"].endswith("/red_bed_3d.png"))
        project["v"] = 4
        bed.update(ref=None, match=None, more=[], on=False, pix={"0": "keep"})
        (root / "old.json").write_text(json.dumps(project), encoding="utf-8")
        page.evaluate("change([cur.ref])")
        idle()
        page.locator("#load").set_input_files(root / "old.json")
        idle()
        assert page.evaluate("[refsOf(cur).length, cur.on, cur.pix[0]]") == [2, False, "keep"]
        browser.close()
        assert not errors, errors


if __name__ == "__main__":
    test_matching()
    print("Passed: aliases, models, inferred palettes, filters and project defaults.")
