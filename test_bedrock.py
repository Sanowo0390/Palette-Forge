"""Generated Bedrock fixtures only. Run with python -B test_bedrock.py."""

import json
from pathlib import Path
import struct
from tempfile import TemporaryDirectory
from zipfile import ZIP_DEFLATED, ZipFile

from playwright.sync_api import sync_playwright
from test_workflow import rgba, exported_pixels


def tga():
    # 2 x 2, bottom right origin. One repeat packet and two raw pixels.
    header = struct.pack("<BBB9xHHBB", 0, 0, 10, 2, 2, 32, 24)
    return header + bytes([129, 10, 20, 130, 70, 1, 11, 21, 131, 100, 12, 22, 132, 255])


def test_bedrock():
    with TemporaryDirectory() as tmp, sync_playwright() as pw:
        root = Path(tmp)
        original = root / "test.mcpack"
        reference = root / "reference.jar"
        red = rgba((245, 12, 8, 119))
        blue = rgba((12, 24, 199, 255))
        skin = "textures/custom/abc.png"
        apple = "subpacks/HD/textures/items/apple_golden.tga"
        icon = "textures/items/bed_black.tga"
        shared = "textures/custom/shared.png"
        with ZipFile(original, "w", ZIP_DEFLATED) as pack:
            def add(n, data):
                pack.writestr(n, json.dumps(data))

            add("manifest.json", {"subpacks": [{"name": "High", "folder_name": "HD"}]})
            pack.writestr(apple, tga())
            pack.writestr(icon, red)
            pack.writestr(skin, red)
            pack.writestr(shared, red)
            pack.writestr("pack_icon.png", red)
            pack.writestr("textures/custom/n.png", red)
            pack.writestr("textures/custom/abc_mer.png", red)
            pack.writestr("textures/custom/bad.png", b"unreadable")
            pack.writestr("textures/items/empty.png", red)
            add("textures/custom/abc.texture_set.json", {
                "minecraft:texture_set": {"color": "abc", "normal": "n"}})
            for name in ("salmon", "cod"):
                add("entity/" + name + ".json", {"minecraft:client_entity": {
                    "description": {"identifier": "minecraft:" + name,
                                    "textures": {"default": skin[:-4] if name == "salmon" else shared[:-4],
                                                 "overlay": shared[:-4]},
                                    "geometry": {"default": "geometry.demo"}}}})
            add("models/entity/demo.geo.json", {"minecraft:geometry": [{
                "description": {"identifier": "geometry.demo", "texture_width": 4, "texture_height": 2},
                "bones": [{"name": "body", "cubes": [
                    {"origin": [0, 0, 0], "size": [1, 1, 1], "uv": [0, 0]}]}]}]})
        java = "assets/minecraft/textures/"
        with ZipFile(reference, "w") as pack:
            for name in ("item/golden_apple", "item/black_bed", "entity/fish/salmon"):
                pack.writestr(java + name + ".png", blue)
            pack.writestr(java + "item/empty.png", rgba((0, 0, 0, 0)))

        browser = pw.chromium.launch(channel="chrome", headless=True)
        page = browser.new_page()
        errors = []
        page.on("pageerror", lambda e: errors.append(str(e)))
        page.set_default_timeout(10000)
        page.goto(Path(__file__).with_name("PaletteForge.html").resolve().as_uri())

        def choose(key, path):
            page.locator("#" + key).set_input_files(path)
            page.locator("body:not(.busy)").wait_for()

        choose("a", original)
        choose("b", reference)
        assert page.evaluate("A.bedrock.skipped") == 1
        assert page.evaluate("rows.length") == 5
        assert set(page.evaluate("rows.filter(r=>r.on).map(r=>r.n)")) == {apple, skin, icon}
        assert page.evaluate("src.p.filter((_,i)=>i%4===3).join()") == "255,100,70,70"
        page.select_option("#bedScope", "@HD")
        assert page.evaluate("shown().map(r=>r.n)") == [apple]
        page.select_option("#bedScope", "@")
        page.fill("#search", "salmon")
        assert set(page.evaluate("shown().map(r=>r.n)")) == {skin, shared}
        page.evaluate("n=>select(rows.find(r=>r.n===n))", skin)
        page.click("#model")
        assert page.evaluate("three && faces.length===6")
        page.select_option("#lang", "en")
        assert page.locator("#export").inner_text() == "Export MCPACK ↓"
        assert page.input_value("#bedScope") == "@"
        with page.expect_download() as download:
            page.click("#export")
        assert download.value.suggested_filename == "test-recolor.mcpack"
        with ZipFile(original) as source, ZipFile(download.value.path()) as out:
            assert source.namelist() == out.namelist()
            changed = {n for n in source.namelist() if source.read(n) != out.read(n)}
            assert changed == {apple, skin, icon}
            assert out.read(apple)[2] == 2 and out.read(apple)[17] == 24
            assert list(out.read(apple)[21::4]) == [70, 70, 100, 255]
            assert exported_pixels(out.read(icon))[3] == 119
        page.reload()
        with ZipFile(root / "java.zip", "w") as pack:
            pack.writestr(java + "item/bed/black_bed.png", blue)
            pack.writestr(java + "item/bucket/salmon_3d.png", blue)
        choose("a", root / "java.zip")
        choose("b", original)
        assert set(page.evaluate("rows.map(r=>r.ref)")) == {skin, icon}
        page.reload()
        (root / "blue.png").write_bytes(blue)
        choose("a", original)
        choose("b", root / "blue.png")
        page.evaluate("n=>select(rows.find(r=>r.n===n))", shared)
        assert page.evaluate("!cur.on && !cur.ref")
        page.click("#choose")
        page.click("#addVisible")
        page.click("#acceptRefs")
        page.locator("body:not(.busy)").wait_for()
        assert page.evaluate("cur.on && cur.ref==='blue.png'")
        assert not errors, errors
        browser.close()
    print("Passed: Bedrock sources, subpacks, geometry, protected maps, TGA and MCPACK round trip.")


if __name__ == "__main__":
    test_bedrock()
