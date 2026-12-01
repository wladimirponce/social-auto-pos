#!/usr/bin/env python3
"""
Generador automático de gráficas (Feed 1080x1350 y Story 1080x1920)
para MyPOS.cl y SoloVende.cl — 100% Python stdlib + Chrome/Edge headless ($0 costo).
"""

import argparse
import datetime
import html
import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

THEMES = {
    "mypos": {
        "brand_name": "MyPOS.cl",
        "brand_tag": "POS Inteligente + IA · Chile",
        "bg_start": "#0B1220",
        "bg_end": "#13223F",
        "accent": "#3B82F6",
        "accent_soft": "rgba(59, 130, 246, 0.16)",
        "accent_border": "rgba(96, 165, 250, 0.45)",
        "highlight": "#38BDF8",
        "cta_bg": "#2563EB",
        "cta_text": "#FFFFFF",
        "footer_url": "www.mypos.cl",
        "footer_right": "Desde $19.990 + IVA/mes",
    },
    "solovende": {
        "brand_name": "SoloVende.cl",
        "brand_tag": "POS + Boleta SII + Offline · Chile",
        "bg_start": "#062019",
        "bg_end": "#0B3529",
        "accent": "#10B981",
        "accent_soft": "rgba(16, 185, 129, 0.18)",
        "accent_border": "rgba(52, 211, 153, 0.45)",
        "highlight": "#34D399",
        "cta_bg": "#10B981",
        "cta_text": "#042016",
        "footer_url": "www.solovende.cl",
        "footer_right": "30 días GRATIS · $10.000 + IVA/mes",
    },
}


def find_browser() -> str:
    candidates = [
        os.environ.get("CHROME_BIN", ""),
        r"C:\Program Files\Google\Chrome\Application\chrome.exe",
        r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
        r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
        r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
        shutil.which("google-chrome") or "",
        shutil.which("chromium-browser") or "",
        shutil.which("chromium") or "",
        shutil.which("msedge") or "",
    ]
    for path in candidates:
        if path and Path(path).exists():
            return path
    raise RuntimeError(
        "No se encontró Chrome/Chromium/Edge para renderizar las gráficas."
    )


def build_html(brand: str, post: dict, variant: str) -> str:
    t = THEMES[brand]
    is_story = variant == "story"
    width = 1080
    height = 1920 if is_story else 1350

    bullets_html = "\n".join(
        f"""
        <div class="bullet">
          <div class="check">✓</div>
          <div class="bullet-text">{html.escape(b)}</div>
        </div>
        """
        for b in post["bullets"]
    )

    rows_html = []
    for label, val, tone in post["card_rows"]:
        tone_cls = f"val-{tone}"
        rows_html.append(
            f"""
            <div class="card-row">
              <span class="row-label">{html.escape(label)}</span>
              <span class="row-val {tone_cls}">{html.escape(val)}</span>
            </div>
            """
        )
    rows_str = "\n".join(rows_html)

    story_extra = ""
    if is_story:
        story_extra = f"""
        <div class="story-link-hint">
          <div class="story-pill">🔗 Link directo en bio y por DM: <strong>{html.escape(t['footer_url'])}</strong></div>
        </div>
        """

    return f"""<!DOCTYPE html>
<html lang="es">
<head>
<meta charset="utf-8" />
<style>
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  html, body {{
    width: {width}px;
    height: {height}px;
    overflow: hidden;
    font-family: 'Segoe UI', 'Inter', -apple-system, BlinkMacSystemFont, Roboto, sans-serif;
    background: radial-gradient(circle at 85% 12%, {t['accent_soft']} 0%, transparent 48%),
                linear-gradient(155deg, {t['bg_start']} 0%, {t['bg_end']} 100%);
    color: #F8FAFC;
  }}
  .canvas {{
    width: {width}px;
    height: {height}px;
    padding: {'120px 72px 110px 72px' if is_story else '64px 68px 56px 68px'};
    display: flex;
    flex-direction: column;
    justify-content: space-between;
    position: relative;
  }}
  .glow-orb {{
    position: absolute;
    width: 520px;
    height: 520px;
    border-radius: 50%;
    background: {t['accent']};
    opacity: 0.12;
    filter: blur(110px);
    top: -120px;
    right: -120px;
    pointer-events: none;
  }}
  .top-bar {{
    display: flex;
    justify-content: space-between;
    align-items: center;
    z-index: 2;
  }}
  .brand-pill {{
    display: inline-flex;
    align-items: center;
    gap: 14px;
    background: rgba(255, 255, 255, 0.06);
    border: 1px solid rgba(255, 255, 255, 0.14);
    padding: 14px 26px;
    border-radius: 999px;
  }}
  .brand-dot {{
    width: 14px;
    height: 14px;
    border-radius: 50%;
    background: {t['highlight']};
    box-shadow: 0 0 18px {t['highlight']};
  }}
  .brand-name {{
    font-size: 28px;
    font-weight: 800;
    letter-spacing: -0.3px;
    color: #FFFFFF;
  }}
  .badge {{
    font-size: 20px;
    font-weight: 700;
    letter-spacing: 1.2px;
    color: {t['highlight']};
    background: {t['accent_soft']};
    border: 1px solid {t['accent_border']};
    padding: 12px 22px;
    border-radius: 999px;
    text-transform: uppercase;
  }}
  .hero {{
    z-index: 2;
    margin-top: {'36px' if is_story else '18px'};
  }}
  h1 {{
    font-size: {'74px' if is_story else '64px'};
    line-height: 1.07;
    font-weight: 900;
    letter-spacing: -1.8px;
    color: #FFFFFF;
    margin-bottom: 24px;
  }}
  .subheadline {{
    font-size: {'32px' if is_story else '28px'};
    line-height: 1.38;
    color: #CBD5E1;
    font-weight: 500;
  }}
  .card {{
    z-index: 2;
    background: rgba(15, 23, 42, 0.72);
    border: 1.5px solid {t['accent_border']};
    border-radius: 28px;
    padding: {'36px 40px' if is_story else '28px 34px'};
    box-shadow: 0 24px 60px rgba(0, 0, 0, 0.35);
  }}
  .card-header {{
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-bottom: 20px;
    padding-bottom: 16px;
    border-bottom: 1px solid rgba(255,255,255,0.1);
  }}
  .card-title {{
    font-size: 24px;
    font-weight: 800;
    color: {t['highlight']};
    letter-spacing: 0.3px;
  }}
  .card-status {{
    font-size: 18px;
    font-weight: 700;
    color: #94A3B8;
  }}
  .card-row {{
    display: flex;
    justify-content: space-between;
    align-items: center;
    padding: {'16px 0' if is_story else '12px 0'};
    border-bottom: 1px solid rgba(255,255,255,0.06);
  }}
  .card-row:last-child {{
    border-bottom: none;
    padding-bottom: 0;
  }}
  .row-label {{
    font-size: 26px;
    color: #CBD5E1;
    font-weight: 500;
  }}
  .row-val {{
    font-size: 28px;
    font-weight: 800;
  }}
  .val-ok {{ color: #34D399; }}
  .val-warn {{ color: #FBBF24; }}
  .val-neutral {{ color: #F8FAFC; }}
  .bullets {{
    z-index: 2;
    display: flex;
    flex-direction: column;
    gap: {'20px' if is_story else '14px'};
  }}
  .bullet {{
    display: flex;
    align-items: flex-start;
    gap: 18px;
  }}
  .check {{
    width: 36px;
    height: 36px;
    min-width: 36px;
    border-radius: 10px;
    background: {t['accent_soft']};
    border: 1px solid {t['accent_border']};
    color: {t['highlight']};
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 22px;
    font-weight: 900;
    margin-top: 2px;
  }}
  .bullet-text {{
    font-size: {'28px' if is_story else '25px'};
    line-height: 1.32;
    color: #E2E8F0;
    font-weight: 600;
  }}
  .cta-box {{
    z-index: 2;
    background: {t['cta_bg']};
    color: {t['cta_text']};
    border-radius: 22px;
    padding: {'30px 34px' if is_story else '24px 30px'};
    text-align: center;
    box-shadow: 0 14px 40px rgba(0,0,0,0.3);
  }}
  .cta-text {{
    font-size: {'32px' if is_story else '28px'};
    font-weight: 900;
    letter-spacing: -0.3px;
  }}
  .story-link-hint {{
    z-index: 2;
    text-align: center;
    margin-top: -10px;
  }}
  .story-pill {{
    display: inline-block;
    background: rgba(255,255,255,0.1);
    border: 1px solid rgba(255,255,255,0.2);
    padding: 16px 32px;
    border-radius: 999px;
    font-size: 25px;
    color: #F8FAFC;
  }}
  .footer {{
    z-index: 2;
    display: flex;
    justify-content: space-between;
    align-items: center;
    padding-top: 18px;
    border-top: 1px solid rgba(255,255,255,0.12);
    font-size: 23px;
    font-weight: 700;
    color: #94A3B8;
  }}
  .footer-url {{
    color: #FFFFFF;
    font-weight: 800;
  }}
</style>
</head>
<body>
  <div class="canvas">
    <div class="glow-orb"></div>
    <div class="top-bar">
      <div class="brand-pill">
        <div class="brand-dot"></div>
        <span class="brand-name">{html.escape(t['brand_name'])}</span>
      </div>
      <div class="badge">{html.escape(post['badge'])}</div>
    </div>

    <div class="hero">
      <h1>{html.escape(post['headline'])}</h1>
      <p class="subheadline">{html.escape(post['subheadline'])}</p>
    </div>

    <div class="card">
      <div class="card-header">
        <span class="card-title">{html.escape(post['card_title'])}</span>
        <span class="card-status">● En vivo · Chile</span>
      </div>
      {rows_str}
    </div>

    <div class="bullets">
      {bullets_html}
    </div>

    <div class="cta-box">
      <div class="cta-text">👉 {html.escape(post['cta_banner'])}</div>
    </div>

    {story_extra}

    <div class="footer">
      <span class="footer-url">{html.escape(t['footer_url'])}</span>
      <span>{html.escape(t['footer_right'])}</span>
    </div>
  </div>
</body>
</html>"""


def render_png(browser: str, html_str: str, out_path: Path, width: int, height: int) -> None:
    out_path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile("w", suffix=".html", delete=False, encoding="utf-8") as tmp:
        tmp.write(html_str)
        tmp_path = Path(tmp.name)

    try:
        cmd = [
            browser,
            "--headless=new",
            "--disable-gpu",
            "--hide-scrollbars",
            "--force-device-scale-factor=1",
            f"--window-size={width},{height}",
            f"--screenshot={out_path}",
            tmp_path.as_uri(),
        ]
        if os.name != "nt":
            cmd.insert(2, "--no-sandbox")
        res = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
        if res.returncode != 0 or not out_path.exists():
            raise RuntimeError(f"Error renderizando {out_path}: {res.stderr}")
    finally:
        tmp_path.unlink(missing_ok=True)


def select_post(posts: list[dict], day_index: int | None) -> dict:
    if day_index is not None:
        return posts[day_index % len(posts)]
    # Rota automáticamente según el día de la semana (0=Lunes .. 6=Domingo) en hora Chile (UTC-3)
    chile_now = datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=-3)))
    return posts[chile_now.weekday() % len(posts)]


def main() -> None:
    parser = argparse.ArgumentParser(description="Genera gráficas Feed y Story para mypos o solovende.")
    parser.add_argument("--brand", required=True, choices=["mypos", "solovende"])
    parser.add_argument("--day-index", type=int, default=None, help="0=Lunes .. 6=Domingo (opcional)")
    parser.add_argument("--out-dir", type=str, default=None, help="Carpeta de salida")
    args = parser.parse_args()

    content_path = ROOT / "content" / f"{args.brand}.json"
    posts = json.loads(content_path.read_text(encoding="utf-8"))
    post = select_post(posts, args.day_index)

    out_dir = Path(args.out_dir) if args.out_dir else (ROOT / "public" / "latest" / args.brand)
    out_dir.mkdir(parents=True, exist_ok=True)

    browser = find_browser()
    feed_path = out_dir / "feed.png"
    story_path = out_dir / "story.png"

    render_png(browser, build_html(args.brand, post, "feed"), feed_path, 1080, 1350)
    render_png(browser, build_html(args.brand, post, "story"), story_path, 1080, 1920)

    meta_path = out_dir / "post.json"
    meta_path.write_text(json.dumps(post, ensure_ascii=False, indent=2), encoding="utf-8")

    print(f"[OK] {args.brand.upper()} -> {post['id']} ({post['day_label']})")
    print(f"     Feed : {feed_path}")
    print(f"     Story: {story_path}")
    print(f"     Meta : {meta_path}")


if __name__ == "__main__":
    main()
