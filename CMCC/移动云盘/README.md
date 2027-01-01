# 中国移动云盘（云朵中心 / 云盘 AI豆）

中国移动云盘签到脚本，与「中国移动」App 脚本的凭证完全独立，**不读取 `config.json`**，只读取环境变量。

- **来源**：[Le0nByte/QL_TimingScript](https://github.com/Le0nByte/QL_TimingScript) 中的 `中国移动云盘.py`（原作者 Echo），适配为单文件版，仅接入移动云盘签到；保留原作者署名。
- **文件**：`cmcc_yunpan.py`（单文件即可运行；青龙里不需要额外的依赖脚本）。
- **依赖**：`httpx`、`requests`（已列入根目录 `requirements.txt`）。

## 功能

- 云朵中心 / 云盘专属 AI豆签到、日常任务、记录豆领取、备份/通知任务及活动巡检；
- 支持多账号（`ydyp_ck` 用 `@` 分隔）；
- 提供只读自检 `--check`，不签到、不领豆、不抽奖。

## 环境变量

| 变量 | 必需 | 说明 |
|------|------|------|
| `ydyp_ck` | 是 | `authorization#手机号[#jwtToken][#deviceId]`，多账号用 `@` 分隔；一般填 `authorization#手机号` 即可 |
| `ydyp_ua` | 是 | 自己手机的完整 User-Agent（含结尾 `MCloudApp/版本`）；必须与设备令牌配套 |
| `ydyp_device_token` | 强烈建议 | 真机设备令牌（约 88 字符 base64）；不填时签到/领记录豆可能返回 `614` |
| `ydyp_device_id` | 否 | 全局默认设备号 UUID；留空时脚本按账号手机号派生 |
| `ydyp_upload_fill` | 否 | 是否补足上传任务，默认 `0`；上游实测该通道无效，建议保持 `0` |

## 抓包获取授权

1. 手机安装 Reqable 并信任证书，开启 HTTPS 抓包（没有 root 的手机若 App 拒绝抓包，可先用浏览器登录云朵中心 H5 `m.mcloud.139.com` 拿 `authorization`，但 `ydyp_ua` 和 `ydyp_device_token` 仍需从 App 请求里取）。
2. 打开「中国移动云盘」App，进入云朵中心 / AI豆页面，让页面产生 `m.mcloud.139.com` 请求。
3. 任选一条发往 `m.mcloud.139.com`（或 `user-njs.yun.139.com`）的请求，复制请求头：
   - `authorization`：整串复制，通常形如 `Basic bW9iaWxl...`，作为 `ydyp_ck` 第 1 段；
   - `User-Agent`：整串复制，填到 `ydyp_ua`。
4. 取设备令牌 `ydyp_device_token`：在抓包记录里搜 `receiveV3`，打开那条 POST，复制请求体里的 `deviceId` 整串（约 88 字符 base64，形如 `AbCd...==`）；如果暂时没有 `receiveV3`，也可以看 `startSignIn` 请求 URL 参数里的 `deviceId`，或 `exchangeV3` 请求体里的 `deviceId`。**不要**把 `tyrzLogin` 请求体里的 UUID 设备号当成这个设备令牌。
5. 拼接 `ydyp_ck`：
   ```text
   authorization#手机号
   ```
   例如：
   ```text
   ydyp_ck=Basic bW9iaWxl...xxx#13800000000
   ```
   也可以在手机号后追加可选的第 3、4 段：`authorization#手机号#jwtToken#deviceId`。多账号用 `@` 分隔。

## 运行

```bash
# 先跑只读自检（不签到、不领豆、不抽奖）
python3 cmcc_yunpan.py --check

# 正常运行
python3 cmcc_yunpan.py
```

青龙面板中在环境变量里配置 `ydyp_ck`、`ydyp_ua`、`ydyp_device_token`（以及可选的 `ydyp_device_id`、`ydyp_upload_fill`）即可；命令示例：

```bash
task qishan-code_QLong-Idea_main/CMCC/移动云盘/cmcc_yunpan.py
```

（`work_dir` 设为 `/ql/data/scripts/qishan-code_QLong-Idea_main/CMCC/移动云盘`；不要用 `cd ... && python3 ...`，新版青龙会在前面自动补 `task `。）

推荐定时为每天 4 次（8/10/12/15 点，脚本头部已带 `# cron: 0 0 8,10,12,15 * * *`，面板订阅白名单命中后会自动建任务）。

## 注意事项

- **独立授权**：云盘与中国移动 App 是两套授权；虽然两端 AI豆属于同一产品/数值可能同步，但 `ydyp_ck` 不能拿去当移动 App 的 `app_token`，反之亦然。
- **不要多个号并发执行**：`ydyp_ck` 多账号用 `@` 分隔后脚本会按顺序执行；不要把同一批账号再拆成多个任务同时跑，避免触发设备/账号风控。
- **返回码排查**：
  - `05050006 暂无权限`：`authorization` 已过期或复制不完整，重新抓包；
  - 签到/领记录豆返回 `614/615`：检查 `ydyp_device_token` 是否填写，以及 `ydyp_ua` 是否与抓包设备一致；
  - `authorization` 有效期约 30 天，过期后替换 `ydyp_ck` 即可。
- **凭证安全**：抓到的 `authorization`、`device_token`、`User-Agent` 属于账号敏感信息，只配置在本地青龙环境变量中，不要写进仓库文件。

## 免责声明

脚本来源于开源仓库并仅做单文件移植，仅供个人学习与本人账号自动化使用，与中国移动云盘官方无关联；使用风险与账号限制由使用者自行承担。
