# 中国联通（全任务脚本）

中国联通 App 完整任务链，一套授权同时覆盖主签到、任务中心、月签有礼、话费红包/积分查询，以及 `chinaUnicom.py` 的 10 个活动模块和 cu-tools 的 3 个扩展任务。

- **来源**：`yang7758258/ohhh_QL-Script` v1.3（主脚本 `unicom_signin.js`，作者 Mist）+ `yule153604/cu-tools`（`chinaUnicom.py` 与 `cu_tasks/`，经 `bestmjj/carrier-daily` 整理）。
- **本仓库适配**：只做青龙移植，不改业务接口；用 `unicom_daily.py` 一个入口串联，缓存与脚本同目录。
- **独立授权**：使用 `unicom_ck` 环境变量，与中国移动/移动云盘无关。

## 目录结构

```text
中国联通/
├── README.md            # 本文件
├── unicom_daily.py      # 青龙单任务入口：先跑主脚本，再跑 cu-tools 扩展
├── unicom_signin.js     # 主脚本：签到区、任务中心、月签有礼、话费红包/积分查询
├── unicom_tasks.py      # 包装器：把 chinaUnicom.py 的 10 个模块注入主脚本执行
├── chinaUnicom.py       # 10 个活动模块（见下）
├── unicom_extras.py     # cu-tools 主脚本未覆盖的 3 个扩展活动独立运行器
└── cu_tasks/            # cu-tools 任务实现
```

`unicom_signin.js` 会在同目录寻找 `unicom_tasks.py` / `chinaUnicom.py`；`unicom_extras.py` 直接读取 `unicom_daily.py` 和主脚本写出的 `.unicom_ck.json`；`unicom_daily.py` 通过 `Path(__file__).resolve().parent` 定位目录，不依赖当前工作目录，按顺序串行执行。

## 覆盖的活动

- **主脚本 `unicom_signin.js`**：每日签到、连签奖励、任务中心、月签有礼、话费红包余额、积分查询；任务中心新增支持 `taskType=8` 的百度地图 / 新浪微博外部任务（访问活动页后自动领奖），其他第三方任务仍会跳过；
- **`chinaUnicom.py` 10 个模块**：首页签到、联通祝福、天天领现金、权益超市、联通阅读、联通爱听、安全管家、联通云盘、沃云手机、区域专区（新疆 / 河南商都 / 云南）；
- **cu-tools 3 个扩展**：
  - `farm`：通通乡村
  - `welfare`：福利商城九宫格
  - `slot`：福利商城好运开转

## 环境变量

| 变量 | 必需 | 说明 |
|------|------|------|
| `unicom_ck` | 是 | 联通 App 抓包得到的 Cookie 串，至少包含 `ecs_token=eyJ...`；建议整段复制 `Cookie`，例如 `ecs_token=eyJ...; custId=18500000000`，脚本从 `custId`/`u_account`/`c_mobile` 识别手机号 |
| `unicom_all` | 否 | 是否执行 `chinaUnicom.py` 10 个模块，默认 `on` |
| `unicom_all_skip` | 否 | 跳过指定扩展模块，逗号分隔（如 `woread,aiting`，`enable_` 前缀可省略） |
| `unicom_woread` | 否 | 是否执行「联通阅读」，默认 `on`；阅读耗时较长，想缩短可设 `off` |
| `unicom_cmf` | 否 | 「乘风破浪 2026」云盘活动，默认 `off`（活动已结束且未带辅助脚本，无需打开） |
| `unicom_push` | 否 | 主脚本是否推送，默认 `on`；不想推送可设 `off`，结果仍会打印到青龙日志 |
| `UNICOM_EXTRAS` | 否 | 是否执行 cu-tools 3 个扩展任务，默认 `on`；设为 `off` 可只跑主脚本和 10 个模块 |
| `EXTRAS_TASKS` | 否 | 扩展任务列表，默认 `farm,welfare,slot`；全部可选：`farm`、`welfare`、`slot`、`market`、`sign`、`sec`、`shangdu`、`uphone`、`woread`、`xj`。后 7 个与主脚本模块功能重叠，默认不跑 |
| `unicom_probe` | 否 | 设 `on` 时主脚本只查询状态、不签到不做任务，适合首次验证 token；做探针时同时设 `UNICOM_EXTRAS=off` |
| `unicom_debug` | 否 | 设 `on` 打印主脚本原始请求报文，排查接口时用 |

**多账号**：`unicom_ck` 每行填写一个账号的 Cookie（换行分隔）；主脚本与扩展任务都会按账号逐个执行，请保持串行，不要为同一批账号再建并发任务。

## 抓包获取 `ecs_token`

1. 手机安装 Reqable / Proxyman，信任证书并开启 HTTPS 抓包；
2. 打开「中国联通」App，进入首页签到 / 积分 / 我的红包等页面，触发 `act.10010.com` 或 `activity.10010.com` 的请求；
3. 任选一条发往 `act.10010.com` 或 `activity.10010.com` 的请求，打开「请求头」，复制整个 `Cookie` 值；
4. 确认 Cookie 里包含 `ecs_token=eyJ...`（很长的 JWT，通常以 `eyJ` 开头）；如果 Cookie 里没有手机号，手动在末尾补 `; custId=你的11位手机号`；
5. 把整串 Cookie 填入青龙环境变量 `unicom_ck`（一个账号一行）。

### 首次只读探针

在 `Unicom/中国联通/` 目录执行：

```bash
unicom_probe=on UNICOM_EXTRAS=off python3 unicom_daily.py
```

看到账号状态为已登录、正常返回签到/红包/积分信息后，再正常运行完整任务：

```bash
python3 unicom_daily.py
```

也可以分别运行主脚本和扩展任务：

```bash
node unicom_signin.js
python3 unicom_extras.py --cache .unicom_ck.json --tasks farm,welfare,slot
```

## 青龙部署

在青龙面板手动新建一个任务（不在自动建任务白名单里；依赖文件会把 `chinaUnicom.py`、`unicom_tasks.py`、`cu_tasks/` 一并拉取）：

- 命令：`task qishan-code_QLong-Idea_main/Unicom/中国联通/unicom_daily.py`（`work_dir` 设为 `/ql/data/scripts/qishan-code_QLong-Idea_main/Unicom/中国联通`；不要写成 `cd ... && python3 ...`，新版青龙会把 `cd` 当作脚本名导致空跑）
- 定时：建议 `45 8 * * *`（每天 08:45）
- 环境变量：`unicom_ck` 必填；保持 `unicom_all=on`（默认）、`unicom_cmf=off`、`unicom_woread=on`（想缩短时间可设 `off`）、`UNICOM_EXTRAS=on`（默认）；需要推送保持 `unicom_push=on`。
- Python 依赖：`requests`、`httpx`、`pycryptodome`、`gmssl`（根目录 `requirements.txt` 已列出）；`unicom_signin.js` 是纯 Node 脚本，无第三方 npm 依赖。
- 日志中会分别看到 `[unicom] 1/2`、`[unicom] 2/2` 和 `[extras]` 前缀。

## 已知状态与注意事项

- **授权有效期**：上游实测 `ecs_token` 至少可跨天使用（≥25 小时）；本仓库未带自动登录/短信登录管理台与 `unicom_auto_login.py` / `cap_solver.py`（需要 Chrome/Playwright 和点选验证码），`ecs_token` 过期后日志会出现 `0001 未登录` / `ecs_token 已失效`，重新抓包替换 `unicom_ck` 即可。
- **上游活动已结束/失效属正常现象**，不要误判为脚本故障：`联通祝福` 域名 `wocare.unisk.cn` 公网 DNS 不存在（NXDOMAIN）；`天天领现金` 抽奖成功但立减金可能为 0；`联通阅读` 活动余额 0 或活动失效；`联通爱听`、`沃云手机` 可能登录失败；`安全管家` 积分 0/任务未完成；`联通云盘` 抽奖活动可能不在有效期；`福利商城九宫格`/`好运开转` 活动结束后上游返回 `findActivity: code=3 亲,活动已经结束了`，本仓库会按跳过处理并正常退出（退出码 0）。
- **不要连着并发跑多个号**：主脚本和扩展任务会共享 `.unicom_ck.json` 缓存，多账号在同一个入口内串行执行；如果拆成多个任务请避免同一账号同时运行。
- **运行缓存**：`.unicom_ck.json`（主脚本/入口写入）和 `unicom_token_cache*.json`（`chinaUnicom.py` 写入）都含登录态，已被 `.gitignore` 忽略，不会入库。

## 免责声明

脚本来源于开源仓库并仅做移植适配，仅供个人学习与本人账号自动化使用，与中国联通官方无关联；活动接口可能随时发生变化，使用风险由使用者自行承担。
