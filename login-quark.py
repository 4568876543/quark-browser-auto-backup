#!/usr/bin/env python3
"""登录夸克网盘 - 使用已有 cookies"""

import json
import os
import sys
import time
from datetime import datetime
from playwright.sync_api import sync_playwright

CHROME_URL = "http://localhost:9222"
COOKIES_FILE = "/root/quark-backup-fix/cookies.json"

def log(msg):
    ts = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    print(f"[{ts}] {msg}")

def load_cookies():
    if not os.path.exists(COOKIES_FILE):
        log(f"❌ Cookies 文件不存在：{COOKIES_FILE}")
        return None
    
    with open(COOKIES_FILE, 'r') as f:
        return json.load(f)

def inject_cookies():
    """注入 cookies 到浏览器"""
    log("🔐 开始注入 cookies...")
    
    cookies = load_cookies()
    if not cookies:
        return False
    
    try:
        p = sync_playwright().start()
        browser = p.chromium.connect_over_cdp(CHROME_URL, timeout=30000)
        log(f"✅ 已连接到 Chrome")
        
        context = browser.contexts[0] if browser.contexts else browser.new_context()
        page = context.pages[0] if context.pages else context.new_page()
        
        # 添加 cookies
        context.add_cookies(cookies)
        log(f"✅ 已注入 {len(cookies)} 个 cookies")
        
        # 访问夸克网盘验证登录
        log("🔄 验证登录状态...")
        page.goto("https://pan.quark.cn/", timeout=30000)
        time.sleep(5)
        
        # 截图验证
        screenshot = "/root/quark-browser/login_verify.png"
        page.screenshot(path=screenshot, full_page=True)
        log(f"📸 截图：{screenshot}")
        
        # 检查是否登录成功
        body_text = page.query_selector('body').inner_text()
        if '登录' in body_text[:200] or '手机登录' in body_text:
            log("❌ 登录失败，cookies 可能已过期")
            return False
        
        log("✅ 登录成功！")
        
        page.close()
        browser.close()
        p.stop()
        return True
        
    except Exception as e:
        log(f"❌ 错误：{e}")
        import traceback
        log(traceback.format_exc())
        return False

if __name__ == '__main__':
    success = inject_cookies()
    sys.exit(0 if success else 1)
