"""Regression coverage for layers, automatic samples, dot grids and adjustments."""

import json
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile

from playwright.sync_api import sync_playwright
from test_workflow import rgba, exported_pixels


def test_editor():
    root = "assets/minecraft/textures/"

    def image(name):
        return root + name + ".png"

    with TemporaryDirectory() as tmp, sync_playwright() as pw:
        folder = Path(tmp)
        original = rgba((20, 80, 120, 127), (200, 10, 10, 255), (5, 6, 7, 0))
        with ZipFile(folder / "original.zip", "w") as pack:
            for key in ("bucket/salmon_3d", "flower/vine", "bucket/swamp_water_3d",
                        "items/fishing_rod_3d", "flower/cave_vines", "banner/red_banner_3d",
                        "flower/open_eyeblossom", "tools/other"):
                pack.writestr(image("item/" + key), original)
        with ZipFile(folder / "a.jar", "w") as pack:
            for key in ("block/vine", "item/salmon", "entity/fish/salmon",
                        "item/fishing_rod", "entity/fishing/fishing_hook",
                        "block/cave_vines", "block/cave_vines_lit",
                        "block/open_eyeblossom", "block/open_eyeblossom_emissive",
                        "block/closed_eyeblossom", "entity/banner/base"):
                pack.writestr(image(key), rgba((150, 150, 150, 255)))
            pack.writestr(image("entity/banner/banner_base"),
                          rgba((150, 150, 150, 255), (82, 42, 10, 255)))
            pack.writestr(image("item/tadpole_bucket"),
                          rgba((110, 110, 110, 255), (10, 90, 80, 255), (99, 44, 10, 255)))
        with ZipFile(folder / "b.zip", "w") as pack:
            pack.writestr(image("entity/fish/salmon"), rgba((220, 55, 66, 255)))
        (folder / "extra.png").write_bytes(rgba((30, 100, 70, 255)))
        browser = pw.chromium.launch(channel="chrome", headless=True)
        page = browser.new_page()
        errors = []
        page.on("pageerror", lambda error: errors.append(str(error)))
        page.set_default_timeout(8000)
        app = Path(__file__).with_name("PaletteForge.html").resolve().as_uri()

        def idle():
            page.locator("body:not(.busy)").wait_for()

        def start():
            page.goto(app)
            page.locator("#a").set_input_files(folder / "original.zip")
            idle()

        def choose(name):
            page.evaluate("name => select(rows.find(r => stem(r.n) === name))", name)

        def save(selector, name):
            with page.expect_download() as result:
                page.click(selector)
            result.value.save_as(folder / name)
            idle()

        start()
        page.locator("#b").set_input_files([folder / f for f in ("a.jar", "b.zip", "extra.png")])
        idle()
        choose("salmon_3d")
        assert page.evaluate("cur.ref") == image("entity/fish/salmon")
        page.click("#choose")
        page.fill("#find", "entity/fish/salmon")
        page.click("#addVisible")
        page.fill("#find", "extra.png")
        page.click("#addVisible")
        page.click("#acceptRefs")
        idle()
        assert page.evaluate("[refsOf(cur).length, colors.length]") == [3, 3]
        choose("swamp_water_3d")
        assert page.evaluate("colors.map(c=>c[0])") == [0x0A5A50]
        choose("vine")
        assert page.evaluate("colors[0][2] < 0")
        page.click("#choose")
        page.check("#raw")
        page.click("#acceptRefs")
        idle()
        assert page.evaluate("colors[0][0]") == 0x969696
        page.click("#auto")
        idle()
        assert page.evaluate("colors[0][0]") != 0x969696
        choose("red_banner_3d")
        assert page.evaluate("(colors[0][0] >> 16) > (colors[0][0] & 255)")
        for key, count in (("cave_vines", 2), ("open_eyeblossom", 3), ("fishing_rod_3d", 2)):
            choose(key)
            assert page.evaluate("refsOf(cur).length") == count

        # Two uniform 2x2 dots followed by another color. Preserve each block.
        page.check("#gradient")
        page.fill("#strengthValue", "75")
        page.fill("#minimum", "2")
        assert page.evaluate("""() => {
          const p=new Uint8Array(6*2*4);
          for(let i=0;i<12;i++){put(p,i,i%6<4?0x777777:0xeeeeee);p[4*i+3]=255}
          const im={w:6,h:2,p},sw=palette({p}),r={pix:{},mode:'exact'};
          let out=recolor(im,sw,r);
          return [dotSize(im),dotSize(out),out.changed>0,rgb(out.p,0)!==rgb(out.p,2)]
        }""") == [2, 2, True, True]
        page.click("#openBatch")
        page.fill("#bnmn", "9")
        page.fill("#bdotn", "2")
        page.click("#applyBatch")
        assert page.evaluate("[cur.tune.minimum, cur.tune.dot]") == ["9", 2]
        page.click("#undoBatch")
        assert page.evaluate("cur.tune") == {}
        page.fill("#minimum", "7")
        page.fill("#dot", "3")
        page.select_option("#mode", "nearShade")
        assert page.evaluate("""() => {
          let p=new Uint8Array([80,100,110,127,250,0,0,255]);
          let c=palette({p:new Uint8Array([80,110,100,255])});
          let out=recolor({w:2,h:1,p},c,{pix:{}});
          return rgb(out.p,0)!==rgb(p,0) && Math.abs(lab(rgb(out.p,0))[0]-lab(rgb(p,0))[0])<.005
            && rgb(out.p,1)===rgb(p,1) && out.p[3]===127
        }""")
        page.click(".settings summary")
        save("#save", "project.json")
        page.fill("#dot", "1")
        page.locator("#load").set_input_files(folder / "project.json")
        idle()
        assert page.evaluate("['dot','minimum','strengthValue','mode'].map(k=>$(k).value)") == [
            "3", "7", "75", "nearShade"]
        assert page.evaluate("""() => {
          for(let order of [[0,1],[1,0]]){
            let a=u8(4),b=u8(4),s=layers(a,b);
            for(let i of order)s.insert(0,i,i?0xff0000:0xff,i?0x00ff00:0xff,i?128:255);
            s.finish();
            if(rgb(a,0)!==0x80007f||rgb(b,0)!==0x00807f||a[3]!==255)return false
          }
          return true
        }""")
        old = json.loads((folder / "project.json").read_text("utf-8"))
        old.update(v=4, mode="shade")
        (folder / "v4.json").write_text(json.dumps(old), encoding="utf-8")
        page.locator("#load").set_input_files(folder / "v4.json")
        idle()
        choose("vine")
        assert page.evaluate("[colors[0][0], dotUnit(src)]") == [0x969696, 1]
        page.reload()
        start()
        page.click("#toneStart")
        idle()
        page.fill("#brightnessValue", "10")
        page.fill("#contrastValue", "20")
        page.fill("#saturationValue", "-100")
        page.evaluate("cur.pix[1]='keep';update()")
        expected = page.evaluate("Array.from(dst.p)")
        assert expected[0] == expected[1] == expected[2] and expected[3] == 127
        assert expected[4:] == [200, 10, 10, 255, 5, 6, 7, 0]
        target = page.evaluate("cur.n")
        page.click(".settings summary")
        save("#save", "tone.json")
        settings = json.loads((folder / "tone.json").read_text("utf-8"))
        assert settings["tone"] == {"saturation": -100, "brightness": 10, "contrast": 20}
        page.click("#resetTone")
        page.locator("#load").set_input_files(folder / "tone.json")
        idle()
        save("#export", "out.zip")
        with ZipFile(folder / "out.zip") as pack:
            assert exported_pixels(pack.read(target)) == expected
        browser.close()
        assert not errors, errors


if __name__ == "__main__":
    test_editor()
    print("Passed: multi-pack sources, samples, grids, alpha layers and tone-only export.")
