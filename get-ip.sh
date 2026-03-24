#!/bin/bash
# 查询 VPS 公网 IP 地址
# 用法：bash get-ip.sh

set -e

# 多个 IP 查询服务，互为备份
QUERY_SERVICES=(
    "https://api.ipify.org"
    "https://ipinfo.io/ip"
    "https://ifconfig.me"
    "https://icanhazip.com"
    "https://ip.sb"
)

# 颜色输出
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m'

get_ip() {
    for service in "${QUERY_SERVICES[@]}"; do
        ip=$(curl -s --connect-timeout 5 --max-time 10 "$service" 2>/dev/null)
        if [ -n "$ip" ] && [[ "$ip" =~ ^[0-9]+\.[0-9]+\.[0-9]+\.[0-9]+$ ]]; then
            echo "$ip"
            return 0
        fi
    done
    
    # 如果所有服务都失败，尝试本地命令
    ip=$(hostname -I | awk '{print $1}')
    if [ -n "$ip" ]; then
        echo "$ip"
        return 0
    fi
    
    return 1
}

# 获取 IP 地址
IP=$(get_ip)

if [ -n "$IP" ]; then
    echo -e "${GREEN}========================================${NC}"
    echo -e "${GREEN}  VPS 公网 IP 查询结果${NC}"
    echo -e "${GREEN}========================================${NC}"
    echo ""
    echo -e "  公网 IP: ${BLUE}$IP${NC}"
    echo ""
    echo -e "${YELLOW}  服务端口:${NC}"
    echo -e "    CDP 调试端口：${BLUE}http://$IP:9222${NC}"
    echo ""
    echo -e "${YELLOW}  登录夸克网盘:${NC}"
    echo "    方式 1: 本地浏览器访问 https://pan.quark.cn/"
    echo "    方式 2: 运行 ./login-guide.sh 查看指南"
    echo ""
    echo -e "${YELLOW}  使用步骤:${NC}"
    echo "    1. 在本地浏览器打开夸克网盘"
    echo "    2. 手机扫码登录"
    echo "    3. 导出 Cookies（使用 EditThisCookie 扩展）"
    echo "    4. 保存到 /root/quark-backup-fix/cookies.json"
    echo ""
    echo -e "${GREEN}========================================${NC}"
    
    # 复制到剪贴板（如果支持）
    if command -v xclip &> /dev/null; then
        echo "$IP" | xclip -selection clipboard
        echo -e "${BLUE}  [已复制到剪贴板]${NC}"
    fi
else
    echo -e "${RED}❌ 无法获取公网 IP${NC}"
    echo "请检查网络连接或防火墙设置"
    exit 1
fi
