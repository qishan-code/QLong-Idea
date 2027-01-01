# 中国移动 App 自动化脚本

基于抓包分析的中国移动 App 活动自动化脚本，覆盖签到、周三充值日、评价有礼、AI豆苗、AI豆兑换、假期限时秒杀、话费余额查询与流量 Widget。

- **来源**：[mli84/cmcc-auto-checkin](https://github.com/mli84/cmcc-auto-checkin)（非 fork；本仓库独立维护，只摘取并适配需要的脚本，不向上游推送）。
- **适配**：所有脚本的 `--config` 默认读取脚本同目录的 `config.json`；`cmcc_flow.py` 从同目录读取 `flow.js` 与 `fixtures/flow_sample.json`；辽宁脚本从上级目录 `CMCC/中国移动` 导入 `cmcc_sign` 与读取配置。
- **独立授权**：移动云盘签到使用另一套 `ydyp_*` 环境变量，不在本目录，见 [../移动云盘/README.md](../移动云盘/README.md)。

## 文件一览

| 文件 | 功能 | 频率建议 |
|------|------|----------|
| `cmcc_sign.py` | 每日签到、自动领取累计/连签奖励、AI豆任务、拓展活动、周三充值日 | 每天 1 次 |
| `cmcc_wed.py` | 周三充值日：每日任务 + 抽拼图 + 集齐自动领券 + 场次秒杀 | 每天 1 次（秒杀仅周三） |
| `cmcc_rate.py` | 评价有礼：每周满分评价得评价币，攒够自动兑换话费/流量券 | 每周 1 次 |
| `cmcc_seed.py` | AI豆苗养成记：签到、浏览/直播/分享任务、领取阳光值 | 每天 1 次 |
| `cmcc_gold.py` | 签到专属 AI豆兑换话费券（5元→2元→1.5元→1元 顶格兑） | 每天 1 次 |
| `cmcc_seckill.py` | 假期限时秒杀（如 5 元话费加赠券） | 仅活动期 |
| `cmcc_fee.py` | 话费余额查询并推送（会话仅约 180 秒，须抓完立刻跑，不适合定时） | 手动 |
| `cmcc_flow.py` + `flow.js` | 流量余量 → iPhone 桌面 Widget（每 15 分钟刷新；`t` 有效期内无需重抓包） | Mac 常驻每 15 分钟 |
| `辽宁/liaoning.py` | 辽宁移动专属活动（充值先领券抽奖），说明见 [docs/liaoning.md](docs/liaoning.md) | 辽宁号码每天 1 次 |
| `cmcc_session.py` | 会话现签/恢复模块（被其他脚本导入，也可单独抓 HAR 导入模板） | 依赖模块 |
| `cmcc_extra.py` | 拓展活动模块（被 `cmcc_sign.py` 导入） | 依赖模块 |
| `config.example.json` | 配置示例 | — |
| `images/`、`docs/`、`fixtures/`、`test_flow_widget.mjs` | 抓包截图、辽宁活动说明、流量 Widget 离线样本与测试 | — |

## 快速开始

以下命令在 `CMCC/中国移动/` 目录执行：

```bash
pip install -r ../../requirements.txt
cp config.example.json config.json      # 填入凭证（见下一节）
python3 cmcc_sign.py                    # 首次运行
python3 cmcc_sign.py --dry-run          # 或先只查状态，不做任何操作
```

运行后按手机尾号生成凭证缓存文件 `.cmcc_jwt_cache_<尾号>.json`。

## 获取凭证

1. 手机安装抓包工具（Proxyman / Charles / Stream 等），对 App 开启 HTTPS 抓包；
2. 打开「中国移动」App → 我的 → 签到领流量，进入签到页；
3. 找到 `wx.10086.cn/qwhdsso/appTokenLogin` 的 POST 请求；
4. 复制请求体里 `token` 字段完整值填入 `config.json` 的 `app_token`（形如 `JSESSIONID=xxx; UID=xxx; ...; ticketID=NingBo`，尾部属性标记可留可删）；
5. 同一请求体里的 `provinceCode`、`cityCode` 抄到 `province_code`、`city_code`。

![appToken 抓包位置示例](images/app-token-capture.png)

脚本会用 `app_token` 登录并续签长期凭证（jwt），每次运行优先用 jwt 续期，失败后回落 `app_token`。

> **实测提示（2026-10-22）**：jwt 免票据续期已失效，`app_token` 是唯一有效凭证；`app_token` 自身会话闲置时由 `cmcc_session.py` 自动现签恢复，不需要人工重抓（例外：一键登录票据 `t` 到期后需重抓）。

`app_token` 绑定 App 原生登录会话，App 内**退出登录、切换账号或重新登录**都会使其立即失效。凭证属于账号敏感信息，只在本地使用，切勿外传或提交到 git。

### 自动恢复与风控（`cmcc_session.py`）

`appTokenLogin` 的 JSESSIONID 会话闲置约 1~3.5 小时会被服务端回收。脚本在收到过期错误时会自动调用 `client.app.coc.10086.cn` 的 `autoLogin` 现签会话并重试，无需常驻保活。

**限频（重要）**：`autoLogin` 本质是一次 App 一键登录，调用过于频繁会触发行为风控（先 `214100` 请求疑似存在风险，再 `214103` 登录过于频繁，可能需人脸识别解封）。脚本已内置：

- 现签结果落盘 `.cmcc_mint_<尾号>.json`，跨进程复用 8 小时；
- 两次现签至少间隔 10 分钟，多脚本不会同时抢签；
- 命中风控码后自动静默（10 分钟 / 2 小时 / 24 小时等），期间直接跳过登录；
- 一轮脚本里登录失败后，后续活动不重复登录。

**不要**为了“保活”而高频运行脚本或轮询现签；已被风控时先到 App 内完成验证并暂停定时任务至少一天。

**抓包取一键登录模板**：`t`（一键登录票据）约 30 天到期，或在 App 内重新登录后作废，此时必须重抓一次 `uamonekeylogin` 并导入：

```bash
python3 cmcc_session.py --har ~/Desktop/xxx.har   # 存 profile（t 到期后需重抓）
python3 cmcc_session.py --print-template          # 打印模板，供 CI 用
python3 cmcc_session.py --refresh                 # 手动现签一张（调试用）
python3 cmcc_session.py --show                    # 查看当前会话剩余有效期
python3 cmcc_session.py --self-test               # 离线自检（无需抓包）
```

抓包要求：过滤 `uamonekeylogin`，App **冷启动**一次（先杀进程再打开）；若刚在 App 内重新登录，重登后要立刻重抓。profile 按手机尾号存为 `.cmcc_session_<尾号>.json`（含凭证，已被 `.gitignore` 忽略）。

## 配置说明（`config.json`）

各字段均可被同名环境变量覆盖（适合 CI/Actions）：

| 字段 | 说明 | 默认/环境变量 |
|------|------|---------------|
| `app_token` | App 票据，抓包获取 | 必填（`CMCC_APP_TOKEN`） |
| `phone` | 手机号 | 必填（`CMCC_PHONE`） |
| `coc3_ticket` | AI豆苗养成记凭证；通常无需手动配置，脚本会自动现签 | 选填（`CMCC_COC3_TICKET`） |
| `province_code` / `city_code` | 省/市编码 | 731 / 0731（`CMCC_PROVINCE_CODE` / `CMCC_CITY_CODE`） |
| `fee_session_cookie` | 话费查询用会话，见 `cmcc_fee.py` | 选填（`CMCC_FEE_SESSION`） |
| `serverchan_sendkey` | Server酱推送 | 选填（`CMCC_SERVERCHAN_SENDKEY`） |
| `bark_url` | Bark 推送，形如 `https://api.day.app/你的key` | 选填（`CMCC_BARK_URL`） |
| `activity_id` / `channel_id` / `carrier_operator` / `app_version_code` | 活动参数，一般照抄默认即可 | 已填好 |

**多账号**：复制 `config.json` 为 `config2.json` 填入另一号码，运行时加 `--config config2.json`。凭证缓存按手机尾号自动隔离，不会串号。

## 各脚本要点

### `cmcc_sign.py`（每日主脚本）

```bash
python3 cmcc_sign.py                                  # 常规签到（自动领累计/连签奖励）
python3 cmcc_sign.py --tasks --games --wed --delay 1800
python3 cmcc_sign.py --gold --config config.json      # 挂在主签到后一起跑 AI豆兑换
```

`--tasks --games --wed` 可一次跑签到 + 任务 + 游戏 + 周三充值日；`--delay` 为随机延迟时间上限，用于错峰。外部合作任务（去快手/淘宝/支付宝等）需要真实进入对方 App，脚本会跳过；同一天重复运行是服务端幂等的。

### `cmcc_wed.py`（周三充值日）

- 日常任务 + 抽拼图 + 集齐自动领券 + 场次秒杀；
- 秒杀专用任务建议单独建：`task qishan-code_QLong-Idea_main/CMCC/中国移动/cmcc_wed.py --seckill`（`work_dir` 同样设为 `CMCC/中国移动` 目录），仅活动期开启；
- 周三充值日拼图任务可以合并在 `cmcc_sign.py --wed` 里一起执行。

### `cmcc_rate.py`（评价有礼）

- 每周一跑一次；`python3 cmcc_rate.py --exchange` 会顺便用评价币兑换话费/流量券；
- 评价活动按周幂等，重复运行不会重复评价。

### `cmcc_seed.py`（AI豆苗养成记）

- 签到、浏览/直播/分享任务、领取阳光值；`--dry-run` 只查状态，`--no-sign` 跳过签到只做任务；
- 一般由 `cmcc_sign.py --seed` 串起来，也可以单独 `--config` 运行。

### `cmcc_gold.py`（AI豆兑换话费券）

- 按 5元 → 2元 → 1.5元 → 1元 顶格兑换；`--dry-run` 只查余额/档位不兑换；
- 与主脚本共用同一份 `config.json`，可单独定时或由 `cmcc_sign.py --gold` 调用。

### `cmcc_seckill.py`（假期限时秒杀）

- 活动期使用，无场次的非活动日退出码为 1 属正常；
- 运行前先确认活动仍在有效期，长期无活动可禁用对应任务。

### `cmcc_fee.py`（话费余额查询）

- `fee_session_cookie`（`jsessionid-cmcc`）只有约 180 秒寿命，抓包后要立刻运行，**不能放进定时任务**；
- 抓包位置示例见 `images/fee-session-capture.png`。

### `cmcc_flow.py` + `flow.js`（流量 Widget）

- 面向 macOS + iPhone Scriptable Widget：每 15 分钟读流量余量并写入 iCloud Drive；
- 依赖同目录 `flow.js` 和 `fixtures/flow_sample.json`；青龙容器内没有 iCloud 目录，**不要把它建成青龙任务**；
- 自检：`python3 cmcc_flow.py --self-test`；Widget 测试：`node test_flow_widget.mjs`。

### `辽宁/liaoning.py`（辽宁移动专属活动）

仅限辽宁移动实名号码，其他号码会被活动地域校验拦截。脚本从上级目录导入 `cmcc_sign`，默认读 `CMCC/中国移动/config.json`，建议用 `config3.json` 单独存放辽宁号码配置：

```bash
# 在 CMCC/中国移动/ 目录
python3 辽宁/liaoning.py --config config3.json
python3 辽宁/liaoning.py --config config3.json --dry-run
```

活动玩法、限制与未自动化的任务缺口见 [docs/liaoning.md](docs/liaoning.md)。

## 定时任务与注意事项

- **推荐频率**：主签到每天 1 次（可带 `--delay 1800`）；评价每周 1 次；秒杀仅活动期；话费查询手动；流量 Widget 在 Mac 上每 15 分钟。
- **多账号与并发**：同一账号不要同时运行多个脚本（会互踢会话/触发限频）；多个号码建议串行执行或用 `--delay` 错开，不同号码使用各自的 `config*.json`。
- **抓包频率**：`app_token` 或模板 `t` 失效时才需要重抓；如果日志只是提示 jwt 续期失败但主流程成功，属预期现象，不用重抓。
- **活动变更**：活动接口随 App 版本与运营策略可能随时失效；接口报错时先确认活动是否已结束，不要直接高频重试。

## 青龙面板部署（新目录）

- 订阅与白名单见仓库根 [README](../../README.md#青龙面板订阅新仓库)。
- 脚本目录通常为 `/ql/data/scripts/qishan-code_QLong-Idea_main/CMCC/中国移动/`，配置放在该目录的 `config.json`。
- 自动任务建好后，建议把主签到命令改为：

```bash
task qishan-code_QLong-Idea_main/CMCC/中国移动/cmcc_sign.py --tasks --games --wed --delay 1800
```

（`work_dir` 设为 `/ql/data/scripts/qishan-code_QLong-Idea_main/CMCC/中国移动`；不要写 `cd ... && python3 ...`，新版青龙会自动在命令前补 `task `。）

- 依赖：`requests`、`httpx`、`cryptography`（`httpx` 用于同企业另一 App 的云盘脚本；`cryptography` 用于话费查询）。
- 不自动建任务的两个脚本：`cmcc_fee.py`（会话太短）和 `cmcc_flow.py`（macOS iCloud Widget 场景）。

## 免责声明

本项目基于抓包分析的活动接口实现，仅供自动化技术学习与个人效率研究，与中国移动官方无任何关联。使用脚本自动签到、领奖、限时秒杀、满意度评价等操作，可能违反中国移动 App 用户协议及相关活动规则，并可能导致账号被风控、奖励清零、限制或封禁；活动接口可能随时变更或失效。涉及凭证均为账号敏感信息，请妥善保管、切勿外传，因凭证泄露造成的账号损失由使用者自行承担。
