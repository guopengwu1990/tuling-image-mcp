# 图灵生图 MCP

把 **图灵生图** 接进你的 AI 客户端，让 Claude / Cursor / Codex 这些工具能直接调用生图能力——不用切网页、不用复制粘贴。

标准 MCP（Model Context Protocol）服务，**不是任何一家的专属插件**。两种接法，任选一种：

| 方式 | 要不要装东西 | 适合谁 |
|---|---|---|
| **远程 HTTP**（推荐） | 不用装，填一个 URL 就能用 | 大多数人；换电脑、手机、公司机器都行 |
| **本地 stdio** | 要装 Python 和本仓库 | 需要直接读本地图片文件的场景 |

> 生图模型固定 `gpt-image-2.5-sunburst`。收费按图灵值算，1 图灵值 / 张。

---

## 激活词（一句话把图灵叫醒）

句头带「**用图灵**」三个字，AI 就会去调图灵工具，而不是自己编图。

| 你说 | 走哪个工具 |
|---|---|
| `用图灵出图：白底耳机，正面 45 度，柔光` | `tuling_generate`（不需要参考图） |
| `用图灵改这张图，把背景换成白色` | `tuling_edit`（远程版传 `image_url` / 本地版传 `image_paths`） |
| `用图灵查一下我还剩多少图灵值` | `tuling_balance` |

两个版本都已把「激活词协议」写进 MCP `instructions`（客户端连接时会读到），工具描述里也各带一句激活词，所以多数客户端不用额外交代。

> 边界：激活词依赖客户端转发 `instructions`（Claude / Cursor / Antigravity 这类会转发）。如果 AI 只回文字不动手，把话说硬：「调用 tuling_generate 生成」。

---

## 能干什么

**远程 HTTP 版**（`https://heytuling.cn/api/mcp/v1`）：

| 工具 | 作用 | 参数 |
|---|---|---|
| `tuling_edit` | 一句话改图：改文字、改价格、换背景、换场景 | `prompt` + `image_url` 或 `image_base64`（二选一），可选 `size` |
| `tuling_generate` | 纯文字生图，不需要参考图 | `prompt`，可选 `size` / `n`（1–4） |
| `tuling_balance` | 查剩余图灵值 | 无 |

**本地 stdio 版**（本仓库）：

| 工具 | 作用 | 说明 |
|---|---|---|
| `tuling_edit` | **带参考图生图**（推荐） | `image_paths` 直接传本地文件路径，自动压到 900px 再上传 |
| `tuling_generate` | 纯文字生图 | 没有参考图时用；生产品类图容易变形，慎用 |
| `tuling_balance` | 查余额 | 看账号还剩多少图灵值 |

**两版工具同名、参数不同**：`tuling_edit` 在远程版收 `image_url` / `image_base64`（读不到本地磁盘），本地版收 `image_paths`（本地路径）。其余行为一致。

> 远程版 2026-12-08 之前叫 `tuling_edit_image`，旧名仍可用，只是不再出现在工具列表里。

**为什么推荐带参考图**：纯文字描述产品，AI 会自由发挥，出来的东西和你的商品对不上。带一张参考图，产品细节、颜色、形状都能保住。远程版给 `image_url`，本地版给文件路径，效果一样。

**两版怎么选**：手里只有本地图片、又不想搞图床 → 用本地 stdio；其它情况 → 用远程 HTTP，省事。

## 实际效果

下面就是图灵首页那组**真实产出**：同一个黑色蓝牙音箱，左侧原图，右侧模型输出。分割线会一路扫到底，完整露出产出；在官网可以自己拖动中间那条线对比。

![图灵首页真实案例：白底规范化、改价格、卖点大字图、场景图](assets/demo/tuling-home-slider.gif)

四种改法，产品本身都不动，只改它周围的东西：

| 改法 | 输入 → 输出 |
|---|---|
| **白底规范化** | 厨房台面上的随手拍 → 平台标准纯白底，可直接上架 |
| **改价格 · 改期数** | ¥299 / 12 期 → ¥259 / 24 期，只动文字，版面和商品不伤 |
| **卖点大字图** | 白底商品图 → 带大字卖点排版的电商主图 |
| **场景图** | 白底商品图 → 真实客厅使用场景，商品保持一致 |

> 这些图全部来自线上线路，没有修图师参与。提示词只描述背景、光线和文案，**产品长什么样交给参考图**，所以款式、颜色、旋钮位置都能保住。

## 支持哪些客户端

**远程 HTTP**：Claude 新版（Desktop / Code）· Cursor · VS Code + Copilot · 其它支持 `url` 型 MCP 的客户端

**本地 stdio**：Claude Desktop · Claude Code · Cursor · Codex CLI · Antigravity（反重力）· WorkBuddy · VS Code + Copilot · 其它支持 MCP stdio 的客户端

各家的配置文件位置和 JSON / TOML 写法都不一样，**完整对照见 [给别人用的说明.md](给别人用的说明.md)**。

---

## 方式一：远程 HTTP（推荐，不用装任何东西）

服务地址固定，所有支持远程 MCP 的客户端都填这一份：

```
https://heytuling.cn/api/mcp/v1
请求头：Authorization: Bearer <你的 API Key>
```

### 1. 拿 API Key

打开 **https://heytuling.cn/workspace/mcp**，登录图灵账号，点「复制」。

Key 绑定当前账号，额度和网页端、桌面 APP 共用。**老用户不用重新注册、不用重新充值。** 之后随时可以回这个页面再复制；点「重置」换新的，旧 Key 立即失效。

### 2. 填进客户端

Claude Desktop / Cursor / 其它 `mcpServers` 形式的客户端：

```json
{
  "mcpServers": {
    "tuling": {
      "url": "https://heytuling.cn/api/mcp/v1",
      "headers": { "Authorization": "Bearer 你的 API Key" }
    }
  }
}
```

存盘后**完全退出客户端再打开**。

### 3. 验证连通

在对话里说一句：

> 查一下我的图灵值余额

能返回数字就通了。

### 4. 开始改图

> 帮我用图灵把这张图背景换成纯白，柔和侧光，不要文字

句子里带「图灵」，AI 就会走 `tuling_edit`，不会挑错工具。配图时给 `image_url`（可公开访问的图片地址）或 `image_base64`（`data:image/png;base64,...`）。

> **远程版不读本地磁盘路径**。要直接传本地文件，用下面的 stdio 版。
>
> 并发限制：单个 Key 最多 3 个任务并行，全站最多 6 个；排队满了会提示十几秒后重试。单张最长等 570 秒。

---

## 方式二：本地 stdio（能直接读本地图片）

### 1. 拉代码 + 装依赖

需要 **Python 3.10 或更高**（`mcp` 库的硬性要求）。

```bash
git clone https://github.com/guopengwu1990/tuling-image-mcp.git
cd tuling-image-mcp
python3 -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
python -m pip install -r requirements.txt
```

装完用 `.venv/bin/python`（Windows 是 `.venv\Scripts\python.exe`）跑 `server.py`，不要依赖系统里碰巧装过的包。

> **必须锁 `mcp<2`**：mcp 2.x 把 `FastMCP` 改名成了 `MCPServer`，API 不兼容，装最新版会直接报 `No module named 'mcp.server.fastmcp'`。`requirements.txt` 已经锁好了。
>
> 另外锁了 `cryptography<47`：47+ 没有 Intel Mac 的预编译包，会退化成 Rust 源码编译，很多机器直接失败。

`pillow` 可选：装了参考图会自动压缩到 900px 再上传，不装也能用，只是传大图慢。

### 2. 拿 token（API Key）

同方式一：打开 https://heytuling.cn/workspace/mcp 登录后点「复制」。Key 绑定账号，老用户不用重新注册或充值。

> 2026-12-04 之前生成的老 Key 只存了哈希，无法恢复明文。如果页面显示的还是脱敏 Key，点一次「重置」换成新机制即可，之后就能随时查看。

> 没有浏览器、要自动化时，也可以在本地用邮箱密码换：
>
> ```bash
> python3 get_token.py 你的图灵邮箱
> ```
>
> 按提示输密码，会打印一串 token。没装图灵 CLI 也能用；如果你装过，`tuling-image --login 你的邮箱` 效果一样，token 存在 `~/.workbuddy/tuling-token`。
>
> 两种方式拿到的凭据都填到下面的 `TULING_TOKEN`。

### 3. 配置客户端（以 Claude Desktop 为例）

编辑 `claude_desktop_config.json`：

```json
{
  "mcpServers": {
    "tuling-image": {
      "command": "/你的路径/tuling-mcp/.venv/bin/python",
      "args": ["/你的路径/tuling-mcp/server.py"],
      "env": { "TULING_TOKEN": "刚才拿到的token" }
    }
  }
}
```

保存后**完全退出客户端再重开**。其它客户端写法见 [说明文档](给别人用的说明.md)。

### 4. 用起来

配置好之后，直接在对话里说：

> 用 tuling_edit，把这件衣服换到纯白背景，柔和侧光，不要文字

图片默认存到 `~/tuling-images/`。

### 5. 让 Agent 帮你接

把 API Key 和这句话一起发给能操作本机的 Agent：

> 从 `https://github.com/guopengwu1990/tuling-image-mcp` 克隆到 `~/tuling-mcp`，用 Python 3.10+ 建 `.venv` 并安装 `requirements.txt`。然后把我正在用的 MCP 客户端里的 `tuling-image` 指向 `~/tuling-mcp/.venv/bin/python` 和 `~/tuling-mcp/server.py`，环境变量 `TULING_TOKEN` 填我给你的 Key。改完重启客户端，调用 `tuling_balance` 确认能查到余额。

Agent 能完成克隆、装依赖、改配置；**Key 必须由你先在 https://heytuling.cn/workspace/mcp 登录后复制给它**，它没法替你登录。

---

## 账号和充值

生图要消耗图灵值，需要自己的图灵账号：

- 注册 / 登录：https://heytuling.cn/workspace/
- 新账号去官网 https://www.heytuling.cn/ 可领免费试用
- 充值买卡密：https://catfk.com/item/n681pn （9.9 元 100 张，自动发卡密）
- 卡密在工作台右上角「卡密兑换」粘贴到账，和桌面 APP 通用

---

## 环境变量（仅本地 stdio 版）

| 变量 | 必填 | 说明 |
|---|---|---|
| `TULING_TOKEN` | 是 | 你的图灵 token，等同密码 |
| `TULING_OUT_DIR` | 否 | 图片保存目录，默认 `~/tuling-images/` |
| `TULING_GATEWAY` | 否 | 网关地址，一般不用改 |

远程 HTTP 版不需要这些，Key 放在请求头里。

---

## 常见问题

**连不上 / 报未设置 TULING_TOKEN**
std 版环境变量没配对。要填 token 内容本身（一长串），不是文件路径。

**报 HTTP 401**
Key 无效或已失效。回 https://heytuling.cn/workspace/mcp 重新复制；本地 std 版也可以重跑 `python3 get_token.py 你的邮箱`。

**远程版能不能传本地图片**
不能，只收 `image_url` 或 `image_base64`。要把本地文件直接丢进去，用 stdio 版。

**远程版报「服务器排队已满」**
单 Key 3 个并发、全站 6 个，等十几秒重试即可。

**客户端里看不到这几个工具**
① 客户端重启过没有（多数只在启动时读一次配置）；② JSON 有没有多一个逗号；③ std 版在终端手动跑 `python3 server.py` 看会不会报错。

**提示图灵值不足**
按上面「账号和充值」买卡密兑换，然后直接重试，不用重配 MCP。

**生成的图产品变形了**
用了纯文字生图。改用带参考图的方式：远程版 `tuling_edit` 传 `image_url`，std 版 `tuling_edit` 传 `image_paths`。

**两个版本额度分开算吗**
不分开。同一个账号同一份图灵值，网页、桌面 APP、两种 MCP 都共用。

**能换模型吗**
不能。模型写死 `gpt-image-2.5-sunburst`——图灵固定线路，换模型产出不可控。

---

## 安全

- API Key / `TULING_TOKEN` 就是你的账号凭据，等同密码。**别发群、别传 GitHub、别截图。**
- 本仓库代码里没有任何硬编码 token，全部从环境变量或请求头读。
- 用别人的 Key 生图，烧的是**他自己的**图灵值，不会动你的额度。

## License

[MIT](LICENSE) —— 代码随便用。生图服务本身是另一回事，需要你自己的图灵账号和有效 token。
