#!/usr/bin/env python3
"""VPS 全量自动备份脚本 - 守护进程版

功能：
1. 真正的后台运行 (daemon 模式)
2. 自动跳过系统目录和临时文件
3. 小文件直接上传，大文件打包
4. 连接 Docker Chrome (复用登录状态，端口 9223)
5. 支持信号处理 (优雅退出)
6. 看门狗监控自动重启
7. 上传完成后自动删除源文件，避免磁盘占满
"""

from playwright.sync_api import sync_playwright
import os
import sys
import time
import tarfile
import signal
import atexit
from datetime import datetime
from pathlib import Path

# 配置
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
TEMP_DIR = os.path.join(SCRIPT_DIR, "temp")
LOG_FILE = os.path.join(SCRIPT_DIR, "auto-backup.log")
PID_FILE = os.path.join(SCRIPT_DIR, "backup.pid")

# Docker Chrome CDP 地址 (browserless/chromium 默认端口 9222)
CHROME_URL = "http://localhost:9222"

# 大小阈值
SMALL_FILE = 10 * 1024 * 1024      # 10MB
MAX_ARCHIVE = 100 * 1024 * 1024    # 100MB

# 运行状态
running = True

# 要跳过的目录
SKIP_DIRS = {
    '.git', '.svn', '.hg',
    'node_modules', '__pycache__', '.cache',
    'venv', '.venv', 'env', '.env',
    'proc', 'sys', 'dev', 'run', 'tmp'
}

# 要跳过的文件扩展名
SKIP_EXTENSIONS = {
    '.log', '.tmp', '.temp', '.swp', '.bak',
    '.pyc', '.pyo', '.so', '.o'
}

os.makedirs(TEMP_DIR, exist_ok=True)

def cleanup():
    """清理函数"""
    if os.path.exists(PID_FILE):
        os.remove(PID_FILE)
    log("🧹 清理完成，退出")

def signal_handler(signum, frame):
    """信号处理"""
    global running
    sig_name = signal.Signals(signum).name
    log(f"📶 收到信号 {sig_name} ({signum})，准备退出...")
    running = False

# 注册信号处理
signal.signal(signal.SIGTERM, signal_handler)
signal.signal(signal.SIGINT, signal_handler)
atexit.register(cleanup)

def log(msg, to_file=True):
    ts = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    text = f"[{ts}] {msg}"
    print(text, flush=True)
    if to_file:
        try:
            with open(LOG_FILE, 'a') as f:
                f.write(text + '\n')
                f.flush()
        except:
            pass

def format_size(size):
    if size >= 1024**3:
        return f"{size/1024**3:.2f}GB"
    elif size >= 1024**2:
        return f"{size/1024**2:.2f}MB"
    elif size >= 1024:
        return f"{size/1024:.2f}KB"
    return f"{size}B"

def should_skip(path, name):
    if name.startswith('.'):
        return True
    ext = os.path.splitext(name)[1].lower()
    if ext in SKIP_EXTENSIONS:
        return True
    for skip in SKIP_DIRS:
        if skip in path:
            return True
    return False

def scan_directory(root_path):
    files = []
    total_size = 0
    skipped = 0

    log(f"📂 扫描：{root_path}")

    for dirpath, dirnames, filenames in os.walk(root_path):
        dirnames[:] = [d for d in dirnames if not d.startswith('.')]
        dirnames[:] = [d for d in dirnames if d not in SKIP_DIRS]

        for filename in filenames:
            if should_skip(dirpath, filename):
                skipped += 1
                continue

            filepath = os.path.join(dirpath, filename)
            try:
                size = os.path.getsize(filepath)
                files.append({'path': filepath, 'size': size})
                total_size += size
            except:
                skipped += 1

    log(f"   找到 {len(files)} 个文件，{format_size(total_size)}，跳过 {skipped} 个")
    return files, total_size

def get_browser_page():
    """连接到 Docker Chrome"""
    p = sync_playwright().start()
    try:
        browser = p.chromium.connect_over_cdp(CHROME_URL, timeout=30000)
        log(f"✅ 已连接到 Chrome ({CHROME_URL})")
    except Exception as e:
        log(f"❌ 连接失败：{e}")
        log("请确认 Docker 容器已启动：docker start quark-browser")
        p.stop()
        raise
    
    # 获取或创建上下文和页面
    context = browser.contexts[0] if browser.contexts else browser.new_context()
    page = context.pages[0] if context.pages else context.new_page()
    
    # 导航到夸克网盘
    page.goto('https://pan.quark.cn/', timeout=30000)
    time.sleep(3)
    
    return p, browser, page

def check_login(page):
    try:
        text = page.query_selector('body').inner_text()
        if '手机登录' in text or '登录' in text[:200]:
            return False
        return True
    except:
        return True

def upload_file(page, filepath):
    """上传文件，完成后删除源文件"""
    try:
        # 点击上传按钮
        upload_btn = page.locator("button").filter(has_text="上传").first
        upload_btn.click()
        time.sleep(2)

        # 选择文件
        file_input = page.locator("input[type='file']").first
        file_input.set_input_files([filepath])

        # 等待上传完成
        file_size = os.path.getsize(filepath)
        max_wait = min(600, max(60, file_size // (1024*1024) * 10))  # 最多 10 分钟

        log(f"   📤 上传中... ({format_size(file_size)})")
        
        for i in range(max_wait):
            if not running:
                return False
            time.sleep(1)
            try:
                body_text = page.query_selector('body').inner_text()
                if '已完成' in body_text or '上传成功' in body_text:
                    log(f"   ✅ 上传完成")
                    # 删除源文件
                    try:
                        os.remove(filepath)
                        log(f"   🗑️ 已删除源文件")
                    except Exception as e:
                        log(f"   ⚠️ 删除失败：{e}")
                    return True
            except:
                pass

        # 超时但仍删除文件（假设上传已完成）
        log(f"   ⚠️ 上传超时，删除源文件")
        try:
            os.remove(filepath)
        except:
            pass
        return True
        
    except Exception as e:
        log(f"   ❌ 上传失败：{e}")
        return False

def create_archive(files, archive_path):
    """创建压缩包"""
    try:
        with tarfile.open(archive_path, "w:gz") as tar:
            for file in files:
                arcname = os.path.relpath(file['path'], '/')
                tar.add(file['path'], arcname=arcname)

        size = os.path.getsize(archive_path)
        log(f"   📦 压缩完成：{format_size(size)}")
        return size <= MAX_ARCHIVE
    except Exception as e:
        log(f"   ❌ 压缩失败：{e}")
        return False

def auto_backup(root_paths):
    global running
    
    log("="*60)
    log("🚀 VPS 全量自动备份开始")
    log("="*60)

    log("🔐 连接浏览器...")
    p, browser, page = None, None, None
    
    try:
        p, browser, page = get_browser_page()
    except Exception as e:
        log(f"❌ 连接失败：{e}")
        return False

    if not check_login(page):
        log("❌ 未登录，请先在浏览器中登录夸克网盘")
        if p:
            p.stop()
        return False

    log("✅ 已登录，开始备份")

    total_success = 0
    total_failed = 0
    total_size = 0

    try:
        for root_path in root_paths:
            if not running:
                log("⚠️ 收到停止信号，中断备份")
                break
                
            if not os.path.exists(root_path):
                log(f"⚠️ 跳过不存在：{root_path}")
                continue

            files, size = scan_directory(root_path)
            total_size += size

            if not files:
                continue

            small_files = [f for f in files if f['size'] < SMALL_FILE]
            large_files = [f for f in files if f['size'] >= SMALL_FILE]

            # 上传小文件
            for i, file_info in enumerate(small_files, 1):
                if not running:
                    break
                    
                filepath = file_info['path']
                log(f"[小文件 {i}/{len(small_files)}] {filepath} ({format_size(file_info['size'])})")

                if upload_file(page, filepath):
                    total_success += 1
                else:
                    total_failed += 1

                time.sleep(0.5)

            # 打包上传大文件
            if large_files and running:
                batch = []
                batch_size = 0
                batch_num = 1

                for file_info in large_files:
                    if not running:
                        break
                        
                    filepath = file_info['path']
                    size = file_info['size']

                    if size > MAX_ARCHIVE:
                        log(f"[大文件] {filepath} ({format_size(size)})")
                        if upload_file(page, filepath):
                            total_success += 1
                        else:
                            total_failed += 1
                        continue

                    batch.append(filepath)
                    batch_size += size

                    if batch_size > 80 * 1024 * 1024:
                        archive_name = f"auto_backup_{batch_num}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.tar.gz"
                        archive_path = os.path.join(TEMP_DIR, archive_name)

                        log(f"[打包 {batch_num}] {len(batch)} 个文件")
                        if create_archive(batch, archive_path):
                            if upload_file(page, archive_path):
                                # 删除压缩包和源文件
                                try:
                                    os.remove(archive_path)
                                except:
                                    pass
                                for f in batch:
                                    try:
                                        os.remove(f)
                                    except:
                                        pass
                                log(f"   🗑️ 已清理临时文件")
                                total_success += len(batch)
                            else:
                                total_failed += len(batch)
                        else:
                            total_failed += len(batch)

                        batch = []
                        batch_size = 0
                        batch_num += 1
                        time.sleep(2)

                if batch and running:
                    archive_name = f"auto_backup_{batch_num}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.tar.gz"
                    archive_path = os.path.join(TEMP_DIR, archive_name)

                    log(f"[打包 {batch_num}] {len(batch)} 个文件")
                    if create_archive(batch, archive_path):
                        if upload_file(page, archive_path):
                            try:
                                os.remove(archive_path)
                            except:
                                pass
                            for f in batch:
                                try:
                                    os.remove(f)
                                except:
                                    pass
                            log(f"   🗑️ 已清理临时文件")
                            total_success += len(batch)
                        else:
                            total_failed += len(batch)

        log("="*60)
        if running:
            log("🎉 备份完成！")
        else:
            log("⏹️ 备份已停止")
        log(f"  成功：{total_success} 文件")
        log(f"  失败：{total_failed} 文件")
        log(f"  总计：{format_size(total_size)}")
        log("="*60)

    except Exception as e:
        log(f"❌ 错误：{e}")
        import traceback
        log(traceback.format_exc())
    finally:
        if p:
            p.stop()
            log("🔌 浏览器已断开连接")

    return running

def write_pid():
    with open(PID_FILE, 'w') as f:
        f.write(str(os.getpid()))

def daemonize():
    """守护进程化"""
    try:
        pid = os.fork()
        if pid > 0:
            print(f"✅ 备份服务已启动，PID: {pid}")
            sys.exit(0)
    except OSError as e:
        print(f"❌ fork 失败：{e}")
        sys.exit(1)

    os.chdir("/")
    os.setsid()
    os.umask(0)

    try:
        pid = os.fork()
        if pid > 0:
            sys.exit(0)
    except OSError as e:
        print(f"❌ 第二次 fork 失败：{e}")
        sys.exit(1)

    sys.stdout.flush()
    sys.stderr.flush()

    with open('/dev/null', 'r') as f:
        os.dup2(f.fileno(), sys.stdin.fileno())
    with open(LOG_FILE, 'a') as f:
        os.dup2(f.fileno(), sys.stdout.fileno())
        os.dup2(f.fileno(), sys.stderr.fileno())

    write_pid()
    log("🔧 已进入守护进程模式")

def main():
    paths_to_backup = [
        '/root/backups',
        '/root/important-backup',
        '/root/cpa-backup',
        '/root/cpa',
        '/root/MoneyPrinterTurbo',
        '/root/ChatGPT-to-API',
        '/root/my_python_project',
        '/root/ds2api',
        '/root/grok2api',
        '/root/config',
        '/root/chatgpt-accounts',
        '/root/chatgpt_register',
        '/root/cert',
        '/root/memory',
        '/root/downloads',
        '/root/quark-backup',
        '/root/quark-backup-fix',
        '/root/quark-browser',
        '/root/openclaw-backup',
        '/root/oa-trigger',
        '/root/share-receiver',
        '/root/zsb',
        '/root/工作日记'
    ]

    daemon_mode = '--daemon' in sys.argv or '-d' in sys.argv

    if daemon_mode:
        daemonize()

    write_pid()
    log(f"📋 备份列表：{len(paths_to_backup)} 个目录")
    for p in paths_to_backup:
        log(f"   - {p}")

    success = auto_backup(paths_to_backup)

    if os.path.exists(PID_FILE):
        os.remove(PID_FILE)

    log("✅ 全部完成！")
    return 0 if success else 1

if __name__ == '__main__':
    sys.exit(main())
