#!/usr/bin/env python3
"""用图灵账号换 token —— 不依赖 tuling-image CLI，任何电脑都能跑。

用法：
  python3 get_token.py                    # 交互输入邮箱密码
  python3 get_token.py 你的邮箱            # 只给邮箱，密码交互输入

成功后会打印 token，把它填到 MCP 配置的 TULING_TOKEN 里即可。
"""
import getpass
import json
import sys
import urllib.error
import urllib.request

GATEWAY = "https://license.heytuling.cn"


def main() -> None:
    email = sys.argv[1] if len(sys.argv) > 1 else input("图灵邮箱: ").strip()
    if not email:
        sys.exit("邮箱不能为空")
    password = getpass.getpass("图灵密码（输入时不显示）: ")
    if not password:
        sys.exit("密码不能为空")

    payload = json.dumps({"email": email, "password": password}).encode("utf-8")
    req = urllib.request.Request(
        GATEWAY + "/v1/auth/login",
        data=payload,
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            data = json.loads(r.read().decode("utf-8", "replace"))
    except urllib.error.HTTPError as e:
        detail = e.read().decode("utf-8", "replace")[:300]
        sys.exit(f"登录失败 HTTP {e.code}: {detail}")
    except Exception as e:
        sys.exit(f"请求失败: {e}")

    token = (data.get("session_token") or "").strip()
    if not token:
        sys.exit("登录失败，未返回 token: " + json.dumps(data, ensure_ascii=False)[:300])

    user = data.get("user") or {}
    print("\n✅ 登录成功")
    if user.get("uid") or user.get("email"):
        print(f"   账号: {user.get('uid', '')} {user.get('email', '')}".rstrip())
    print("\n你的 token（复制整串，别带空格）：\n")
    print(token)
    print("\n把上面这串填到 MCP 配置的 TULING_TOKEN 里。")


if __name__ == "__main__":
    main()
