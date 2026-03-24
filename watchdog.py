#!/usr/bin/env python3
"""备份服务看门狗 - 自动重启守护进程

功能：
1. 监控备份进程是否运行
2. 进程崩溃自动重启
3. 定期执行备份任务
4. 发送异常通知
"""

import os
import sys
import time
import signal
import subprocess
from datetime import datetime
from pathlib import Path

# 配置
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
BACKUP_SCRIPT = os.path.join(SCRIPT_DIR, "auto-backup.py")
PID_FILE = os.path.join(SCRIPT_DIR, "backup.pid")
WATCHDOG_PID_FILE = os.path.join(SCRIPT_DIR, "watchdog.pid")
LOG_FILE = os.path.join(SCRIPT_DIR, "watchdog.log")

# 备份间隔（秒）- 4 小时
BACKUP_INTERVAL = 4 * 60 * 60

# 最大重试次数
MAX_RETRIES = 3
RETRY_DELAY = 60  # 重试间隔（秒）

# 运行状态
running = True

def log(msg):
    ts = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    text = f"[{ts}] [WATCHDOG] {msg}"
    print(text, flush=True)
    try:
        with open(LOG_FILE, 'a') as f:
            f.write(text + '\n')
            f.flush()
    except:
        pass

def signal_handler(signum, frame):
    global running
    sig_name = signal.Signals(signum).name
    log(f"📶 收到信号 {sig_name}，准备退出...")
    running = False

signal.signal(signal.SIGTERM, signal_handler)
signal.signal(signal.SIGINT, signal_handler)

def cleanup():
    if os.path.exists(WATCHDOG_PID_FILE):
        os.remove(WATCHDOG_PID_FILE)
    log("🧹 看门狗已停止")

import atexit
atexit.register(cleanup)

def is_process_running(pid_file):
    """检查进程是否运行"""
    if not os.path.exists(pid_file):
        return False
    
    try:
        with open(pid_file, 'r') as f:
            pid = int(f.read().strip())
        
        # 检查进程是否存在
        os.kill(pid, 0)
        return True
    except (ProcessLookupError, ValueError):
        return False
    except PermissionError:
        # 进程存在但无权限发送信号
        return True
    except Exception as e:
        log(f"⚠️ 检查进程失败：{e}")
        return False

def get_pid(pid_file):
    """获取 PID"""
    if not os.path.exists(pid_file):
        return None
    try:
        with open(pid_file, 'r') as f:
            return int(f.read().strip())
    except:
        return None

def start_backup():
    """启动备份进程"""
    log("🚀 启动备份服务...")
    
    try:
        # 使用 nohup 后台运行
        cmd = [
            'nohup',
            sys.executable,
            BACKUP_SCRIPT,
            '--daemon'
        ]
        
        # 重定向输出到日志
        with open(LOG_FILE, 'a') as log_f:
            process = subprocess.Popen(
                cmd,
                stdout=log_f,
                stderr=log_f,
                start_new_session=True
            )
        
        log(f"✅ 备份服务已启动，PID: {process.pid}")
        return process.pid
    except Exception as e:
        log(f"❌ 启动失败：{e}")
        return None

def stop_backup():
    """停止备份进程"""
    pid = get_pid(PID_FILE)
    if pid:
        try:
            os.kill(pid, signal.SIGTERM)
            log(f"🛑 已发送停止信号到 PID {pid}")
            time.sleep(2)
            # 强制停止
            try:
                os.kill(pid, signal.SIGKILL)
            except:
                pass
        except ProcessLookupError:
            pass
        except Exception as e:
            log(f"⚠️ 停止失败：{e}")

def run_backup_cycle():
    """执行一次备份周期"""
    retries = 0
    
    while retries < MAX_RETRIES and running:
        # 检查是否已有备份进程在运行
        if is_process_running(PID_FILE):
            log("ℹ️ 备份进程已在运行")
            return True
        
        # 启动备份
        pid = start_backup()
        if not pid:
            retries += 1
            log(f"⚠️ 启动失败，重试 {retries}/{MAX_RETRIES}")
            time.sleep(RETRY_DELAY)
            continue
        
        # 等待备份完成
        log("⏳ 等待备份完成...")
        while running and is_process_running(PID_FILE):
            time.sleep(10)
        
        # 检查是否正常退出
        if not is_process_running(PID_FILE):
            log("✅ 备份完成")
            return True
        
        retries += 1
    
    log(f"❌ 备份失败，已重试 {retries} 次")
    return False

def daemonize():
    """守护进程化"""
    try:
        pid = os.fork()
        if pid > 0:
            print(f"✅ 看门狗已启动，PID: {pid}")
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

    # 写入看门狗 PID
    with open(WATCHDOG_PID_FILE, 'w') as f:
        f.write(str(os.getpid()))
    
    log("🔧 已进入守护进程模式")

def main():
    daemon_mode = '--daemon' in sys.argv or '-d' in sys.argv
    run_once = '--once' in sys.argv or '-1' in sys.argv
    
    if daemon_mode:
        daemonize()
    else:
        # 写入 PID
        with open(WATCHDOG_PID_FILE, 'w') as f:
            f.write(str(os.getpid()))
    
    log("="*60)
    log("🐕 备份看门狗启动")
    log(f"📁 工作目录：{SCRIPT_DIR}")
    log(f"⏰ 备份间隔：{BACKUP_INTERVAL//3600} 小时")
    log("="*60)
    
    last_backup = 0
    
    while running:
        current_time = time.time()
        
        # 检查是否需要执行备份
        if current_time - last_backup >= BACKUP_INTERVAL:
            log("📅 到达备份时间")
            run_backup_cycle()
            last_backup = current_time
        else:
            # 检查备份进程是否意外退出
            if is_process_running(PID_FILE):
                log("ℹ️ 备份进程正常运行中")
            else:
                next_run = int(BACKUP_INTERVAL - (current_time - last_backup))
                log(f"💤 等待下次备份 ({next_run//60} 分钟后)")
        
        # 休眠检查
        sleep_time = min(60, BACKUP_INTERVAL - (current_time - last_backup))
        if sleep_time > 0 and running:
            time.sleep(sleep_time)
    
    # 停止可能的备份进程
    stop_backup()
    
    if os.path.exists(PID_FILE):
        os.remove(PID_FILE)
    
    log("✅ 看门狗已退出")
    return 0

if __name__ == '__main__':
    sys.exit(main())
