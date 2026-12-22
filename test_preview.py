"""Offline browser regression test. All textures and geometry are generated here."""

import json
from pathlib import Path
import struct
import tempfile
from zipfile import ZipFile
import zlib

from playwright.sync_api import sync_playwright


def chunk(kind, data):
    return (struct.pack(">I", len(data)) + kind + data
            + struct.pack(">I", zlib.crc32(kind + data)))


def png():
    header = struct.pack(">IIBBBBB", 2, 1, 8, 6, 0, 0, 0)
    pixels = bytes([0, 246, 167, 8, 255, 253, 122, 225, 255])
    return (bytes.fromhex("89504e470d0a1a0a") + chunk(b"IHDR", header)
            + chunk(b"IDAT", zlib.compress(pixels)) + chunk(b"IEND", b""))


def cube(start, end, left):
    face = {"uv": [left, 0, left + 8, 16], "texture": "#0"}
    return {"from": [start] * 3, "to": [end] * 3,
            "faces": dict.fromkeys("north south east west up down".split(), face)}


def test_preview():
    with tempfile.TemporaryDirectory() as tmp, sync_playwright() as playwright:
        temp = Path(tmp)
        # The larger inverted cube should produce a pink rim, never a pink center.
        model = {"textures": {"0": "item/test"},
                 "elements": [cube(2, 14, 0), cube(15, 1, 8)]}
        with ZipFile(temp / "fixture.zip", "w") as pack:
            pack.writestr("assets/minecraft/models/item/test.json", json.dumps(model))
            pack.writestr("assets/minecraft/textures/item/test.png", png())
        (temp / "palette.png").write_bytes(png())
        browser = playwright.chromium.launch(channel="chrome", headless=True)
        page = browser.new_page()
        errors = []
        page.on("pageerror", lambda exc: errors.append(str(exc)))
        page.goto(Path(__file__).with_name("PaletteForge.html").resolve().as_uri())
        page.set_default_timeout(5000)
        version = page.locator("header .version").inner_text()
        assert version.startswith("v") and page.title() == f"Palette Forge {version[1:]}"
        docs = Path(__file__).parent
        guide = (docs / "README.md").read_text("utf-8").splitlines()
        assert guide[0] == f"# Palette Forge {version}" and f"## {version}" in guide
        assert f"**アプリ {version}**" in (docs / "DEVELOPMENT.md").read_text("utf-8")
        page.locator("#a").set_input_files(temp / "fixture.zip")
        page.locator("body:not(.busy) #b").set_input_files(temp / "palette.png")
        page.locator("#model").click()
        for code in ["ja", "en", "zh-Hans"]:
            page.locator("#lang").select_option(code)
            assert page.locator("html").get_attribute("lang") == code
            page.locator("#openBatch").click()
            page.locator("#cancelBatch").click()
            page.locator("#penTab").click()
            page.locator("#colorTab").click()
            for yaw in [0, 0.53, 1.57, 3.14, 4.71]:
                assert page.evaluate("""yaw => {
                    rot = [yaw, 0.2];
                    const original=dst;
                    rotatePreview();
                    if(original!==dst)return false;
                    const projected=hits.slice();
                    update();
                    if(!projected.every((value,i)=>value===hits[i]))return false;
                    const center = ((R / 2) * R + R / 2) * 2 + 1;
                    const hitsByPixel = hits.filter((x,i) => i % 2 && x >= 0);
                    return hits[center] === 0 && hitsByPixel.includes(1);
                }""", yaw), (code, yaw)
            with page.expect_download() as result:
                page.locator("#export").click()
            result.value.save_as(temp / "result.zip")
            with ZipFile(temp / "result.zip") as saved:
                assert saved.testzip() is None
                assert json.loads(saved.read("assets/minecraft/models/item/test.json")) == model
        browser.close()
        assert not errors, errors


if __name__ == "__main__":
    test_preview()
    print("Passed: inverted outline, view rotation, language switching and ZIP export.")
