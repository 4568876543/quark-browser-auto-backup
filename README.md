# Quark Browser Auto Backup

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Python 3.8+](https://img.shields.io/badge/python-3.8+-blue.svg)](https://www.python.org/downloads/)
[![Docker](https://img.shields.io/badge/docker-ready-blue.svg)](https://www.docker.com/)

VPS 全量自动备份到夸克网盘 - 支持后台运行、自动重启、断点续传

## ✨ 特性

- 🔄 **后台运行** - 守护进程模式，断开 SSH 也能运行
- 🐕 **看门狗监控** - 每 4 小时自动备份，进程崩溃自动重启
- 🗑️ **自动清理** - 上传完成后删除源文件，避免磁盘占满
- 🔐 **登录保持** - Docker Chrome 容器持久化登录状态
- 📦 **智能打包** - 小文件直接上传，大文件打包压缩
- 🚀 **Systemd 支持** - 可安装为系统服务，开机自启
- 📡 **自动 IP 查询** - 一键获取公网 IP 和登录地址

## 📋 目录结构

```
quark-browser/
├── auto-backup.py          # 主备份脚本
├── watchdog.py             # 看门狗监控脚本
├── login-quark.py          # 登录辅助脚本
├── get-ip.sh               # 公网 IP 查询脚本
├── manage.sh               # 服务管理脚本
├── install.sh              # 快速安装脚本
├── login-guide.sh          # 登录指南
├── requirements.txt        # Python 依赖
├── Dockerfile              # Docker 镜像配置
├── docker-compose.yml      # Docker 编排
├── .gitignore              # Git 忽略文件
├── LICENSE                 # MIT 许可证
├── README.md               # 项目文档
├── QUICKSTART.md           # 快速开始指南
├── PROJECT_SUMMARY.md      # 项目总结
└── systemd/
    └── quark-backup.service  # Systemd 服务文件
```

## 🚀 快速开始

### 1. 环境要求

- Python 3.8+
- Docker
- Playwright

### 2. 查询公网 IP

```bash
# 运行 IP 查询脚本（自动显示登录地址）
./get-ip.sh

# 或查看状态时自动显示 IP
./manage.sh status
```

### 3. 安装依赖

```bash
# 安装 Python 依赖
pip install playwright
playwright install chromium

# 或使用虚拟环境
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

### 4. 启动 Docker Chrome 容器

```bash
# 启动容器（CDP 调试端口 9222）
docker run -d --name quark-browser \
  --restart=always \
  -p 9222:9222 \
  -v /root/quark-browser/user_data:/data \
  --shm-size=2g \
  ghcr.io/browserless/chromium:latest

# 验证容器运行
docker ps | grep quark-browser
```

### 5. 登录夸克网盘

**方式 A: 本地浏览器登录（推荐）**

1. 在本地浏览器访问 `https://pan.quark.cn/`
2. 手机扫码登录
3. 使用浏览器扩展导出 Cookies：
   - Chrome 扩展：[EditThisCookie](https://chrome.google.com/webstore/detail/editthiscookie/fngmhnnpilhplaeedifhccceomclgfbg)
   - Firefox 扩展：[Cookies.txt](https://addons.mozilla.org/en-US/firefox/addon/cookies-txt/)
4. 导出为 JSON 格式，保存到 `/root/quark-backup-fix/cookies.json`

**方式 B: 查看登录指南**

```bash
# 显示详细登录步骤
./login-guide.sh
```

**方式 C: 使用 Playwright 脚本（需要已有 cookies）**

```bash
python3 login-quark.py
```

### 6. 启动备份服务

```bash
# 启动看门狗（后台运行）
./manage.sh start

# 查看状态
./manage.sh status

# 立即执行一次备份
./manage.sh run
```

## 📖 详细配置

### 备份目录配置

编辑 `auto-backup.py`，修改 `paths_to_backup` 列表：

```python
paths_to_backup = [
    '/root/backups',              # 备份文件
    '/root/important-backup',     # 重要备份
    '/root/cpa',                  # CPA 项目
    '/root/MoneyPrinterTurbo',    # 视频生成服务
    '/root/ChatGPT-to-API',       # ChatGPT API 服务
    '/root/config',               # 配置文件
    '/root/cert',                 # 证书文件
    # 添加更多目录...
]
```

### 备份策略

| 文件大小 | 处理方式 |
|---------|---------|
| < 10MB | 直接上传 |
| 10-100MB | 打包上传 |
| > 100MB | 单独上传 |

### 环境变量（可选）

创建 `.env` 文件：

```bash
# 备份间隔（秒），默认 4 小时
BACKUP_INTERVAL=14400

# 小文件阈值（字节），默认 10MB
SMALL_FILE=10485760

# 最大压缩包大小（字节），默认 100MB
MAX_ARCHIVE=104857600

# Docker Chrome CDP 地址
CHROME_URL=http://localhost:9222
```

## 🔧 管理命令

```bash
# 启动服务
./manage.sh start

# 停止服务
./manage.sh stop

# 重启服务
./manage.sh restart

# 查看状态（显示 IP 和登录信息）
./manage.sh status

# 查询公网 IP
./get-ip.sh

# 执行一次备份
./manage.sh run

# 查看登录指南
./login-guide.sh

# 安装为 systemd 服务
./manage.sh install
```

## 📊 日志说明

| 日志文件 | 说明 |
|---------|------|
| `auto-backup.log` | 备份详细日志 |
| `watchdog.log` | 看门狗服务日志 |
| `backup.pid` | 当前备份进程 PID |
| `watchdog.pid` | 看门狗进程 PID |

### 日志示例

```
[2026-03-24 22:53:47] 📋 备份列表：24 个目录
[2026-03-24 22:53:47] 🚀 VPS 全量自动备份开始
[2026-03-24 22:53:49] ✅ 已连接到 Chrome (http://localhost:9222)
[2026-03-24 22:53:50] 📂 扫描：/root/backups
[2026-03-24 22:53:50]    找到 2 个文件，1.43GB，跳过 0 个
[2026-03-24 22:53:51] [小文件 1/2] /root/backups/checksums.txt (0B)
[2026-03-24 22:53:52]    📤 上传中... (0B)
[2026-03-24 22:53:53]    ✅ 上传完成
[2026-03-24 22:53:53]    🗑️ 已删除源文件
[2026-03-24 22:53:55] 🎉 备份完成！
```

## 🐳 Docker 部署

### 使用 Docker Compose

```yaml
# docker-compose.yml
version: '3.8'

services:
  chrome:
    image: ghcr.io/browserless/chromium:latest
    container_name: quark-browser
    restart: always
    ports:
      - "9222:9222"
    volumes:
      - ./user_data:/data
    shm_size: 2gb

  backup:
    build: .
    container_name: quark-backup
    restart: always
    depends_on:
      - chrome
    volumes:
      - /root:/host/root:ro
      - ./auto-backup.py:/app/auto-backup.py:ro
      - ./temp:/app/temp
    environment:
      - CHROME_URL=http://localhost:9222
      - BACKUP_INTERVAL=14400
```

```bash
# 启动所有服务
docker-compose up -d

# 查看日志
docker-compose logs -f backup
```

### 构建 Docker 镜像

```dockerfile
# Dockerfile
FROM python:3.11-slim

WORKDIR /app

RUN pip install playwright && \
    playwright install chromium && \
    playwright install-deps chromium

COPY requirements.txt .
RUN pip install -r requirements.txt

COPY . .

CMD ["python", "auto-backup.py", "--daemon"]
```

## 🔐 安全建议

1. **不要提交 cookies** - 将 `cookies.json` 添加到 `.gitignore`
2. **限制 Docker 端口** - 生产环境限制 9222 端口访问
3. **定期更新** - 保持 Playwright 和 Chrome 容器更新
4. **日志脱敏** - 避免在日志中记录敏感信息

## 🛠️ 故障排查

### 容器未运行

```bash
# 检查容器状态
docker ps | grep quark

# 启动容器
docker start quark-browser

# 查看容器日志
docker logs quark-browser --tail 50
```

### 未登录错误

```bash
# 1. 本地浏览器访问 https://pan.quark.cn/ 登录
# 2. 导出 Cookies 到 /root/quark-backup-fix/cookies.json
# 3. 运行注入脚本
python3 login-quark.py
```

### 服务卡死

```bash
# 强制重启
./manage.sh restart

# 或手动清理
pkill -f auto-backup.py
pkill -f watchdog.py
rm -f backup.pid watchdog.pid
./manage.sh start
```

### 磁盘空间不足

```bash
# 检查磁盘使用
df -h

# 清理临时文件
rm -rf /root/quark-browser/temp/*

# 清理旧日志
find /root/quark-browser -name "*.log" -mtime +7 -delete
```

### 上传失败率高

```bash
# 检查网络连接
ping pan.quark.cn

# 检查容器资源
docker stats quark-browser

# 增加上传超时（编辑 auto-backup.py）
# 修改 max_wait 参数
```

## 📝 更新日志

### v1.1.0 (2026-03-24)
- ✨ 添加公网 IP 查询脚本
- ✨ manage.sh status 自动显示 IP
- 🐛 修复 Docker 容器连接问题
- 📖 更新登录指南

### v1.0.0 (2026-03-24)
- ✨ 初始版本
- 🔄 后台守护进程模式
- 🐕 看门狗自动重启
- 🗑️ 上传后自动清理
- 🔐 Docker Chrome 登录保持
- 🚀 Systemd 服务支持

## 🤝 贡献

1. Fork 本项目
2. 创建特性分支 (`git checkout -b feature/AmazingFeature`)
3. 提交更改 (`git commit -m 'Add some AmazingFeature'`)
4. 推送到分支 (`git push origin feature/AmazingFeature`)
5. 开启 Pull Request

## 📄 许可证

本项目采用 MIT 许可证 - 查看 [LICENSE](LICENSE) 文件

## 🙏 致谢

- [Playwright](https://playwright.dev/) - 浏览器自动化工具
- [Browserless](https://www.browserless.io/) - Headless Chrome 服务
- [Quark Cloud](https://pan.quark.cn/) - 夸克网盘

## 📞 联系方式

如有问题请提交 [Issue](https://github.com/yourusername/quark-browser-auto-backup/issues)
