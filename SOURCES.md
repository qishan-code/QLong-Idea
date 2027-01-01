# 来源与致谢

本仓库是独立维护的脚本集合，不是任何仓库的 fork。以下记录当前各 App 脚本的来源与适配范围，便于追溯原作者和后续更新参考。

| 本仓库目录/文件 | 来源仓库 | 原作者/整理者 | 说明 |
|-----------------|----------|---------------|------|
| `CMCC/中国移动/cmcc_*.py`、`flow.js`、`辽宁/liaoning.py`、docs/images/fixtures | [mli84/cmcc-auto-checkin](https://github.com/mli84/cmcc-auto-checkin) | mli84 及贡献者 | 中国移动 App 签到与活动自动化基础版本；本仓库在其基础上做青龙目录与配置适配、持续修复活动接口 |
| `CMCC/移动云盘/cmcc_yunpan.py` | [Le0nByte/QL_TimingScript](https://github.com/Le0nByte/QL_TimingScript) 中的 `中国移动云盘.py` | Echo | 适配为单文件版，仅接入移动云盘签到；保留原作者署名 |
| `Unicom/中国联通/unicom_signin.js`、`chinaUnicom.py` | [yang7758258/ohhh_QL-Script](https://github.com/yang7758258/ohhh_QL-Script) v1.3 | Mist / yang7758258 | 联通主签到 + 10 个活动模块 |
| `Unicom/中国联通/cu_tasks/`、`unicom_extras.py` | [yule153604/cu-tools](https://github.com/yule153604/cu-tools)（经 [bestmjj/carrier-daily](https://github.com/bestmjj/carrier-daily) 整理） | yule153604 / bestmjj | cu-tools 任务实现与 3 个扩展任务（通通乡村、福利商城九宫格、好运开转） |
| `Unicom/中国联通/unicom_daily.py`、`unicom_tasks.py`、`unicom_extras.py` 适配层 | 本仓库在 carrier-daily 基础上移植 | qishan-code | 串联主脚本与扩展任务、去掉 stdin/JSON 协议、改为读取 `.unicom_ck.json`，便于青龙单任务运行 |
| `Ali/阿里云盘/aliyunpan.py` | [smallfawn/QLScriptPublic](https://github.com/smallfawn/QLScriptPublic) 中的 `daily/aliyunpan.py` | smallfawn | 仅抽取阿里云盘每日签到；增加 stdout 日志和 refresh_token 轮换缓存适配 |

说明：

- 本仓库只从上述仓库摘取个人实际使用的脚本，不整仓搬运，也不向其上游仓库推送任何提交。
- 中国移动、移动云盘、中国联通的授权字段和抓包方式各不相同，具体见各 App 目录的 README。
- 各上游作者/仓库的许可与使用条款请以原仓库为准；本仓库仅做个人使用范围内的整理与适配。
