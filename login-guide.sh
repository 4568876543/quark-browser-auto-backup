#!/bin/bash
# 夸克网盘登录指南 - 使用本地浏览器

set -e

RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m'

# 获取公网 IP
get_ip() {
    curl -s --connect-timeout 3 --max-time 5 https://api.ipify.org 2>/dev/null || \
    curl -s --connect-timeout 3 --max-time 5 https://ipinfo.io/ip 2>/dev/null || \
    hostname -I | awk '{print $1}'
}

IP=$(get_ip)

echo -e "${GREEN}========================================${NC}"
echo -e "${GREEN}  夸克网盘登录指南${NC}"
echo -e "${GREEN}========================================${NC}"
echo ""
echo -e "${YELLOW}方案 A: 使用本地浏览器登录（推荐）${NC}"
echo ""
echo "1. 在本地浏览器打开夸克网盘："
echo -e "   ${BLUE}https://pan.quark.cn/${NC}"
echo ""
echo "2. 手机扫码登录"
echo ""
echo "3. 导出 Cookies（使用浏览器扩展）："
echo "   - Chrome 扩展：EditThisCookie"
echo "   - Firefox 扩展：Cookies.txt"
echo "   - 导出为 JSON 格式"
echo ""
echo "4. 保存 Cookies 到："
echo "   /root/quark-backup-fix/cookies.json"
echo ""
echo -e "${YELLOW}方案 B: 使用 VNC 远程桌面${NC}"
echo ""
echo "1. 安装 noVNC 容器（如果需要远程桌面）："
echo -e "   ${BLUE}docker run -d --name novnc -p 6080:6080 lscr.io/linuxserver/novnc:latest${NC}"
echo ""
echo "2. 访问：http://$IP:6080"
echo ""
echo "3. 在 VNC 中打开 Chromium 浏览器"
echo ""
echo "4. 访问 https://pan.quark.cn/ 并登录"
echo ""
echo -e "${YELLOW}方案 C: 使用 Playwright 脚本登录${NC}"
echo ""
echo "运行登录脚本："
echo -e "   ${BLUE}python3 /root/quark-browser/login-web.py${NC}"
echo ""
echo -e "${GREEN}========================================${NC}"
echo ""
echo -e "${BLUE}提示：${NC}推荐使用方案 A，在本地浏览器登录后导出 Cookies"
