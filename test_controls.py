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
        page.wait_for_function("document.querySelector('.file.on canvas').width > 1")
        page.locator(".colorTile input").first.click()
        assert page.evaluate("cur.skip.length") == 1
        page.locator(".colorTile.omit input").click()
        assert page.evaluate("cur.skip.length") == 0
        page.locator("#refChips button").first.click()
        idle()
        assert page.evaluate("refsOf(cur)") == []
        page.click("#undoRef")
        idle()
        assert page.evaluate("refsOf(cur)") == [base + "item/creeper_spawn_egg.png"]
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
        page.check("#symmetric")
        page.select_option("#channel", "both")
        page.locator(".colorTile input").first.click()
        expected = page.evaluate("Array.from(dst.p)")
        page.click(".settings summary")
        save("#save", "config.json")
        project = json.loads((root / "config.json").read_text("utf-8"))
        assert project["v"] == 8 and project["rows"][0]["tune"]["brightness"] == 25
        page.click("#inheritAll")
        assert page.input_value("#brightnessValue") == "0"
        assert len(page.evaluate("refsOf(cur)")) == 2
        page.locator("#load").set_input_files(root / "config.json")
        idle()
        assert page.evaluate("Array.from(dst.p)") == expected
        page.click("#forOne")
        assert page.input_value("#channel") == "both"
        assert page.is_checked("#symmetric") and page.is_checked("#separate")
        assert page.evaluate("cur.skip.length") == 1
        save("#export", "out.zip")
        with ZipFile(root / "out.zip") as result:
            assert exported_pixels(result.read(egg)) == expected
        # In v7 a checked global gradient was dormant on adjust-only rows.
        project.update(v=7, mode="adjust", gradient=True)
        project.pop("channel")
        project["rows"][0]["tune"].pop("channel")
        project["rows"][1]["mode"] = "exact"
        (root / "v7.json").write_text(json.dumps(project), encoding="utf-8")
        page.locator("#load").set_input_files(root / "v7.json")
        idle()
        assert page.evaluate("!gradientOn(rows[0]) && gradientOn(rows[1])")
        assert page.evaluate("gradientKind(rows[1])") == "palette"
        project["rows"][1]["mode"] = ""
        project.update(v=5, mode="nearShade", tone={"brightness": 14})
        for r in project["rows"]:
            r["tune"] = {}
        (root / "old.json").write_text(json.dumps(project), encoding="utf-8")
        page.locator("#load").set_input_files(root / "old.json")
        idle()
        assert page.is_checked("#toneOn") and page.is_checked("#near") and page.is_checked("#preserve")
        assert page.input_value("#brightnessValue") == "14"
        assert not page.is_checked("#separate")
        assert page.evaluate("""() => {
          const pal=palette({p:new Uint8Array([30,30,30,255,100,100,100,255,210,210,210,255])});
          const r={mode:'exact',grad:'on',pix:{},tune:{dot:1,minimum:2,strength:90,toneOn:false}};
          for(let axis of ['x','y']){
            const p=new Uint8Array(28);
            for(let i=1;i<=5;i++){put(p,i,0x646464);p[4*i+3]=255}
            const im={w:axis==='x'?7:1,h:axis==='x'?1:7,p};
            const apply=symmetric=>{
              const out=recolor(im,pal,{...r,tune:{...r.tune,axis,symmetric}});
              return Array.from({length:7},(_,i)=>rgb(out.p,i))
            };
            const a=apply(true),b=apply(false);
            if(a[1]===a[3]||a[1]!==a[5]||a[2]!==a[4]||b[1]===b[5])return false;
            put(p,5,0xd2d2d2);
            // Differences in the highlight do not invalidate the silhouette.
            if(String(apply(true))===String(apply(false))||apply(true)[5]!==0xd2d2d2)return false
          }
          return true
        }""")

        # Direct gradients work on a single color, even without a palette.
        assert page.evaluate("""() => {
          function image(w,h,colors){
            const p=new Uint8Array(w*h*4);
            colors.forEach((c,i)=>{if(c!==null){put(p,i,c);p[i*4+3]=191}});
            return {w,h,p}
          }
          const c=0x936861,im=image(5,1,Array(5).fill(c));
          const apply=(channel,src=im,opts={},pix={})=>recolor(src,[],{mode:'adjust',grad:'on',pix,
            tune:{dot:1,minimum:2,strength:60,axis:'x',toneOn:false,channel,...opts}});
          const light=apply('light'),sat=apply('chroma'),mix=apply('both');
          const read=(out,i)=>lab(rgb(out.p,i)),ch=t=>Math.hypot(t[1],t[2]);
          if(read(light,0)[0]-read(light,4)[0]<.15)return false;
          if(Math.abs(ch(read(light,0))-ch(read(light,4)))>.005)return false;
          if(Math.abs(read(sat,0)[0]-read(sat,4)[0])>.005)return false;
          if(ch(read(sat,0))-ch(read(sat,4))<.035)return false;
          if(rgb(mix.p,0)===rgb(sat.p,0)||rgb(mix.p,0)===rgb(light.p,0))return false;
          if(apply('chroma',image(5,1,Array(5).fill(0x999999))).changed)return false;
          if(apply('both',im,{strength:0}).changed)return false;
          if(rgb(apply('light',im,{reverse:true}).p,0)!==rgb(light.p,4))return false;
          const manual=apply('light',im,{}, {0:'keep',1:0x123456});
          if(rgb(manual.p,0)!==c||rgb(manual.p,1)!==0x123456||manual.p[3]!==191)return false;
          const uv=image(10,1,[c,c,c,null,null,c,c,c,c,c]);
          const mirrored=apply('light',uv,{symmetric:true});
          if(!mirrored.axes.x||rgb(mirrored.p,0)!==rgb(mirrored.p,2)||
             rgb(mirrored.p,5)!==rgb(mirrored.p,9)||mirrored.p[15])return false;
          const odd=image(4,2,[c,c,c,c,c,null,null,null]);
          if(apply('light',odd,{symmetric:true}).axes.x)return false;
          const sheet=image(6,1,Array(6).fill(c));sheet.fw=3;sheet.fh=1;
          const frames=apply('light',sheet,{symmetric:true});
          return rgb(frames.p,0)===rgb(frames.p,3)&&rgb(frames.p,1)===rgb(frames.p,4)
            &&rgb(frames.p,0)!==rgb(frames.p,1)
        }""")
        # An arbitrary untitled image must benefit from local-color matching.
        assert page.evaluate("""() => {
          const im={w:4,h:1,p:new Uint8Array([90,90,90,255,115,115,115,255,
            90,90,90,255,116,96,70,255])};
          const colors=palette({p:new Uint8Array([116,96,70,255,143,143,143,255])});
          const r={mode:'shade',pix:{},grad:'off',tune:{toneOn:false,separate:true}};
          const on=recolor(im,colors,r),off=recolor(im,colors,{...r,tune:{toneOn:false,separate:false}});
          if(!on.adjusted||rgb(on.p,1)===rgb(off.p,1)||rgb(on.p,3)!==0x746046)return false;
          colors.material={source:()=>0,target:c=>+(c===0x746046)};
          if(rgb(recolor(im,colors,r).p,3)!==0x746046)return false;
          r.mode='nearShade';r.tune.limit=1;
          return !recolor(im,colors,r).diff
        }""")

        # An item ID connects differently named resources in two mod packs.
        for kind in ("original", "sample"):
            with ZipFile(root / (kind + ".zip"), "w") as pack:
                def model(part):
                    name = kind + "_" + part
                    pack.writestr("assets/demo/models/item/" + name + ".json",
                                  json.dumps({"textures": {"layer0": "demo:item/" + name}}))
                    pack.writestr("assets/demo/textures/item/" + name + ".png", original)
                    return {"type": "minecraft:model", "model": "demo:item/" + name}

                item = {"type": "minecraft:select", "property": "minecraft:display_context",
                        "cases": [{"when": ["gui", "ground"], "model": model("a")}],
                        "fallback": model("b")}
                pack.writestr("assets/demo/items/device.json", json.dumps({"model": item}))
                if kind == "original":
                    pack.writestr(base + "item/bed/black_bed.png", original)
                    for material in ("iron", "copper"):
                        head = (222, 101, 45, 255) if material == "copper" else (220, 220, 220, 255)
                        pack.writestr(base + "item/tools/" + material + "_spear_3d.png",
                                      rgba(head, (77, 46, 13, 255), (88, 63, 23, 255)))
                else:
                    pack.writestr("textures/items/bed_black.png", original)
                    pack.writestr(base + "item/stick.png", rgba((101, 83, 37, 255)))
                    for name in ("copper_spear", "copper_spear_in_hand", "copper_axe", "iron_axe"):
                        pack.writestr(base + "item/" + name + ".png",
                                      rgba((79, 44, 13, 255), (101, 83, 37, 255)))
        page.on("dialog", lambda dialog: dialog.accept())
        for key, file in (("#a", "original.zip"), ("#b", "sample.zip")):
            page.locator(key).set_input_files(root / file)
            idle()
        assert page.evaluate("rows.filter(r=>r.n.includes('assets/demo/')).map(r=>stem(r.ref))") == [
            "sample_a", "sample_b"]
        assert page.evaluate("rows.find(r=>stem(r.n)==='black_bed').ref") == "textures/items/bed_black.png"
        page.evaluate("select(rows.find(r=>stem(r.n)==='copper_spear_3d'))")
        page.uncheck("#gradient")
        page.check("#separate")
        page.uncheck("#preserve")
        page.uncheck("#near")
        page.uncheck("#toneOn")
        # The first pixel is nearly exact. Only the ambiguous second shade
        # should be steered toward the shared handle sample.
        assert page.evaluate("rgb(dst.p,1)") == 0x4F2C0D
        assert page.evaluate("rgb(dst.p,2)") == 0x655325
        page.uncheck("#separate")
        assert page.evaluate("rgb(dst.p,1)") == 0x4F2C0D
        assert page.evaluate("rgb(dst.p,2)") == 0x4F2C0D
        page.click("#view_both")
        idle()
        assert len(page.evaluate("refsOf(cur)")) == 2
        page.click("#choose")
        page.click("#addMaterial")
        page.wait_for_function("selection.size===3")
        page.click("#addTools")
        page.wait_for_function("selection.size===4")
        page.click("#acceptRefs")
        idle()
        assert len(page.evaluate("refsOf(cur)")) == 4
        br.close()
        assert not errors, errors


if __name__ == "__main__":
    test_controls()
    print("Passed: demo, padded grids, egg selection, combined controls and v8 export, symmetry, material boundaries and display variants.")
