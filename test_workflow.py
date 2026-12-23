"""Exercise palette selection, painting and export with generated files only."""

from pathlib import Path
import json
import struct
import tempfile
from zipfile import ZipFile
import zlib

from playwright.sync_api import sync_playwright
from test_preview import chunk


def rgba(*pixels):
    header = struct.pack(">IIBBBBB", len(pixels), 1, 8, 6, 0, 0, 0)
    scanline = b"\0" + b"".join(bytes(color) for color in pixels)
    return (bytes.fromhex("89504e470d0a1a0a") + chunk(b"IHDR", header)
            + chunk(b"IDAT", zlib.compress(scanline)) + chunk(b"IEND", b""))


def exported_pixels(data):
    """The app writes unfiltered 8-bit RGBA scanlines."""
    assert data[:8] == bytes.fromhex("89504e470d0a1a0a")
    pos = 8
    compressed = bytearray()
    while pos < len(data):
        size, kind = struct.unpack_from(">I4s", data, pos)
        if kind == b"IDAT":
            compressed.extend(data[pos + 8:pos + 8 + size])
        pos += size + 12
    row = zlib.decompress(compressed)
    assert row[0] == 0
    return list(row[1:])


def test_workflow():
    with tempfile.TemporaryDirectory() as tmp, sync_playwright() as playwright:
        root = Path(tmp)
        target = "assets/minecraft/textures/item/tools/test_3d.png"
        other = "assets/minecraft/textures/item/tools/other_3d.png"
        pixels = [(21, 50, 24, 255), (225, 50, 52, 127), (9, 15, 31, 0)]
        original = rgba(*pixels)
        green, red = (20, 50, 22, 255), (222, 50, 51, 255)
        with ZipFile(root / "source.zip", "w") as pack:
            pack.writestr(target, original)
            pack.writestr(other, original)
            pack.writestr("pack.mcmeta", "{}")
        with ZipFile(root / "palette.zip", "w") as pack:
            pack.writestr("assets/minecraft/textures/item/test.png", rgba(green))
            pack.writestr("assets/minecraft/textures/item/extra.png", rgba(red, green))

        browser = playwright.chromium.launch(channel="chrome", headless=True)
        page = browser.new_page()
        page.set_default_timeout(7000)
        errors = []
        page.on("pageerror", lambda exc: errors.append(str(exc)))
        page.goto(Path(__file__).with_name("PaletteForge.html").resolve().as_uri())

        def idle():
            page.locator("body:not(.busy)").wait_for()

        def download(selector, name):
            with page.expect_download() as result:
                page.locator(selector).click()
            result.value.save_as(root / name)
            idle()

        page.locator("#a").set_input_files(root / "source.zip")
        idle()
        page.locator("#b").set_input_files(root / "palette.zip")
        idle()
        assert page.is_checked("#preserve") and not page.is_checked("#near")
        assert page.evaluate("cur.n") == target
        assert page.evaluate("rows.filter(row => row.on).length") == 1
        # Reusing a visible row must still refresh its selection and filter.
        assert page.evaluate("""() => {
            const file=document.querySelector('.file.on'),box=file.querySelector('input');
            box.click();
            if(cur.on||file!==document.querySelector('.file.on'))return false;
            box.click();
            $('filter').value='yes';list();
            const ok=$('list').childElementCount===1&&file.isConnected&&box.checked;
            $('filter').value='';list();return ok
        }""")
        # Concurrent decodes should share work, but two packs with the same
        # path must retain independent image bytes. Failed reads are retried.
        assert page.evaluate("""async() => {
            const name=cur.n;
            const source=await A.files.get(name).read();
            const sample=await B.files.get(cur.ref).read();
            let reads=0;
            const pack={files:new Map([[name,{read:async()=>{reads++;return source}}]])};
            const other={files:new Map([[name,{read:async()=>sample}]])};
            const [one,two]=await Promise.all([readImg(pack,name),readImg(pack,name)]);
            const three=await readImg(other,name);
            if(reads!==1||one!==two||one.w!==3||three.w!==1)return false;
            let tries=0;
            pack.files.set('retry',{read:async()=>++tries===1?u8(4):source});
            try{await readImg(pack,'retry');return false}catch{}
            return (await readImg(pack,'retry')).w===3&&tries===2
        }""")
        page.uncheck("#preserve")
        page.locator("#choose").click()
        page.locator("#find").fill("extra")
        page.locator("#matches input").check()
        page.locator("#acceptRefs").click()
        idle()
        assert page.locator("#palette button").count() == 2
        expected = [*green, *red[:3], 127, *pixels[2]]
        assert page.evaluate("Array.from(dst.p)") == expected

        # Cached previews must track all settings affecting the intermediate
        # colors. Compare with the fresh pipeline used by file exports.
        assert page.evaluate("""() => {
            const tune=cur.tune,skip=cur.skip,grad=cur.grad;
            try{
                for(const channel of ['light','both','palette','chroma']){
                    cur.grad='on';cur.skip=channel==='light'?[]:[colors[1][0]];
                    for(const brightness of [0,25,-15]){
                        cur.tune={channel,toneOn:true,brightness,strength:65,axis:'x'};
                        update();
                        const fresh=recolor(src,colors,cur);
                        if(dst.diff!==fresh.diff||dst.changed!==fresh.changed||
                           !fresh.p.every((b,i)=>dst.p[i]===b))return false
                    }
                }
                return true
            }finally{cur.tune=tune;cur.skip=skip;cur.grad=grad;update()}
        }""")
        page.locator("#penTab").click()
        page.locator('[data-act="keep"]').click()
        box = page.locator("#after").bounding_box()
        page.mouse.move(box["x"] + box["width"] / 6, box["y"] + box["height"] / 2)
        page.mouse.down()
        page.mouse.move(box["x"] + box["width"] / 2, box["y"] + box["height"] / 2)
        page.mouse.up()
        assert page.evaluate("Object.keys(cur.pix).length") == 2
        page.locator("#undo").click()
        assert page.evaluate("Object.keys(cur.pix).length") == 0
        page.locator("#mask").check()
        page.locator("#after").click(position={"x": 2, "y": 2})
        expected[:4] = pixels[0]
        assert page.evaluate("""() => {
            const before=JSON.stringify(cur.pix),oldAct=act;
            setAct('clear');edit(0,-1);
            if(cur.pix[0]!==undefined)return false;
            $('undo').click();
            setAct(oldAct);
            if(JSON.stringify(cur.pix)!==before)return false;
            $('reset').click();
            if(Object.keys(cur.pix).length)return false;
            $('undo').click();
            return JSON.stringify(cur.pix)===before
        }""")

        page.locator(".settings summary").click()
        download("#save", "settings.json")
        assert json.loads((root / "settings.json").read_text("utf-8"))["v"] == 9
        page.locator("#auto").click()
        idle()
        assert page.locator("#palette button").count() == 1
        page.locator("#load").set_input_files(root / "settings.json")
        idle()
        assert page.locator("#palette button").count() == 2
        assert page.evaluate("Array.from(dst.p)") == expected
        download("#png", "result.png")
        assert exported_pixels((root / "result.png").read_bytes()) == expected
        download("#export", "result.zip")
        with ZipFile(root / "result.zip") as result:
            assert result.testzip() is None
            assert exported_pixels(result.read(target)) == expected
            assert result.read(other) == original
            assert result.read("pack.mcmeta") == b"{}"
        browser.close()
        assert not errors, errors


if __name__ == "__main__":
    test_workflow()
    print("Passed: matching, palette union, stroke undo, settings, alpha and exports.")
