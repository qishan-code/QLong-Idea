#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""阿里云盘每日签到（QLong-Idea 青龙适配版）

来源：smallfawn/QLScriptPublic 的 daily/aliyunpan.py
new Env('阿里云盘签到');
cron: 10 6,18 * * *

环境变量说明:
变量名: ALIYUN_ACCOUNTS
格式: refresh_token#备注名 & refresh_token2#备注名2
提示: 多个账号用 & 或换行分隔；内部参数用 # 分隔。
进入网页端阿里云盘（https://www.alipan.com/），登录后按 F12 打开开发者工具，
在控制台执行：
    JSON.parse(localStorage.getItem("token")).refresh_token
把得到的 refresh_token 填到 ALIYUN_ACCOUNTS，可拼接 #备注名。

本仓库适配:
- 日志输出到 stdout，便于青龙面板采集完整运行日志；
- 刷新后若服务端下发新的 refresh_token，会写入同目录 .aliyunpan_tokens.json
  （已被 .gitignore 忽略），下次运行优先使用新 token；环境变量仍保存最初的
  refresh_token 即可，不必每次手工更新；
- 若缓存 token 失效，会自动回退到环境变量里的 refresh_token 重试一次。
"""

from __future__ import annotations

import hashlib
import json
import logging
import os
import random
import re
import sys
import time
from pathlib import Path
from typing import Dict

import requests

HERE = Path(__file__).resolve().parent
TOKEN_CACHE = HERE / ".aliyunpan_tokens.json"

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s",
    stream=sys.stdout,
)
logger = logging.getLogger("AliYun")


def _cache_key(env_token: str) -> str:
    """按环境变量中的原始 refresh_token 生成缓存键（不直接把 token 写入文件名/日志）。"""
    return hashlib.sha256(env_token.encode("utf-8")).hexdigest()


def _load_cache() -> Dict[str, dict]:
    try:
        if TOKEN_CACHE.exists():
            data = json.loads(TOKEN_CACHE.read_text(encoding="utf-8"))
            if isinstance(data, dict):
                return data
    except Exception as exc:  # noqa: BLE001 - 缓存损坏不应导致任务中断
        logger.warning("读取 token 缓存失败，将使用环境变量中的 refresh_token: %s", exc)
    return {}


def _save_cache(cache: Dict[str, dict]) -> None:
    try:
        TOKEN_CACHE.parent.mkdir(parents=True, exist_ok=True)
        tmp = TOKEN_CACHE.with_suffix(".tmp")
        tmp.write_text(json.dumps(cache, ensure_ascii=False, indent=2), encoding="utf-8")
        os.replace(tmp, TOKEN_CACHE)
        try:
            os.chmod(TOKEN_CACHE, 0o600)
        except OSError:
            pass
    except Exception as exc:  # noqa: BLE001
        logger.warning("写入 token 缓存失败: %s", exc)


class ALiYun:
    def __init__(self, name: str, refresh_token: str):
        self.session = requests.Session()
        self.name = name
        self.refresh_token = refresh_token
        self.access_token = ""
        self.last_error = ""
        self.headers = {
            "User-Agent": (
                "Mozilla/5.0 (iPhone; CPU iPhone OS 15_0 like Mac OS X) "
                "AppleWebKit/605.1.15 (KHTML, like Gecko) Mobile/15E148 "
                "AlphaDrive/3.0.0"
            ),
            "Content-Type": "application/json; charset=utf-8",
        }

    def _refresh_access_token(self) -> bool:
        """刷新 access_token。"""
        url = "https://auth.aliyundrive.com/v2/account/token"
        payload = {"grant_type": "refresh_token", "refresh_token": self.refresh_token}
        try:
            res = self.session.post(url, json=payload, timeout=15).json()
            if res.get("access_token"):
                self.access_token = res["access_token"]
                # 服务端可能下发新的 refresh_token，保存在内存中由 main 落盘
                if res.get("refresh_token"):
                    self.refresh_token = res["refresh_token"]
                return True
            self.last_error = str(res.get("message") or res.get("code") or "未知错误")
            logger.error("[%s] 刷新 Token 失败: %s", self.name, self.last_error)
            return False
        except Exception as exc:  # noqa: BLE001
            self.last_error = str(exc)
            logger.error("[%s] 刷新请求异常: %s", self.name, exc)
            return False

    def check_in(self) -> Dict:
        """执行签到。"""
        url = "https://member.aliyundrive.com/v1/activity/sign_in_list"
        headers = {**self.headers, "Authorization": f"Bearer {self.access_token}"}
        try:
            return self.session.post(
                url,
                params={"_rx-s": "mobile"},
                json={"isReward": False},
                headers=headers,
                timeout=15,
            ).json()
        except Exception as exc:  # noqa: BLE001
            return {"success": False, "message": str(exc)}

    def get_reward(self, day: int) -> str:
        """领取当日签到奖励。"""
        url = "https://member.aliyundrive.com/v1/activity/sign_in_reward"
        headers = {**self.headers, "Authorization": f"Bearer {self.access_token}"}
        try:
            res = self.session.post(
                url,
                params={"_rx-s": "mobile"},
                json={"signInDay": day},
                headers=headers,
                timeout=15,
            ).json()
            return res.get("result", {}).get(
                "notice", res.get("message", "未获取到奖励明细")
            )
        except Exception:  # noqa: BLE001
            return "奖励领取请求异常"

    def get_capacity(self) -> str:
        """查询容量。"""

        def fmt(size: int) -> str:
            return f"{size / 1024 / 1024 / 1024:.2f} GB" if size > 0 else "0 GB"

        url = "https://api.aliyundrive.com/adrive/v1/user/driveCapacityDetails"
        headers = {**self.headers, "Authorization": f"Bearer {self.access_token}"}
        try:
            res = self.session.post(url, json={}, headers=headers, timeout=15).json()
            return (
                f"总空间: {fmt(res.get('drive_total_size', 0))}\n"
                f"已用空间: {fmt(res.get('drive_used_size', 0))}"
            )
        except Exception:  # noqa: BLE001
            return "容量查询失败"

    def run(self, env_token: str) -> str:
        logger.info("--- 账号 [%s] 开始签到 ---", self.name)
        ok = self._refresh_access_token()
        if not ok and self.refresh_token != env_token:
            logger.warning("[%s] 缓存 token 刷新失败，回退使用环境变量中的 token 重试", self.name)
            self.refresh_token = env_token
            self.last_error = ""
            ok = self._refresh_access_token()
        if not ok:
            reason = self.last_error or "refresh_token 无效或已过期"
            return f"[{self.name}] ❌ 登录失效: {reason}"

        res = self.check_in()
        if not res.get("success"):
            return f"[{self.name}] ❌ 签到失败: {res.get('message', '未知错误')}"

        count = res.get("result", {}).get("signInCount", 0)
        reward_info = self.get_reward(count)
        cap_info = self.get_capacity()

        return (
            f"【{self.name}】签到成功！\n"
            f"本月累计签到: {count} 天\n"
            f"本次奖励: {reward_info}\n"
            f"{cap_info}"
        )


def main() -> int:
    raw_conf = os.getenv("ALIYUN_ACCOUNTS", "").strip()
    if not raw_conf:
        logger.error("未找到环境变量 ALIYUN_ACCOUNTS")
        return 1

    accounts = []
    for idx, raw_entry in enumerate(re.split(r"[&\n]+", raw_conf)):
        entry = raw_entry.strip()
        if not entry:
            continue
        parts = entry.split("#", 1)
        token = parts[0].strip()
        name = parts[1].strip() if len(parts) > 1 and parts[1].strip() else f"账号{idx + 1}"
        if not token:
            logger.warning("账号 [%s] 缺少 refresh_token，跳过", name)
            continue
        accounts.append((name, token))

    if not accounts:
        logger.error("ALIYUN_ACCOUNTS 中没有有效的 refresh_token")
        return 1

    cache = _load_cache()
    final_reports = []

    for idx, (name, env_token) in enumerate(accounts):
        key = _cache_key(env_token)
        cached = cache.get(key)
        cached_token = ""
        if isinstance(cached, dict):
            cached_token = str(cached.get("refresh_token") or "").strip()
        initial_token = cached_token or env_token

        client = ALiYun(name, initial_token)
        try:
            report = client.run(env_token)
            final_reports.append(report)
        except Exception as exc:  # noqa: BLE001
            logger.error("[%s] 运行异常: %s", name, exc)
            final_reports.append(f"[{name}] 运行发生异常")

        # 只要刷新过程拿到了新 token，即使签到接口异常也先落盘，避免旧 token 失效
        if client.refresh_token and client.refresh_token != initial_token:
            cache[key] = {
                "refresh_token": client.refresh_token,
                "updated_at": int(time.time()),
            }
            _save_cache(cache)

        if idx < len(accounts) - 1:
            time.sleep(random.randint(3, 8))

    if final_reports:
        print(
            "阿里云盘签到报告\n" + "=" * 20 + "\n" + "\n\n".join(final_reports),
            flush=True,
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
