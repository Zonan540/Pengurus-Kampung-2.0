"""Hash dunia ikut seed untuk bukti dunia lama (60 kelab) tidak berubah. python3 tools/world_hash.py <seed...>  (PK_DEV=1 python3 tools/build.py dahulu)"""
import asyncio, sys, json, hashlib
from pathlib import Path
from playwright.async_api import async_playwright
URL = "file://" + str(Path(__file__).resolve().parent.parent / "public/index.html")
async def main():
    seeds = [int(x) for x in sys.argv[1:]] or [5, 12, 77]
    out = {}
    async with async_playwright() as p:
        b = await p.chromium.launch()
        for s in seeds:
            pg = await b.new_page(); await pg.goto(f"{URL}?seed={s}" + ("&world=3" if "W3" in __import__("os").environ else "")); await pg.wait_for_timeout(900)
            j = await pg.evaluate("()=>{ACT.newfromtitle();return JSON.stringify(S)}")
            out[s] = hashlib.sha256(j.replace('"sv":22','"sv":21').encode()).hexdigest()[:16]; await pg.close()
        await b.close()
    print(json.dumps(out))
asyncio.run(main())
