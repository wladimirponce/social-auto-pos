#!/usr/bin/env python3
"""
Publicador automático 100% desatendido vía Meta Graph API (v21.0).
Publica sin intervención manual:
  1. Instagram Feed (foto 1080x1350 + caption con CTA de palabra clave)
  2. Instagram Story (foto 1080x1920)
  3. Facebook Fan Page (foto 1080x1350 + caption)
  4. Facebook 1er Comentario (link directo clickeable con UTM a mypos.cl o solovende.cl)

100% Python stdlib (cero dependencias externas).
"""

import argparse
import json
import os
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
GRAPH_BASE = "https://graph.facebook.com/v21.0"


def load_dotenv(env_path: Path) -> None:
    if not env_path.exists():
        return
    for raw in env_path.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        k, v = line.split("=", 1)
        k = k.strip()
        v = v.strip().strip('"').strip("'")
        if k and k not in os.environ:
            os.environ[k] = v


def graph_post(endpoint: str, payload: dict) -> dict:
    url = f"{GRAPH_BASE}/{endpoint.lstrip('/')}"
    data = urllib.parse.urlencode(payload).encode("utf-8")
    req = urllib.request.Request(url, data=data, method="POST")
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            return json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        body = e.read().decode("utf-8", errors="ignore")
        raise RuntimeError(f"Meta Graph API HTTP {e.code} en {endpoint}: {body}") from e


def graph_get(endpoint: str, params: dict) -> dict:
    qs = urllib.parse.urlencode(params)
    url = f"{GRAPH_BASE}/{endpoint.lstrip('/')}?{qs}"
    try:
        with urllib.request.urlopen(url, timeout=30) as resp:
            return json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        body = e.read().decode("utf-8", errors="ignore")
        raise RuntimeError(f"Meta Graph API GET HTTP {e.code} en {endpoint}: {body}") from e


def wait_ig_container(creation_id: str, token: str, max_tries: int = 12) -> None:
    for _ in range(max_tries):
        res = graph_get(creation_id, {"fields": "status_code", "access_token": token})
        status = res.get("status_code", "")
        if status == "FINISHED":
            return
        if status in ("ERROR", "EXPIRED"):
            raise RuntimeError(f"Contenedor IG {creation_id} falló con estado: {status}")
        time.sleep(3)


def publish_ig_feed(ig_user_id: str, token: str, image_url: str, caption: str) -> str:
    created = graph_post(
        f"{ig_user_id}/media",
        {
            "image_url": image_url,
            "caption": caption,
            "access_token": token,
        },
    )
    creation_id = created["id"]
    wait_ig_container(creation_id, token)
    published = graph_post(
        f"{ig_user_id}/media_publish",
        {"creation_id": creation_id, "access_token": token},
    )
    return published["id"]


def publish_ig_story(ig_user_id: str, token: str, image_url: str) -> str:
    created = graph_post(
        f"{ig_user_id}/media",
        {
            "image_url": image_url,
            "media_type": "STORIES",
            "access_token": token,
        },
    )
    creation_id = created["id"]
    wait_ig_container(creation_id, token)
    published = graph_post(
        f"{ig_user_id}/media_publish",
        {"creation_id": creation_id, "access_token": token},
    )
    return published["id"]


def publish_fb_post_with_comment(
    fb_page_id: str, token: str, image_url: str, caption: str, first_comment: str
) -> tuple[str, str]:
    photo = graph_post(
        f"{fb_page_id}/photos",
        {
            "url": image_url,
            "caption": caption,
            "published": "true",
            "access_token": token,
        },
    )
    post_id = photo.get("post_id") or photo["id"]
    comment = graph_post(
        f"{post_id}/comments",
        {
            "message": first_comment,
            "access_token": token,
        },
    )
    return post_id, comment["id"]


def main() -> None:
    parser = argparse.ArgumentParser(description="Publica en IG + FB vía Meta Graph API.")
    parser.add_argument("--brand", required=True, choices=["mypos", "solovende"])
    parser.add_argument("--dry-run", action="store_true", help="Simula sin llamar a Meta API")
    parser.add_argument("--skip-story", action="store_true", help="Omitir Story de IG")
    parser.add_argument("--skip-fb", action="store_true", help="Omitir publicación en Facebook")
    args = parser.parse_args()

    load_dotenv(ROOT / ".env")

    prefix = args.brand.upper()
    ig_user_id = os.environ.get(f"{prefix}_IG_USER_ID", "").strip()
    fb_page_id = os.environ.get(f"{prefix}_FB_PAGE_ID", "").strip()
    access_token = os.environ.get(f"{prefix}_ACCESS_TOKEN", "").strip()
    base_url = os.environ.get("PUBLIC_IMAGE_BASE_URL", "").strip().rstrip("/")

    post_dir = ROOT / "public" / "latest" / args.brand
    meta_path = post_dir / "post.json"
    if not meta_path.exists():
        raise FileNotFoundError(
            f"No existe {meta_path}. Ejecuta primero: python scripts/generate_post.py --brand {args.brand}"
        )

    post = json.loads(meta_path.read_text(encoding="utf-8"))
    cache_bust = int(time.time())
    feed_url = f"{base_url}/{args.brand}/feed.png?v={cache_bust}" if base_url else f"<PUBLIC_IMAGE_BASE_URL>/{args.brand}/feed.png"
    story_url = f"{base_url}/{args.brand}/story.png?v={cache_bust}" if base_url else f"<PUBLIC_IMAGE_BASE_URL>/{args.brand}/story.png"

    print(f"=== PUBLICACIÓN AUTOMÁTICA: {prefix} ({post['id']} · {post['day_label']}) ===")
    print(f"Feed URL : {feed_url}")
    print(f"Story URL: {story_url}")
    print(f"Palabra  : {post['keyword']}")
    print(f"Link FB  : {post['fb_first_comment']}")

    if args.dry_run:
        print("[DRY-RUN] Simulación exitosa. No se llamó a Meta Graph API.")
        return

    missing = []
    if not ig_user_id:
        missing.append(f"{prefix}_IG_USER_ID")
    if not fb_page_id and not args.skip_fb:
        missing.append(f"{prefix}_FB_PAGE_ID")
    if not access_token:
        missing.append(f"{prefix}_ACCESS_TOKEN")
    if not base_url:
        missing.append("PUBLIC_IMAGE_BASE_URL")
    if missing:
        print(f"[ERROR] Faltan variables de entorno/secrets: {', '.join(missing)}", file=sys.stderr)
        sys.exit(1)

    ig_feed_id = publish_ig_feed(ig_user_id, access_token, feed_url, post["caption"])
    print(f"[OK] Instagram Feed publicado -> ID: {ig_feed_id}")

    if not args.skip_story:
        ig_story_id = publish_ig_story(ig_user_id, access_token, story_url)
        print(f"[OK] Instagram Story publicada -> ID: {ig_story_id}")

    if not args.skip_fb:
        fb_post_id, fb_comment_id = publish_fb_post_with_comment(
            fb_page_id, access_token, feed_url, post["caption"], post["fb_first_comment"]
        )
        print(f"[OK] Facebook Post publicado -> ID: {fb_post_id}")
        print(f"[OK] Facebook 1er Comentario (link venta) -> ID: {fb_comment_id}")


if __name__ == "__main__":
    main()
