#!/usr/bin/env python3
"""Nano Banana (Google Gemini image models): generate, edit and compose images.

Only the Python standard library is used, so the script runs anywhere with Python 3.8+.

Providers
  gemini      Google's Gemini API directly. Needs GEMINI_API_KEY (or GOOGLE_API_KEY).
  openrouter  OpenRouter. Needs OPENROUTER_API_KEY, or a proxy that injects the key
              (as in Claude Code cloud sessions, where openrouter.ai is a connected service).
  auto        (default) gemini if a Gemini key is set, otherwise openrouter.

Examples
  nano_banana.py "a red fox in a snowy forest, watercolor" -a 16:9
  nano_banana.py "remove the background, make it pure white" -i photo.jpg
  nano_banana.py "put the product from image 1 on the table in image 2" -i prod.png -i room.jpg
  nano_banana.py "instagram post announcing 'Black Friday -50%'" -a 4:5 -s 2K -n 3

Prints one JSON object on stdout: {"ok", "provider", "model", "files", "text", ...}.
Exit code 0 on success, 1 on API/usage error, 2 when no image came back.
"""
import argparse
import base64
import json
import mimetypes
import os
import re
import sys
import time
import urllib.error
import urllib.request

# alias -> (Gemini API model id, OpenRouter model id)
MODELS = {
    "pro":   ("gemini-3-pro-image",             "google/gemini-3-pro-image"),
    "nb3":   ("gemini-nano-banana-3",           "google/gemini-nano-banana-3"),
    "nb2.1": ("gemini-nano-banana-2.1",         "google/gemini-nano-banana-2.1"),
    "flash": ("gemini-3.1-flash-image",         "google/gemini-3.1-flash-image"),
    "lite":  ("gemini-3.1-flash-lite-image",    "google/gemini-3.1-flash-lite-image"),
    "v1":    ("gemini-2.5-flash-image",         "google/gemini-2.5-flash-image"),
}
DEFAULT_MODEL = os.environ.get("NANO_BANANA_MODEL", "nb3")
ASPECTS = ["1:1", "2:3", "3:2", "3:4", "4:3", "4:5", "5:4", "9:16", "16:9", "21:9"]
SIZES = ["1K", "2K", "4K"]
GEMINI_BASE = os.environ.get("GEMINI_API_BASE", "https://generativelanguage.googleapis.com/v1beta")
OPENROUTER_BASE = os.environ.get("OPENROUTER_API_BASE", "https://openrouter.ai/api/v1")
EXT = {"image/png": ".png", "image/jpeg": ".jpg", "image/webp": ".webp", "image/gif": ".gif"}


class ApiError(Exception):
    pass


def fail(msg, code=1, **extra):
    print(json.dumps({"ok": False, "error": msg, **extra}, ensure_ascii=False, indent=2))
    sys.exit(code)


def gemini_key():
    return os.environ.get("GEMINI_API_KEY") or os.environ.get("GOOGLE_API_KEY")


def gemini_header_key():
    # Sem variavel de ambiente (ex.: chave salva como segredo de rede, que o proxy
    # injeta no cabecalho), envia um marcador que o proxy substitui.
    return gemini_key() or "proxy-injected"


def resolve_model(name, provider):
    """Accept an alias (pro, flash...) or a full id for the chosen provider."""
    if name in MODELS:
        return MODELS[name][0 if provider == "gemini" else 1]
    if provider == "openrouter" and "/" not in name:
        return "google/" + name
    if provider == "gemini" and name.startswith("google/"):
        return name.split("/", 1)[1]
    return name


def load_image(src):
    """Return (mime, base64) for a local path, an http(s) URL or a data: URL."""
    if src.startswith("data:"):
        m = re.match(r"data:([^;]+);base64,(.*)", src, re.S)
        if not m:
            raise ApiError(f"data URL inválida: {src[:40]}...")
        return m.group(1), m.group(2)
    if re.match(r"https?://", src):
        req = urllib.request.Request(src, headers={"User-Agent": "nano-banana-skill"})
        with urllib.request.urlopen(req, timeout=60) as r:
            data = r.read()
            mime = (r.headers.get_content_type() or "").lower()
        if not mime.startswith("image/"):
            mime = mimetypes.guess_type(src.split("?")[0])[0] or "image/png"
        return mime, base64.b64encode(data).decode()
    path = os.path.expanduser(src)
    if not os.path.isfile(path):
        raise ApiError(f"imagem não encontrada: {src}")
    mime = mimetypes.guess_type(path)[0] or "image/png"
    if mime in ("image/heic", "image/heif"):
        mime = "image/heic"
    with open(path, "rb") as f:
        return mime, base64.b64encode(f.read()).decode()


def post_json(url, body, headers, timeout):
    data = json.dumps(body).encode()
    req = urllib.request.Request(url, data=data, method="POST",
                                 headers={"Content-Type": "application/json", **headers})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return json.load(r)
    except urllib.error.HTTPError as e:
        raw = e.read().decode(errors="replace")
        try:
            j = json.loads(raw)
            msg = (j.get("error") or {}).get("message") or raw
        except ValueError:
            msg = raw
        raise ApiError(f"HTTP {e.code}: {msg[:800]}") from None
    except urllib.error.URLError as e:
        raise ApiError(f"falha de rede: {e.reason}") from None


# ---------------------------------------------------------------- Gemini API
def call_gemini(model, prompt, images, aspect, size, timeout):
    parts = [{"inline_data": {"mime_type": m, "data": d}} for m, d in images]
    parts.append({"text": prompt})
    image_config = {}
    if aspect:
        image_config["aspectRatio"] = aspect
    if size:
        image_config["imageSize"] = size
    gen = {"responseModalities": ["TEXT", "IMAGE"]}
    if image_config:
        gen["imageConfig"] = image_config
    body = {"contents": [{"role": "user", "parts": parts}], "generationConfig": gen}
    url = f"{GEMINI_BASE}/models/{model}:generateContent"
    r = post_json(url, body, {"x-goog-api-key": gemini_header_key()}, timeout)

    out_imgs, texts = [], []
    cands = r.get("candidates") or []
    if not cands:
        fb = r.get("promptFeedback") or {}
        raise ApiError(f"nenhuma resposta (bloqueio: {fb.get('blockReason', 'desconhecido')})")
    for p in (cands[0].get("content") or {}).get("parts") or []:
        if p.get("thought"):
            continue
        inline = p.get("inlineData") or p.get("inline_data")
        if inline:
            out_imgs.append((inline.get("mimeType") or inline.get("mime_type") or "image/png",
                             inline["data"]))
        elif p.get("text"):
            texts.append(p["text"])
    finish = cands[0].get("finishReason")
    return out_imgs, "\n".join(texts).strip(), {"finish_reason": finish, "usage": r.get("usageMetadata")}


def gemini_list_image_models(timeout=30):
    req = urllib.request.Request(f"{GEMINI_BASE}/models?pageSize=200",
                                 headers={"x-goog-api-key": gemini_header_key()})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            ms = json.load(r).get("models", [])
        return [m["name"].split("/", 1)[1] for m in ms if "image" in m["name"]]
    except Exception:
        return []


# ---------------------------------------------------------------- OpenRouter
def call_openrouter(model, prompt, images, aspect, size, timeout):
    content = [{"type": "text", "text": prompt}]
    for m, d in images:
        content.append({"type": "image_url", "image_url": {"url": f"data:{m};base64,{d}"}})
    body = {"model": model, "modalities": ["image", "text"],
            "messages": [{"role": "user", "content": content}]}
    image_config = {}
    if aspect:
        image_config["aspect_ratio"] = aspect
    if size:
        image_config["image_size"] = size
    if image_config:
        body["image_config"] = image_config
    headers = {"X-Title": "nano-banana-skill"}
    key = os.environ.get("OPENROUTER_API_KEY")
    if key:
        headers["Authorization"] = f"Bearer {key}"
    r = post_json(f"{OPENROUTER_BASE}/chat/completions", body, headers, timeout)
    if "error" in r:
        raise ApiError(str(r["error"].get("message", r["error"])))
    choice = (r.get("choices") or [{}])[0]
    msg = choice.get("message") or {}
    out_imgs = []
    for img in msg.get("images") or []:
        url = (img.get("image_url") or {}).get("url", "")
        mm = re.match(r"data:([^;]+);base64,(.*)", url, re.S)
        if mm:
            out_imgs.append((mm.group(1), mm.group(2)))
        elif url.startswith("http"):
            out_imgs.append(load_image(url))
    text = msg.get("content") or ""
    if isinstance(text, list):
        text = "\n".join(c.get("text", "") for c in text if isinstance(c, dict))
    return out_imgs, text.strip(), {"finish_reason": choice.get("finish_reason"), "usage": r.get("usage")}


# ---------------------------------------------------------------- main
def output_paths(out, count, mime, idx_offset, multi=False):
    ext = EXT.get(mime, ".png")
    if out and not out.endswith(os.sep) and os.path.splitext(out)[1]:
        base, given_ext = os.path.splitext(out)
        os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
        if count == 1 and idx_offset == 0 and not multi:
            return [base + ext if given_ext.lower() != ext else out]
        return [f"{base}-{idx_offset + i + 1}{ext}" for i in range(count)]
    d = out or "."
    os.makedirs(d, exist_ok=True)
    stamp = time.strftime("%Y%m%d-%H%M%S")
    return [os.path.join(d, f"nano-banana-{stamp}-{idx_offset + i + 1}{ext}") for i in range(count)]


def main():
    ap = argparse.ArgumentParser(description="Nano Banana: gerar/editar/combinar imagens com Gemini.")
    ap.add_argument("prompt", nargs="?", help="instrução (ou use --prompt-file)")
    ap.add_argument("--prompt-file", help="ler o prompt de um arquivo de texto")
    ap.add_argument("-i", "--image", action="append", default=[],
                    help="imagem de entrada (caminho, URL ou data URL); repita para várias (até 14)")
    ap.add_argument("-m", "--model", default=DEFAULT_MODEL,
                    help=f"alias ({', '.join(MODELS)}) ou id completo; padrão: {DEFAULT_MODEL}")
    ap.add_argument("-a", "--aspect-ratio", choices=ASPECTS, help="proporção da imagem")
    ap.add_argument("-s", "--size", choices=SIZES, help="resolução (1K, 2K, 4K; só modelos Pro/3.x)")
    ap.add_argument("-n", "--count", type=int, default=1, help="quantas variações (chamadas separadas)")
    ap.add_argument("-o", "--out", help="arquivo (foto.png) ou pasta de saída; padrão: pasta atual")
    ap.add_argument("-p", "--provider", choices=["auto", "gemini", "openrouter"],
                    default=os.environ.get("NANO_BANANA_PROVIDER", "auto"),
                    help="quem cobra: gemini (sua conta Google AI Studio) ou openrouter; auto = gemini se houver GEMINI_API_KEY")
    ap.add_argument("--timeout", type=int, default=300)
    ap.add_argument("--dry-run", action="store_true", help="mostra o que seria enviado, sem chamar a API")
    ap.add_argument("--list-models", action="store_true", help="lista os aliases de modelo e sai")
    a = ap.parse_args()

    if a.list_models:
        print(json.dumps({k: {"gemini": v[0], "openrouter": v[1]} for k, v in MODELS.items()}, indent=2))
        return
    prompt = a.prompt
    if a.prompt_file:
        with open(a.prompt_file, encoding="utf-8") as f:
            prompt = f.read().strip()
    if not prompt:
        fail("informe um prompt (argumento ou --prompt-file)")
    if len(a.image) > 14:
        fail("no máximo 14 imagens de entrada")
    if a.count < 1 or a.count > 8:
        fail("--count deve estar entre 1 e 8")

    provider = a.provider
    if provider == "auto":
        provider = "gemini" if gemini_key() else "openrouter"
    model = resolve_model(a.model, provider)

    try:
        images = [load_image(s) for s in a.image]
    except (ApiError, OSError, urllib.error.URLError) as e:
        fail(str(e))

    if a.dry_run:
        print(json.dumps({"ok": True, "dry_run": True, "provider": provider, "model": model,
                          "prompt": prompt, "input_images": [{"src": s, "mime": m, "bytes": len(d) * 3 // 4}
                                                             for s, (m, d) in zip(a.image, images)],
                          "aspect_ratio": a.aspect_ratio, "size": a.size, "count": a.count},
                         ensure_ascii=False, indent=2))
        return

    call = call_gemini if provider == "gemini" else call_openrouter
    files, texts, meta = [], [], []
    for n in range(a.count):
        try:
            imgs, text, info = call(model, prompt, images, a.aspect_ratio, a.size, a.timeout)
        except ApiError as e:
            hint = None
            s = str(e)
            if provider == "gemini" and "HTTP 404" in s:
                hint = {"modelos_de_imagem_disponiveis": gemini_list_image_models()}
            elif "HTTP 401" in s or "Missing Authentication" in s:
                hint = ("chave ausente/inválida: defina GEMINI_API_KEY (ou salve a chave como segredo de rede para generativelanguage.googleapis.com no cabeçalho x-goog-api-key)" if provider == "gemini" else "chave ausente/inválida: defina OPENROUTER_API_KEY ou salve-a como segredo de rede")
            elif "HTTP 429" in s and "free_tier" in s:
                hint = ("o projeto do Google está no plano gratuito, que não gera imagens: ative o faturamento "
                        "em aistudio.google.com (Billing) ou use -p openrouter")
            elif "HTTP 429" in s:
                hint = "limite de uso atingido: espere um pouco e tente de novo, ou use o outro provedor"
            elif "HTTP 402" in s:
                hint = "sem créditos: adicione saldo em openrouter.ai/settings/credits (mínimo US$ 1 para imagens)"
            elif ("image_size" in s or "imageSize" in s) and a.size:
                hint = "este modelo pode não aceitar --size; tente sem ele"
            fail(s, provider=provider, model=model, files=files, hint=hint)
        if text:
            texts.append(text)
        meta.append(info)
        if imgs:
            for path, (mime, data) in zip(output_paths(a.out, len(imgs), imgs[0][0], len(files), a.count > 1), imgs):
                with open(path, "wb") as f:
                    f.write(base64.b64decode(data))
                files.append(os.path.abspath(path))

    costs = [(m.get("usage") or {}).get("cost") for m in meta]
    result = {"ok": bool(files), "provider": provider, "model": model, "files": files,
              "text": "\n\n".join(texts),
              "cost_usd": round(sum(c for c in costs if c), 4) if any(costs) else None,
              "details": meta}
    if not files:
        result["error"] = ("o modelo não devolveu imagem (pode ter recusado por política de conteúdo "
                           "ou respondido só com texto); veja 'text' e 'details'")
    print(json.dumps(result, ensure_ascii=False, indent=2))
    sys.exit(0 if files else 2)


if __name__ == "__main__":
    main()
