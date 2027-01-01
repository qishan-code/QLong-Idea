# 阿里云盘（每日签到）

阿里云盘网页端授权每日自动签到，签到后领取当日奖励并查询容量。

- **来源**：[smallfawn/QLScriptPublic](https://github.com/smallfawn/QLScriptPublic) 中的 `daily/aliyunpan.py`。
- **本仓库适配**：只抽取阿里云盘签到脚本；日志改为输出到 stdout 方便青龙采集；刷新后自动保存服务端下发的新 `refresh_token` 到本地缓存，避免轮换后旧 token 失效；缓存失效时自动回退环境变量重试一次。
- **授权独立**：使用环境变量 `ALIYUN_ACCOUNTS`，与移动、联通、移动云盘均无关。
- **文件**：`aliyunpan.py`（单文件即可运行）。

## 环境变量

| 变量 | 必需 | 说明 |
|------|------|------|
| `ALIYUN_ACCOUNTS` | 是 | 格式：`refresh_token#备注名`；多个账号用 `&` 或换行分隔；备注名可省略 |

示例：

```text
ALIYUN_ACCOUNTS=你的refresh_token#主账号
```

两个账号示例（`&` 或换行分隔）：

```text
ALIYUN_ACCOUNTS=token1#账号A&token2#账号B
```

## 获取 `refresh_token`

1. 浏览器打开 [阿里云盘网页端](https://www.alipan.com/) 并登录；
2. 按 `F12` 打开开发者工具，切到 Console（控制台）；
3. 执行：

```javascript
JSON.parse(localStorage.getItem("token")).refresh_token
```

4. 复制返回的 32 位左右字符串，填入青龙环境变量 `ALIYUN_ACCOUNTS`。

> `refresh_token` 属于账号登录凭证，只配置在青龙环境变量里，不要写进仓库、README 或聊天记录。

## 运行

```bash
# 本地试跑（需先设置 ALIYUN_ACCOUNTS）
python3 aliyunpan.py
```

青龙面板中运行（`work_dir` 设为 `/ql/data/scripts/qishan-code_QLong-Idea_main/Ali/阿里云盘`）：

```text
task qishan-code_QLong-Idea_main/Ali/阿里云盘/aliyunpan.py
```

- 推荐定时：`10 6,18 * * *`（每天 6:10、18:10 各一次，脚本头部已带 `# cron` 注释）；
- Python 依赖：仅 `requests`（根目录 `requirements.txt` 已列出）；
- 不要为同一批账号同时启动多个实例，避免刷新 token 时互相覆盖缓存或触发风控。

## Token 缓存说明

- 首次运行后，若阿里云盘服务端返回了新的 `refresh_token`，脚本会把它写入同目录的 `.aliyunpan_tokens.json`（仅保存最新 token，权限尽量设为 600，并已被 `.gitignore` 忽略）。
- 以后运行时优先使用缓存里的新 token；环境变量继续保留最初抓到的 `refresh_token` 即可。
- 如果缓存中的 token 失效，脚本会自动回退用环境变量中的 token 重试；若环境变量里的 token 也已失效，日志会提示 `登录失效`，此时按上文重新获取 `refresh_token` 并更新 `ALIYUN_ACCOUNTS`。
- **不要随意删除 `.aliyunpan_tokens.json`**：如果期间已经发生过 token 轮换，删除后回退到旧的初始 token 可能会登录失效；确实要重置时请同步更新环境变量。

## 日志与排查

- 日志会输出到青龙运行日志，包含每个账号的开始、签到天数、奖励明细、容量和失败原因。
- `未找到环境变量 ALIYUN_ACCOUNTS`：检查青龙环境变量名称和值。
- `登录失效` / `刷新 Token 失败`：`refresh_token` 过期或被替换，重新从网页端获取并更新环境变量。
- `签到失败`：查看返回的 `message`；若是活动接口临时异常，可稍后再跑，脚本可重复执行且同一天不会重复签到。

## 免责声明

脚本来源于开源仓库并做了青龙适配，仅供个人学习与本人账号自动化使用，与阿里云盘官方无关联；使用风险与平台限制由使用者自行承担。
