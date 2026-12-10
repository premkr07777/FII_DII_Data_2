"""Fill the HTML template with data and export PNG."""
import datetime as dt, pathlib
from playwright.sync_api import sync_playwright
import config

def fmt(v):
    return f"{v:,.2f}"          # 3412.23 -> 3,412.23 ; -654.44 -> -654.44

def build_html(data):
    base = pathlib.Path(__file__).parent / "templates" / config.ACTIVE_TEMPLATE
    html = (base / "template.html").read_text(encoding="utf-8")
    d = dt.datetime.strptime(data["date"], "%d-%b-%Y")
    values = {
        "DATE": d.strftime("%d %B-%Y").upper(),          # 09 DECEMBER-2026
        "DII_BUY": fmt(data["DII"]) if data["DII"] >= 0 else "",
        "DII_SELL": fmt(data["DII"]) if data["DII"] < 0 else "",
        "FII_BUY": fmt(data["FII"]) if data["FII"] >= 0 else "",
        "FII_SELL": fmt(data["FII"]) if data["FII"] < 0 else "",
        "NET": fmt(data["NET"]),
        "BASE": base.resolve().as_uri(),
    }
    for k, v in values.items():
        html = html.replace("{{" + k + "}}", v)
    return html, base, d

def render(data):
    html, base, d = build_html(data)
    tmp = base / "_rendered.html"
    tmp.write_text(html, encoding="utf-8")
    out_dir = pathlib.Path(config.OUTPUT_DIR); out_dir.mkdir(exist_ok=True)
    out = out_dir / f"FII_DII_{d:%Y-%m-%d}.png"
    with sync_playwright() as p:
        b = p.chromium.launch()
        pg = b.new_page(viewport={"width": config.CANVAS, "height": config.CANVAS},
                        device_scale_factor=config.SCALE)
        pg.goto(tmp.resolve().as_uri())
        pg.wait_for_load_state("networkidle")
        pg.screenshot(path=str(out))
        b.close()
    tmp.unlink()
    return out
