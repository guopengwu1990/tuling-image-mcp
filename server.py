#!/usr/bin/env python3
"""图灵生图 MCP Server（标准 MCP，任何客户端都能用）

给别人的用法：
  1. pip install mcp pillow   （需要 Python 3.10+）
  2. 设环境变量 TULING_TOKEN（自己的图灵 token，用 get_token.py 或 tuling-image --login 拿）
  3. MCP 客户端配置里指向本文件（各客户端写法见 说明.md）

传输方式：本地 stdio（Claude Desktop / Codex / Antigravity / Cursor / WorkBuddy / VS Code 都用这个）。

铁律：
  - 模型固定 gpt-image-2.5-sunburst，不提供 --model 选项。
  - 生图必须带参考图 → 只开放 tuling_edit（走 /v1/images/edits）。
    纯文字 tuling_generate 仅在用户显式要求、且无参考图可用时才提供。
  - token 绝不硬编码，只从环境变量读。
"""
from __future__ import annotations

import base64
import json
import os
import sys
import uuid
import urllib.error
import urllib.request
from pathlib import Path

from mcp.server.fastmcp import FastMCP

GATEWAY = os.environ.get("TULING_GATEWAY", "https://license.heytuling.cn").rstrip("/")
MODEL = "gpt-image-2.5-sunburst"
OUT_DIR = Path(os.environ.get("TULING_OUT_DIR", os.path.expanduser("~/tuling-images")))
MAX_N = 10  # 单次请求最多张数，防 AI 误传大数把额度烧光

# 激活词：用户在句头说「用图灵…」时必须真调工具（客户端会读到这段 instructions）
ACTIVATION_INSTRUCTIONS = (
    "图灵生图/改图服务。激活词协议：用户消息里出现「用图灵」开头"
    "（如「用图灵出图：…」「用图灵改这张图，…」「用图灵查一下我还剩多少图灵值」）时，"
    "你必须实际调用对应工具，不要只用文字作答、不要自己画图。"
    "「用图灵出图」→ tuling_generate；"
    "「用图灵改图」（用户给了图）→ tuling_edit（本地版传 image_paths）；"
    "「用图灵查图灵值」→ tuling_balance。"
    "铁律：有参考图就必须走 tuling_edit，纯文字生图会把商品画变形。"
    "按张消耗图灵值，每次调用后把张数告知用户。"
)

try:
    mcp = FastMCP("tuling-image", instructions=ACTIVATION_INSTRUCTIONS)
except TypeError:
    # 早期 mcp 1.x 的 FastMCP 不认 instructions 参数：退化成不声明（工具描述里仍有激活词）
    mcp = FastMCP("tuling-image")


def _token() -> str:
    t = os.environ.get("TULING_TOKEN", "").strip()
    if not t:
        raise RuntimeError(
            "未设置 TULING_TOKEN。先运行 get_token.py（或 tuling-image --login <你的邮箱>）"
            "拿到 token，再把它设为环境变量 TULING_TOKEN。"
        )
    return t


def _request(path: str, payload: dict | None = None, form: tuple | None = None,
             method: str = "POST", timeout: int = 300):
    url = GATEWAY + path
    headers = {"Authorization": "Bearer " + _token(), "Accept": "application/json"}
    data = None
    if payload is not None:
        data = json.dumps(payload).encode("utf-8")
        headers["Content-Type"] = "application/json"
    elif form is not None:
        boundary = "----tuling" + uuid.uuid4().hex
        buf = []
        for k, v in form[0]:
            buf.append(("--%s\r\nContent-Disposition: form-data; name=\"%s\"\r\n\r\n%s\r\n"
                        % (boundary, k, v)).encode("utf-8"))
        for k, filename, content in form[1]:
            buf.append(("--%s\r\nContent-Disposition: form-data; name=\"%s\"; filename=\"%s\"\r\n"
                        "Content-Type: application/octet-stream\r\n\r\n" % (boundary, k, filename)).encode("utf-8"))
            buf.append(content + b"\r\n")
        buf.append(("--%s--\r\n" % boundary).encode("utf-8"))
        data = b"".join(buf)
        headers["Content-Type"] = "multipart/form-data; boundary=" + boundary
    req = urllib.request.Request(url, data=data, headers=headers, method=method)
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return json.loads(r.read().decode("utf-8", "replace"))
    except urllib.error.HTTPError as e:
        detail = e.read().decode("utf-8", "replace")[:400]
        raise RuntimeError("HTTP %d: %s" % (e.code, detail))
    except Exception as e:
        raise RuntimeError("请求失败: %s" % e)


def _save(items: list) -> list[str]:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    saved = []
    for i, item in enumerate(items):
        p = OUT_DIR / ("tuling-%s-%d.png" % (uuid.uuid4().hex[:8], i + 1))
        b64 = item.get("b64_json")
        if b64:
            p.write_bytes(base64.b64decode(b64))
        elif item.get("url"):
            with urllib.request.urlopen(item["url"], timeout=120) as r:
                p.write_bytes(r.read())
        else:
            continue
        saved.append(str(p))
    return saved


@mcp.tool()
def tuling_edit(prompt: str, image_paths: list[str], size: str = "1024x1024",
                n: int = 1) -> dict:
    """【推荐·默认】带参考图生图。把商品图/构图参考图传进来，AI 照着画，产品不变形。

    激活词：「用图灵改这张图，把背景换成白色」（本地版：image_paths 传参考图路径）

    Args:
        prompt: 画面构图/光线/氛围要求（产品长什么样交给参考图，不要纯文字描述产品）
        image_paths: 本地参考图路径列表，可多张（商品图 / 上一版定稿 / 构图参考）
        size: 输出尺寸，如 1024x1024 / 1024x1536
        n: 生成张数
    """
    if not image_paths:
        raise RuntimeError("必须提供至少一张参考图（铁律：纯文字提示词会让产品变形）")
    if not 1 <= n <= MAX_N:
        raise RuntimeError("n 必须在 1~%d 之间（每张消耗 1 图灵值，防止一次请求烧掉太多额度）" % MAX_N)
    fields, files = [], []
    fields.append(("model", MODEL))
    fields.append(("prompt", prompt))
    fields.append(("size", size))
    fields.append(("n", str(n)))
    for p in image_paths:
        fp = Path(p).expanduser()
        if not fp.is_file():
            raise RuntimeError("参考图不存在: %s" % p)
        # 参考图压到 768~900 宽再传，避免 payload 过大
        try:
            from PIL import Image, UnidentifiedImageError
            try:
                im = Image.open(fp)
            except UnidentifiedImageError:
                raise RuntimeError(
                    "参考图无法识别，可能不是图片或文件已损坏: %s" % p
                )
            if im.width > 900:
                h = round(im.height * 900 / im.width)
                im = im.resize((900, h), Image.LANCZOS)
                import io
                bio = io.BytesIO()
                # 带透明通道的图（抠好的商品图）不能直接 convert("RGB")，
                # 否则透明区会变纯黑底；先合成到白底再存 JPEG。
                if im.mode in ("RGBA", "LA", "P"):
                    im = im.convert("RGBA")
                    bg = Image.new("RGB", im.size, (255, 255, 255))
                    bg.paste(im, mask=im.split()[-1])
                    im = bg
                else:
                    im = im.convert("RGB")
                im.save(bio, format="JPEG", quality=85)
                content = bio.getvalue()
                filename = fp.stem + ".jpg"
            else:
                content = fp.read_bytes()
                filename = fp.name
        except ImportError:
            content = fp.read_bytes()
            filename = fp.name
        files.append(("image", filename, content))
    data = _request("/v1/images/edits", form=(fields, files))
    items = data.get("data") or []
    if not items:
        raise RuntimeError("未返回图片: " + json.dumps(data, ensure_ascii=False)[:300])
    return {"images": _save(items), "usage": data.get("usage", {})}


@mcp.tool()
def tuling_generate(prompt: str, size: str = "1024x1024", n: int = 1) -> dict:
    """纯文字生图（无参考图时用）。注意：产品类图容易变形，优先用 tuling_edit 带参考图。

    激活词：「用图灵出图：白底耳机，正面 45 度，柔光」

    Args:
        prompt: 画面描述
        size: 输出尺寸
        n: 生成张数
    """
    if not 1 <= n <= MAX_N:
        raise RuntimeError("n 必须在 1~%d 之间（每张消耗 1 图灵值，防止一次请求烧掉太多额度）" % MAX_N)
    data = _request("/v1/images/generations", payload={
        "model": MODEL, "prompt": prompt, "size": size, "n": n,
    })
    items = data.get("data") or []
    if not items:
        raise RuntimeError("未返回图片: " + json.dumps(data, ensure_ascii=False)[:300])
    return {"images": _save(items), "usage": data.get("usage", {})}


@mcp.tool()
def tuling_balance() -> dict:
    """查图灵账号余额和用量信息。激活词：「用图灵查一下我还剩多少图灵值」。"""
    return _request("/v1/account", method="GET")


if __name__ == "__main__":
    mcp.run()
