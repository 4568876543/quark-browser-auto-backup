#!/bin/bash
# Quark Browser Auto Backup - 快速安装脚本
# 用法：bash install.sh

set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR"

RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m'

log() { echo -e "${BLUE}[INFO]${NC} $1"; }
success() { echo -e "${GREEN}[OK]${NC} $1"; }
warn() { echo -e "${YELLOW}[WARN]${NC} $1"; }
error() { echo -e "${RED}[ERROR]${NC} $1"; }

check_command() {
    if ! command -v $1 &> /dev/null; then
        error "$1 未安装"
        return 1
    fi
    return 0
}

echo "========================================"
echo "  Quark Browser Auto Backup 安装脚本"
echo "========================================"
echo ""

# 检查 Python
log "检查 Python..."
if check_command python3; then
    PYTHON_VERSION=$(python3 --version)
    success "$PYTHON_VERSION"
else
    error "请安装 Python 3.8+"
    exit 1
fi

# 检查 Docker
log "检查 Docker..."
if check_command docker; then
    DOCKER_VERSION=$(docker --version)
    success "$DOCKER_VERSION"
else
    error "请安装 Docker"
    exit 1
fi

# 检查 pip
log "检查 pip..."
if ! python3 -m pip --version &> /dev/null; then
    error "pip 未安装"
    exit 1
fi
success "pip 已安装"

# 安装 Python 依赖
log "安装 Python 依赖..."
python3 -m pip install --upgrade pip
pip3 install playwright
success "Playwright 已安装"

# 安装 Playwright 浏览器
log "安装 Playwright Chromium 浏览器..."
playwright install chromium
playwright install-deps chromium 2>/dev/null || warn "安装 deps 失败，可手动安装"
success "浏览器已安装"

# 启动 Docker Chrome 容器
log "启动 Docker Chrome 容器..."
if docker ps | grep -q quark-browser; then
    success "容器已在运行"
else
    if docker ps -a | grep -q quark-browser; then
        log "启动已存在的容器..."
        docker start quark-browser
    else
        log "创建新容器..."
        docker run -d --name quark-browser \
            --restart=always \
            --network host \
            -v "$SCRIPT_DIR/user_data:/data" \
            ghcr.io/browserless/chromium:latest
    fi
    sleep 3
    if docker ps | grep -q quark-browser; then
        success "容器已启动"
    else
        error "容器启动失败"
        exit 1
    fi
fi

# 验证 Chrome 连接
log "验证 Chrome 连接..."
sleep 5
if curl -s http://localhost:3000/json/version > /dev/null 2>&1; then
    success "Chrome 可访问 (http://localhost:3000)"
else
    warn "Chrome 暂时无法访问，请稍后检查"
fi

# 设置权限
log "设置脚本权限..."
chmod +x manage.sh auto-backup.py watchdog.py 2>/dev/null || true
success "权限已设置"

# 创建环境变量文件
if [ ! -f .env ]; then
    log "创建环境变量文件..."
    cp .env.example .env 2>/dev/null || true
    success ".env 文件已创建"
fi

# 显示下一步操作
echo ""
echo "========================================"
echo "  安装完成！"
echo "========================================"
echo ""
echo "${GREEN}下一步操作:${NC}"
echo ""
echo "1. 登录夸克网盘："
echo "   - 访问：http://<你的 VPS IP>:3000"
echo "   - 点击 'New Session'"
echo "   - 导航到 https://pan.quark.cn/"
echo "   - 手机扫码登录"
echo ""
echo "2. 配置备份目录："
echo "   - 编辑：auto-backup.py"
echo "   - 修改 paths_to_backup 列表"
echo ""
echo "3. 启动备份服务："
echo "   ./manage.sh start"
echo ""
echo "4. 查看状态："
echo "   ./manage.sh status"
echo ""
echo "5. 查看日志："
echo "   tail -f auto-backup.log"
echo ""
echo "========================================"
echo ""
echo "${YELLOW}提示：${NC}详细文档请查看 README.md"
echo ""
