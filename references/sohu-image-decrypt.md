# 搜狐正文图片 AES 解密方法（可复用）

搜狐等站点文章正文中的 `<img data-src="...">` 常为 AES 密文（base64 字符串），
浏览器端由前端 JS 解密后才得到真实图片直链。直接抓取 HTML 会得到密文，需按下列方法还原。

## 解密参数

从文章页加载的前端脚本（如 `article_standard_legacy-*.js`）中定位解密函数，典型形态：

```js
function p(t, e) {
  var n = Utf8.parse(e);                          // e = 密钥字符串
  var r = AES.decrypt(t, n, { mode: CBC, padding: Pkcs7 });
  return Utf8.stringify(r).toString();
}
// 调用处：p(dataSrcValue, "www.sohu.com6666")
```

实测有效参数组合：

| 项 | 值 |
|---|---|
| 算法 | AES |
| 模式 | ECB（源码写 CBC 分支，但该组站点实测 ECB 可直接解出正确 URL） |
| 填充 | PKCS7 |
| 密钥 | `b"www.sohu.com6666"`（UTF-8，16 字节） |
| 输入 | `base64.b64decode(token)` |
| 输出 | 去填充后按 UTF-8 解码，得到 `http://photocdn.sohu.com/...` 直链 |

## Python 解密

```python
from Crypto.Cipher import AES
from Crypto.Util.Padding import unpad
import base64

KEY = b"www.sohu.com6666"

def decrypt(token: str) -> str:
    raw = base64.b64decode(token)
    dec = AES.new(KEY, AES.MODE_ECB).decrypt(raw)
    return unpad(dec, 16).decode("utf-8")

# 例：
# token 取自正文 <article> 内 img 的 data-src
# url = decrypt("24hzZPxRzhaza9Jxy//c7W4J+/...")
```

依赖：`pip install pycryptodome`。

## 批量下载要点

1. 只处理正文容器（如 `<article id="mp-editor">`）内的 `img[data-src]`，
   避免把头像、广告等干扰图混入。
2. 下载时带 `User-Agent` 与 `Referer: https://www.sohu.com/`，否则部分 CDN 拒绝。
3. 单线程 + 短超时易中断；用 `ThreadPoolExecutor(max_workers=12)` 并发。
4. 偶发 `IncompleteRead`：对失败项用更长超时（60s）重试 3–4 次即可补齐。
5. 扩展名从解密后的 URL 取（`jpeg`/`gif`），不要一律存 `.jpg`。

完整实现见 `scripts/decrypt_sohu_images.py`。
