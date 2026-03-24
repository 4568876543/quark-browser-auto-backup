#!/bin/bash
# Quark 备份服务管理脚本

SCRIPT_DIR="/root/quark-browser"
BACKUP_SCRIPT="$SCRIPT_DIR/auto-backup.py"
WATCHDOG_SCRIPT="$SCRIPT_DIR/watchdog.py"
BACKUP_PID="$SCRIPT_DIR/backup.pid"
WATCHDOG_PID="$SCRIPT_DIR/watchdog.pid"

RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m'

log() {
    echo -e "${GREEN}[$(date '+%Y-%m-%d %H:%M:%S')]${NC} $1"
}

error() {
    echo -e "${RED}[$(date '+%Y-%m-%d %H:%M:%S')]❌ $1${NC}"
}

warn() {
    echo -e "${YELLOW}[$(date '+%Y-%m-%d %H:%M:%S')]⚠️ $1${NC}"
}

check_pid() {
    local pid_file=$1
    if [ -f "$pid_file" ]; then
        local pid=$(cat "$pid_file")
        if ps -p "$pid" > /dev/null 2>&1; then
            echo "$pid"
            return 0
        fi
    fi
    echo ""
    return 1
}

start() {
    log "启动备份看门狗服务..."
    
    # 检查是否已运行
    if [ -n "$(check_pid $WATCHDOG_PID)" ]; then
        warn "看门狗已在运行 (PID: $(check_pid $WATCHDOG_PID))"
        return 0
    fi
    
    # 启动看门狗
    cd "$SCRIPT_DIR"
    nohup python3 "$WATCHDOG_SCRIPT" --daemon > /dev/null 2>&1 &
    
    sleep 2
    
    if [ -n "$(check_pid $WATCHDOG_PID)" ]; then
        log "✅ 看门狗已启动 (PID: $(check_pid $WATCHDOG_PID))"
        log "📋 日志：tail -f $SCRIPT_DIR/watchdog.log"
        return 0
    else
        error "启动失败"
        return 1
    fi
}

stop() {
    log "停止备份服务..."
    
    # 停止看门狗
    local watchdog_pid=$(check_pid $WATCHDOG_PID)
    if [ -n "$watchdog_pid" ]; then
        kill -SIGTERM "$watchdog_pid" 2>/dev/null
        sleep 2
        if ps -p "$watchdog_pid" > /dev/null 2>&1; then
            kill -SIGKILL "$watchdog_pid" 2>/dev/null
        fi
        log "🛑 看门狗已停止"
    fi
    
    # 停止备份进程
    local backup_pid=$(check_pid $BACKUP_PID)
    if [ -n "$backup_pid" ]; then
        kill -SIGTERM "$backup_pid" 2>/dev/null
        sleep 2
        if ps -p "$backup_pid" > /dev/null 2>&1; then
            kill -SIGKILL "$backup_pid" 2>/dev/null
        fi
        log "🛑 备份进程已停止"
    fi
    
    # 清理 PID 文件
    rm -f "$BACKUP_PID" "$WATCHDOG_PID" 2>/dev/null
    
    log "✅ 所有服务已停止"
}

restart() {
    stop
    sleep 2
    start
}

get_public_ip() {
    # 快速获取公网 IP
    local ip
    ip=$(curl -s --connect-timeout 3 --max-time 5 https://api.ipify.org 2>/dev/null)
    if [ -z "$ip" ] || ! [[ "$ip" =~ ^[0-9]+\.[0-9]+\.[0-9]+\.[0-9]+$ ]]; then
        ip=$(curl -s --connect-timeout 3 --max-time 5 https://ipinfo.io/ip 2>/dev/null)
    fi
    if [ -z "$ip" ] || ! [[ "$ip" =~ ^[0-9]+\.[0-9]+\.[0-9]+\.[0-9]+$ ]]; then
        ip=$(hostname -I | awk '{print $1}')
    fi
    echo "$ip"
}

status() {
    echo "================================"
    echo "  Quark 备份服务状态"
    echo "================================"
    
    local watchdog_pid=$(check_pid $WATCHDOG_PID)
    local backup_pid=$(check_pid $BACKUP_PID)
    
    if [ -n "$watchdog_pid" ]; then
        echo -e "看门狗：${GREEN}● 运行中${NC} (PID: $watchdog_pid)"
    else
        echo -e "看门狗：${RED}○ 已停止${NC}"
    fi
    
    if [ -n "$backup_pid" ]; then
        echo -e "备份进程：${GREEN}● 运行中${NC} (PID: $backup_pid)"
    else
        echo -e "备份进程：${YELLOW}○ 空闲${NC}"
    fi
    
    # Docker 容器状态
    if docker ps | grep -q quark-browser; then
        echo -e "Docker:  ${GREEN}● 运行中${NC}"
    else
        echo -e "Docker:  ${RED}○ 已停止${NC}"
    fi
    
    echo ""
    echo "📡 访问地址:"
    local public_ip=$(get_public_ip)
    if [ -n "$public_ip" ]; then
        echo -e "  公网 IP: ${BLUE}$public_ip${NC}"
        echo -e "  CDP 调试端口：${BLUE}http://$public_ip:9222${NC}"
        echo -e "  ${YELLOW}提示：${NC}使用 Playwright 连接 CDP 进行浏览器自动化"
    else
        echo -e "  ${RED}无法获取公网 IP${NC}"
    fi
    
    echo ""
    echo "🔐 登录夸克网盘:"
    echo "  方式 1: 本地浏览器访问 https://pan.quark.cn/ 扫码登录"
    echo "  方式 2: 运行 ./login-guide.sh 查看详细指南"
    echo ""
    echo "日志文件:"
    echo "  - 备份日志：$SCRIPT_DIR/auto-backup.log"
    echo "  - 看门狗日志：$SCRIPT_DIR/watchdog.log"
    echo ""
    
    # 显示最近日志
    if [ -f "$SCRIPT_DIR/auto-backup.log" ]; then
        echo "最近备份活动:"
        tail -5 "$SCRIPT_DIR/auto-backup.log" | sed 's/^/  /'
    fi
}

run_once() {
    log "执行一次备份任务..."
    python3 "$BACKUP_SCRIPT"
}

install_systemd() {
    log "安装 systemd 服务..."
    
    if [ ! -f "/etc/systemd/system/quark-backup.service" ]; then
        error "服务文件不存在"
        return 1
    fi
    
    systemctl daemon-reload
    systemctl enable quark-backup
    systemctl start quark-backup
    
    if systemctl is-active --quiet quark-backup; then
        log "✅ systemd 服务已安装并启动"
        log "管理命令:"
        log "  systemctl status quark-backup"
        log "  systemctl stop quark-backup"
        log "  systemctl restart quark-backup"
        return 0
    else
        error "服务启动失败"
        return 1
    fi
}

usage() {
    echo "用法：$0 {start|stop|restart|status|run|install|help}"
    echo ""
    echo "命令:"
    echo "  start    - 启动看门狗服务（后台运行）"
    echo "  stop     - 停止所有服务"
    echo "  restart  - 重启服务"
    echo "  status   - 查看状态"
    echo "  run      - 执行一次备份（前台）"
    echo "  install  - 安装为 systemd 服务（开机自启）"
    echo "  help     - 显示帮助"
}

case "$1" in
    start)
        start
        ;;
    stop)
        stop
        ;;
    restart)
        restart
        ;;
    status)
        status
        ;;
    run)
        run_once
        ;;
    install)
        install_systemd
        ;;
    help|*)
        usage
        ;;
esac

exit $?
