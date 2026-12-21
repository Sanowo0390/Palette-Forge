"""Check shared and per-image controls, padded grids and optional mob references."""

import json
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile

from playwright.sync_api import sync_playwright
from test_workflow import rgba, exported_pixels


def test_controls():
    base = "assets/minecraft/textures/"
    egg = base + "item/spawn_egg/creeper_spawn_egg_3d.png"
    seed = base + "particle/melon_seeds_particles/melon_seeds_particle_0.png"
    mob = base + "entity/creeper/creeper.png"
    original = rgba((66, 94, 55, 255), (66, 94, 55, 255), (73, 21, 91, 180))
    with TemporaryDirectory() as tmp, sync_playwright() as pw:
        root = Path(tmp)
        with ZipFile(root / "pack.zip", "w") as pack:
            for name in (egg, seed):
                pack.writestr(name, original)
        with ZipFile(root / "colors.zip", "w") as pack:
            for key in ("entity/banner/creeper", "entity/shield/creeper",
                        "item/creeper_spawn_egg", "item/melon_seeds", "entity/fish/melon"):
                pack.writestr(base + key + ".png", rgba((46, 88, 50, 255), (95, 140, 80, 255)))
            pack.writestr(mob, rgba((40, 130, 42, 255)))
        br = pw.chromium.launch(channel="chrome", headless=True)
        page = br.new_page()
        page.set_default_timeout(8000)
        errors = []
        page.on("pageerror", lambda e: errors.append(str(e)))
        page.goto(Path(__file__).with_name("PaletteForge.html").resolve().as_uri())

        def idle():
            page.locator("body:not(.busy)").wait_for()

        def save(button, path):
            with page.expect_download() as event:
                page.click(button)
            event.value.save_as(root / path)
            idle()

        page.click("#tryDemo")
        idle()
        assert page.evaluate("dst.diff > 0 && dst.w === src.w && dst.h === src.h")
        page.uncheck("#usePalette")
        assert page.evaluate("dst.diff") == 0
        page.check("#usePalette")
        assert page.is_checked("#preserve")
        assert page.evaluate("""() => {
          const results=[];
          for(let [size,offset] of [[7,1],[5,3],[8,0],[2,0]]){
            let p=new Uint8Array(16*16*4);
            for(let y=offset;y<offset+2*size;y++)for(let x=offset;x<offset+2*size;x++){
              let i=y*16+x;
              put(p,i,x<offset+size?0x303030:0xbebebe);
              p[4*i+3]=255
            }
            let im={w:16,h:16,p};
            results.push(dotSize(im));
            const colors=palette({p:new Uint8Array([80,80,80,255,240,240,240,255])});
            let result=recolor(im,colors,{mode:'exact',grad:'on',pix:{}});
            if(!result.changed||dotSize(result)!==size)return [];
          }
          return results
        }""") == [7, 5, 8, 2]
        for key, file in (("#a", "pack.zip"), ("#b", "colors.zip")):
            page.locator(key).set_input_files(root / file)
            idle()
        assert page.evaluate("cur.n") == egg
        assert page.evaluate("eggChoices(cur)") == [mob]
        page.click("#eggMix")
        idle()
        assert page.evaluate("refsOf(cur)") == [base + "item/creeper_spawn_egg.png", mob]
        page.check("#near")
        page.fill("#limitValue", "24")
        page.check("#gradient")
        page.check("#toneOn")
        page.fill("#contrastValue", "12")
        assert page.evaluate("defaults.mode") == "nearShade"
        assert page.input_value("#limit") == "24"
        page.click("#forOne")
        page.fill("#brightnessValue", "25")
        page.fill("#limitValue", "33")
        assert page.evaluate("defaults.limit") == 24
        assert page.evaluate("opt(cur,'limit')") == 33
        expected = page.evaluate("Array.from(dst.p)")
        page.uncheck("#toneOn")
        assert expected != page.evaluate("Array.from(dst.p)")
        page.check("#toneOn")
        page.evaluate("select(rows[1])")
        assert page.is_hidden("#eggOptions")
        assert page.input_value("#brightnessValue") == "0"
        assert page.input_value("#limitValue") == "24"
        page.evaluate("select(rows[0])")
        assert page.input_value("#brightnessValue") == "25"
        page.click(".settings summary")
        save("#save", "config.json")
        project = json.loads((root / "config.json").read_text("utf-8"))
        assert project["v"] == 6 and project["rows"][0]["tune"]["brightness"] == 25
        page.click("#inheritAll")
        assert page.input_value("#brightnessValue") == "0"
        assert len(page.evaluate("refsOf(cur)")) == 2
        page.locator("#load").set_input_files(root / "config.json")
        idle()
        assert page.evaluate("Array.from(dst.p)") == expected
        save("#export", "out.zip")
        with ZipFile(root / "out.zip") as result:
            assert exported_pixels(result.read(egg)) == expected
        project.update(v=5, mode="nearShade", tone={"brightness": 14})
        for r in project["rows"]:
            r["tune"] = {}
        (root / "old.json").write_text(json.dumps(project), encoding="utf-8")
        page.locator("#load").set_input_files(root / "old.json")
        idle()
        assert page.is_checked("#toneOn") and page.is_checked("#near") and page.is_checked("#preserve")
        assert page.input_value("#brightnessValue") == "14"
        br.close()
        assert not errors, errors


if __name__ == "__main__":
    test_controls()
    print("Passed: demo, padded grids, egg selection, combined controls and v6 export.")
