# -*- coding: utf-8 -*-
"""批量解密下载搜狐正文图片（AES-ECB / 密钥 www.sohu.com6666）。

用法：
  1) 准备 tokens.txt：每行一个正文 img 的 data-src 密文（可从文章 HTML 提取）。
  2) python decrypt_sohu_images.py tokens.txt ./images
"""
import sys, os, base64, urllib.request
from concurrent.futures import ThreadPoolExecutor, as_completed

try:
    from Crypto.Cipher import AES
    from Crypto.Util.Padding import unpad
except ImportError:
    sys.exit("缺少依赖，请先运行： pip install pycryptodome")

KEY = b"www.sohu.com6666"
HEADERS = {"User-Agent": "Mozilla/5.0", "Referer": "https://www.sohu.com/"}


def decrypt(token: str) -> str:
    raw = base64.b64decode(token)
    dec = AES.new(KEY, AES.MODE_ECB).decrypt(raw)
    return unpad(dec, 16).decode("utf-8")


def download(task):
    idx, token, outdir = task
    url = decrypt(token.strip())
    ext = os.path.splitext(url.split("?")[0])[1] or ".jpg"
    path = os.path.join(outdir, f"{idx:03d}{ext}")
    if os.path.exists(path) and os.path.getsize(path) > 500:
        return idx, "skip", url
    last = ""
    for _ in range(4):
        try:
            req = urllib.request.Request(url, headers=HEADERS)
            data = urllib.request.urlopen(req, timeout=60).read()
            if len(data) > 500:
                with open(path, "wb") as f:
                    f.write(data)
                return idx, f"ok {len(data)}", url
            last = f"too small {len(data)}"
        except Exception as e:
            last = str(e)[:80]
    return idx, f"FAIL {last}", url


def main():
    if len(sys.argv) < 3:
        sys.exit(__doc__)
    tokens_file, outdir = sys.argv[1], sys.argv[2]
    os.makedirs(outdir, exist_ok=True)
    tokens = [l.strip() for l in open(tokens_file, encoding="utf-8") if l.strip()]
    tasks = [(i, t, outdir) for i, t in enumerate(tokens, 1)]
    with ThreadPoolExecutor(max_workers=12) as ex:
        for fut in as_completed([ex.submit(download, t) for t in tasks]):
            idx, status, url = fut.result()
            if status.startswith("FAIL"):
                print(idx, status, url)
    print(f"完成：{len(tasks)} 张，输出目录 {outdir}")


if __name__ == "__main__":
    main()
