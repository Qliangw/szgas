#!/usr/bin/env python3
"""Standalone probe for Suzhou Gas API — no Home Assistant needed.

用法:
  python test_client.py --custid <你的客户号>
  python test_client.py --custid <你的客户号> --endpoint /api/WxOperation/getCustInfo

数据接口无状态，无需 Cookie。
"""

from __future__ import annotations

import argparse
import json
import sys
import urllib.error
import urllib.request

BASE_URL = "http://szgasgroup.com"
UA = (
    "Mozilla/5.0 (Linux; Android 17) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/116.0.0.0 Mobile Safari/537.36 "
    "XWEB/1160289 MMWEBSDK/20260902 MicroMessenger/8.0.49"
)


def main() -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
        sys.stderr.reconfigure(encoding="utf-8", errors="replace")
    parser = argparse.ArgumentParser()
    parser.add_argument("--custid", required=True, help="客户号")
    parser.add_argument("--endpoint", default="/api/WxOperation/getNbInfo")
    args = parser.parse_args()

    endpoint = args.endpoint.replace("\\", "/")
    if "/api/" in endpoint:  # 兼容 Git Bash 把 /api/... 转成本地路径
        endpoint = "/" + endpoint[endpoint.index("/api/") + 1:]
    elif not endpoint.startswith("/"):
        endpoint = "/" + endpoint
    url = f"{BASE_URL}{endpoint}?custId={args.custid}"
    req = urllib.request.Request(
        url,
        headers={
            "Accept": "application/json, text/plain, */*",
            "User-Agent": UA,
            "Referer": "http://szgasgroup.com/szrqwx-vue/",
            "X-Requested-With": "com.tencent.mm",
        },
    )
    try:
        # 绕过系统代理（127.0.0.1:10808 之类会卡国内站）
        opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))
        resp = opener.open(req, timeout=30)
    except urllib.error.HTTPError as err:
        resp = err
    except urllib.error.URLError as err:
        print(f"连接失败: {err}", file=sys.stderr)
        return 2

    print(f"HTTP {resp.status}")
    text = resp.read().decode("utf-8", "replace").strip()
    if not text:
        print("<empty body>")
        return 1
    try:
        print(json.dumps(json.loads(text), ensure_ascii=False, indent=2))
    except ValueError:
        print(text[:4000])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
