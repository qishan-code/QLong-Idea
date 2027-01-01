# QLong-Idea

个人向的青龙面板自动化脚本集合：从多个开源仓库中**按需摘取**需要的脚本，统一做青龙适配和目录整理，不再跟随任何上游仓库，也不再是 fork。

> 与上游仓库没有 Git 关联，只做参考与来源记录；所有提交只推送到本仓库。

## 目录规范

按「**大企业 / App**」两级目录组织；每个 App 目录下都有独立的 `README.md`，说明来源、抓包方式、配置字段、运行方式和注意事项。

```text
QLong-Idea/
├── CMCC/                         # 中国移动
│   ├── 中国移动/                  # 中国移动 App（签到、充值日、评价、AI豆、秒杀、辽宁等）
│   └── 移动云盘/                  # 中国移动云盘（云朵中心 / 云盘 AI豆）
├── Unicom/                       # 中国联通
│   └── 中国联通/                  # 联通 App 主签到 + 10 个活动模块 + cu-tools 3 个扩展
├── Ali/                          # 阿里系
│   └── 阿里云盘/                  # 阿里云盘每日签到
├── README.md                     # 本文件
├── SOURCES.md                    # 各脚本的来源仓库与原作者
├── requirements.txt              # 全仓库 Python 依赖
└── .github/workflows/cmcc.yml    # 中国移动 App 的 GitHub Actions 定时任务
```

新增企业时，一级目录用企业英文名/缩写（如 `Ali`），二级目录用具体 App 名称（如 `支付宝`、`淘宝`、`天猫`、`饿了么`、`阿里云盘`），不再额外加 `daily` 之类的层级。

## 当前收录

| 目录 | 脚本入口 | 功能 | 授权方式 |
|------|----------|------|----------|
| `CMCC/中国移动` | `cmcc_sign.py` 等 | 移动 App 每日签到、周三充值日、评价有礼、AI豆苗、AI豆兑换、限时秒杀、话费查询、流量 Widget、辽宁活动 | `config.json`（`app_token` 等） |
| `CMCC/移动云盘` | `cmcc_yunpan.py` | 移动云盘云朵中心签到、任务、记录豆、活动巡检 | `ydyp_ck` / `ydyp_ua` / `ydyp_device_token` 等环境变量 |
| `Unicom/中国联通` | `unicom_daily.py` | 联通每日签到、任务中心、月签、红包、10 个活动模块、cu-tools 3 个扩展 | `unicom_ck` 环境变量 |
| `Ali/阿里云盘` | `aliyunpan.py` | 阿里云盘每日签到、领取当日奖励、容量查询 | `ALIYUN_ACCOUNTS` 环境变量 |

移动 App、移动云盘、中国联通、阿里云盘是**四套相互独立的授权**，互不通用，不要混填 Cookie/token。

## 快速开始

```bash
pip install -r requirements.txt
```

各 App 的具体配置与抓包步骤见对应目录的 README：

- [CMCC/中国移动/README.md](CMCC/中国移动/README.md)
- [CMCC/移动云盘/README.md](CMCC/移动云盘/README.md)
- [Unicom/中国联通/README.md](Unicom/中国联通/README.md)
- [Ali/阿里云盘/README.md](Ali/阿里云盘/README.md)

## 青龙面板订阅（新仓库）

在青龙面板 → 订阅管理 → 创建订阅：

| 字段 | 填写 |
|------|------|
| 名称 | `QLong-Idea` |
| 类型 | 公开仓库 |
| 链接 | `https://github.com/qishan-code/QLong-Idea.git` |
| 分支 | `main` |
| 定时规则 | `0 0 * * *` |
| 白名单 | `CMCC/中国移动/cmcc_sign\.py\|CMCC/中国移动/cmcc_wed\.py\|CMCC/中国移动/cmcc_rate\.py\|CMCC/中国移动/cmcc_seed\.py\|CMCC/中国移动/cmcc_gold\.py\|CMCC/中国移动/cmcc_seckill\.py\|CMCC/移动云盘/cmcc_yunpan\.py\|Unicom/中国联通/unicom_daily\.py\|Unicom/中国联通/unicom_signin\.js\|Unicom/中国联通/unicom_extras\.py\|Ali/阿里云盘/aliyunpan\.py` |
| 黑名单 | 留空 |
| 依赖文件 | `CMCC/中国移动/(cmcc_extra\|cmcc_session)\.py\|Unicom/中国联通/(unicom_tasks\.py\|chinaUnicom\.py\|cu_tasks/.*)` |

说明：

- 白名单里的文件会被复制并按 `# cron` 注释自动建任务；`cmcc_extra.py`、`cmcc_session.py`、`unicom_tasks.py`、`chinaUnicom.py`、`cu_tasks/` 只复制、不建任务。
- 中文目录名在 Linux 青龙容器内可以正常工作；脚本的 `Path(__file__).resolve().parent` 与 `__dirname` 定位方式已按新目录保持兼容。
- 首次拉取后建议关闭该订阅的「自动添加任务 / 自动删除任务」，避免之后手工修改任务命令后被重复建任务。
- 切换订阅路径后，原来指向旧仓库目录的任务命令需要同步改到新命名空间，例如 `.../qishan-code_QLong-Idea_main/CMCC/中国移动`。

### 推荐任务命令

迁移后命名空间目录通常是 `/ql/data/scripts/qishan-code_QLong-Idea_main/`（以面板实际显示为准）。青龙任务的命令请使用 Qinglong 原生 `task` 形式（并把 `work_dir` 设为脚本所在目录）；**不要写成 `cd ... && python3 ...`**，新版青龙会自动在命令前补 `task `，导致 `cd` 被当作脚本名、脚本空跑或报找不到文件：

```bash
# 移动每日签到（签到 + 领奖 + AI豆 + 拓展 + 周三充值日）
task qishan-code_QLong-Idea_main/CMCC/中国移动/cmcc_sign.py --tasks --games --wed --delay 1800

# 移动云盘（云盘 AI豆签到）
task qishan-code_QLong-Idea_main/CMCC/移动云盘/cmcc_yunpan.py

# 联通全任务（主脚本 + 10 个活动模块 + cu-tools 扩展）
task qishan-code_QLong-Idea_main/Unicom/中国联通/unicom_daily.py

# 阿里云盘每日签到
task qishan-code_QLong-Idea_main/Ali/阿里云盘/aliyunpan.py
```

其他脚本的定时建议、参数和注意事项见各 App 的 README。

### 配置与缓存位置

- **移动 App**：把 `CMCC/中国移动/config.example.json` 复制为 `CMCC/中国移动/config.json`，按 README 填写；多账号用 `config2.json`、`config3.json` 配合 `--config` 指定。脚本会在同目录生成 `.cmcc_*.json` 缓存。
- **移动云盘**：只读取 `ydyp_*` 环境变量，不读 `config.json`；在青龙环境变量里配置 `ydyp_ck`、`ydyp_ua`、`ydyp_device_token` 等。
- **中国联通**：在青龙环境变量里配置 `unicom_ck`（一个账号一行）；脚本会在 `Unicom/中国联通/` 目录写 `.unicom_ck.json` 和 `unicom_token_cache*.json` 缓存。
- **阿里云盘**：在青龙环境变量里配置 `ALIYUN_ACCOUNTS`（`refresh_token#备注名`，多账号用 `&` 或换行分隔）；脚本会在 `Ali/阿里云盘/` 目录写 `.aliyunpan_tokens.json` 保存轮换后的新 token。
- 所有真实 `config*.json`、缓存、HAR 抓包都已被 `.gitignore` 忽略，**不要提交到仓库**。

## 多账号现状

当前各脚本保持原有入口与参数，多账号方式如下：

- 移动 App：复制 `config.json` 为 `config2.json` 等，任务命令加 `--config config2.json`；凭证缓存按手机尾号隔离。
- 移动云盘：`ydyp_ck` 内多个账号用 `@` 分隔。
- 中国联通：`unicom_ck` 内多个账号用换行分隔，脚本按账号串行执行。
- 阿里云盘：`ALIYUN_ACCOUNTS` 内多个账号用 `&` 或换行分隔，脚本按账号串行执行。

按 App 使用 JSON 数组（`[{...}, {...}]`）统一管理多账号字段的方案尚未改造脚本；后续新增/迁移脚本时可在此基础上演进，迁移时先保证现有青龙任务不受影响。

## 来源与声明

- 来源仓库、原作者和适配说明见 [SOURCES.md](SOURCES.md)。
- 本仓库仅用于个人学习、技术研究与本人账号的自动化，与各运营商/企业官方无任何关联；使用脚本可能触发平台风控或违反活动规则，请自行评估并控制运行频率。凭证泄露、账号受限等风险由使用者自行承担。
