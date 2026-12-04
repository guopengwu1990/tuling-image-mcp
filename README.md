# 图灵生图 MCP

把 **图灵生图** 接进你的 AI 客户端，让 Claude / Cursor / Codex 这些工具能直接调用生图能力——不用切网页、不用复制粘贴。

标准 MCP（Model Context Protocol）服务，**不是任何一家的专属插件**。只要你的客户端支持本地 stdio 方式的 MCP，就能用。

> 生图模型固定 `gpt-image-2.5-sunburst`。收费按图灵值算，1 图灵值 / 张。

---

## 能干什么

| 工具 | 作用 | 说明 |
|---|---|---|
| `tuling_edit` | **带参考图生图**（推荐） | 传商品图 / 构图参考，AI 照着画，产品不变形 |
| `tuling_generate` | 纯文字生图 | 没有参考图时用；生产品类图容易变形，慎用 |
| `tuling_balance` | 查余额 | 看账号还剩多少图灵值 |

**为什么推荐 `tuling_edit`**：纯文字描述产品，AI 会自由发挥，出来的东西和你的商品对不上。带一张参考图，产品细节、颜色、形状都能保住。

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

Claude Desktop · Claude Code · Cursor · Codex CLI · Antigravity（反重力）· WorkBuddy · VS Code + Copilot · 其它支持 MCP stdio 的客户端

各家的配置文件位置和 JSON / TOML 写法都不一样，**完整对照见 [给别人用的说明.md](给别人用的说明.md)**。

---

## 快速开始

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

**最简单的方式：打开 https://heytuling.cn/workspace/mcp ，登录后页面会自动生成 API Key，点「复制」即可。**

API Key 绑定当前登录的图灵账号，额度和网页端、桌面 APP 共用。**老用户不用重新注册，也不用重新充值**，原来的图灵值都在。Key 生成后可随时回到这个页面查看和复制；点「重置」会换一串新的，旧 Key 立即失效。

> 2026-12-04 之前生成的老 Key 只存了哈希，无法恢复明文。如果页面显示的还是脱敏 Key，点一次「重置」换成新机制即可，之后就能随时查看。

> 想在本地用邮箱密码换也可以（适合没有浏览器或要自动化）：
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

## 环境变量

| 变量 | 必填 | 说明 |
|---|---|---|
| `TULING_TOKEN` | 是 | 你的图灵 token，等同密码 |
| `TULING_OUT_DIR` | 否 | 图片保存目录，默认 `~/tuling-images/` |
| `TULING_GATEWAY` | 否 | 网关地址，一般不用改 |

---

## 常见问题

**连不上 / 报未设置 TULING_TOKEN**
环境变量没配对。要填 token 内容本身（一长串），不是文件路径。

**报 HTTP 401**
token 过期了，重跑 `python3 get_token.py 你的邮箱`。

**客户端里看不到这几个工具**
① 客户端重启过没有（多数只在启动时读一次配置）；② JSON 有没有多一个逗号；③ 终端手动跑 `python3 server.py` 看会不会报错。

**提示图灵值不足**
按上面「账号和充值」买卡密兑换，然后直接重试，不用重配 MCP。

**生成的图产品变形了**
用了 `tuling_generate` 纯文字。改用 `tuling_edit` 并传商品参考图。

**能换模型吗**
不能。模型写死 `gpt-image-2.5-sunburst`——图灵固定线路，换模型产出不可控。

---

## 安全

- `TULING_TOKEN` 就是你的账号凭据，等同密码。**别发群、别传 GitHub、别截图。**
- 本仓库代码里没有任何硬编码 token，全部从环境变量读。
- 用别人的 token 生图，烧的是**他自己的**图灵值，不会动你的额度。

## License

[MIT](LICENSE) —— 代码随便用。生图服务本身是另一回事，需要你自己的图灵账号和有效 token。
