# Quark Browser Auto Backup - 项目总结

## 项目概述

这是一个 VPS 全量自动备份到夸克网盘的项目，采用 GitHub 开源项目标准结构。

## 核心功能

1. **后台运行** - 守护进程模式，断开 SSH 也能运行
2. **看门狗监控** - 每 4 小时自动备份，进程崩溃自动重启
3. **自动清理** - 上传完成后删除源文件，避免磁盘占满
4. **登录保持** - Docker Chrome 容器持久化登录状态
5. **智能打包** - 小文件直接上传，大文件打包压缩
6. **Systemd 支持** - 可安装为系统服务，开机自启

## 项目结构

```
quark-browser/
├── auto-backup.py          # 主备份脚本
├── watchdog.py             # 看门狗监控脚本
├── login-quark.py          # 登录辅助脚本
├── get-ip.sh               # 公网 IP 查询脚本 ⭐
├── manage.sh               # 服务管理脚本
├── install.sh              # 快速安装脚本
├── requirements.txt        # Python 依赖
├── Dockerfile             # Docker 镜像配置
├── docker-compose.yml     # Docker Compose 配置
├── .gitignore             # Git 忽略文件
├── LICENSE                # MIT 许可证
├── README.md              # 项目文档
├── QUICKSTART.md          # 快速开始指南
├── PROJECT_SUMMARY.md     # 项目总结
├── .env.example           # 环境变量示例
└── systemd/
    └── quark-backup.service  # Systemd 服务文件
```

## 快速运行（下次参考）

### 1. 查询公网 IP

```bash
# 自动显示登录地址
./get-ip.sh

# 或查看状态时显示
./manage.sh status
```

### 2. 启动服务

```bash
cd /root/quark-browser
./manage.sh start
```

### 2. 检查状态

```bash
./manage.sh status
```

### 3. 查看日志

```bash
tail -f auto-backup.log
```

## 关键配置

### Docker Chrome 容器

```bash
# 启动容器
docker run -d --name quark-browser \
  --restart=always \
  --network host \
  -v /root/quark-browser/user_data:/data \
  ghcr.io/browserless/chromium:latest
```

**端口**: 3000 (CDP 调试协议)

### 备份目录配置

编辑 `auto-backup.py` 中的 `paths_to_backup`:

```python
paths_to_backup = [
    '/root/backups',
    '/root/important-backup',
    '/root/cpa',
    '/root/MoneyPrinterTurbo',
    '/root/ChatGPT-to-API',
    '/root/config',
    '/root/cert',
    # ...
]
```

### 备份间隔

默认 4 小时，在 `watchdog.py` 中修改:

```python
BACKUP_INTERVAL = 4 * 60 * 60  # 秒
```

## 管理命令

| 命令 | 说明 |
|------|------|
| `./manage.sh start` | 启动服务 |
| `./manage.sh stop` | 停止服务 |
| `./manage.sh restart` | 重启服务 |
| `./manage.sh status` | 查看状态 |
| `./manage.sh run` | 执行一次备份 |
| `./manage.sh install` | 安装为 systemd 服务 |

## 日志文件

| 文件 | 说明 |
|------|------|
| `auto-backup.log` | 备份详细日志 |
| `watchdog.log` | 看门狗日志 |
| `backup.pid` | 备份进程 PID |
| `watchdog.pid` | 看门狗 PID |

## 常见问题

### Q: 如何重新登录？

A: 访问 `http://localhost:3000`，新建会话后导航到夸克网盘扫码登录

### Q: 如何修改备份频率？

A: 编辑 `watchdog.py`，修改 `BACKUP_INTERVAL` 变量

### Q: 如何排除某些目录？

A: 编辑 `auto-backup.py`，修改 `paths_to_backup` 列表

### Q: 服务崩溃了怎么办？

A: 看门狗会自动重启，或手动执行 `./manage.sh restart`

### Q: 如何彻底停止服务？

A: `./manage.sh stop && docker stop quark-browser`

## 技术栈

- **Python 3.11** - 主要编程语言
- **Playwright** - 浏览器自动化
- **Docker** - Chrome 容器化
- **Systemd** - 系统服务管理

## 依赖服务

1. **Docker Daemon** - 运行 Chrome 容器
2. **Quark Cloud** - 夸克网盘 API
3. **Port 3000** - Chrome CDP 调试端口

## 备份策略

| 文件大小 | 处理方式 | 清理策略 |
|---------|---------|---------|
| < 10MB | 直接上传 | 上传成功后删除 |
| 10-100MB | 打包上传 | 上传后删除压缩包和源文件 |
| > 100MB | 单独上传 | 上传成功后删除 |

## 安全建议

1. 不要提交 `cookies.json` 到 Git
2. 生产环境限制 Docker 网络访问
3. 定期更新 Playwright 和 Chrome
4. 日志脱敏处理

## 性能优化

1. 排除大目录（如 `node_modules`, `.git`）
2. 使用 SSD 存储临时文件
3. 调整并发上传数量
4. 定期清理日志文件

## 监控指标

- 备份成功率
- 上传速度
- 磁盘使用率
- 容器资源占用

## 更新计划

- [ ] 支持断点续传
- [ ] 支持多网盘（百度网盘、阿里云盘）
- [ ] Web 管理界面
- [ ] 备份版本管理
- [ ] 增量备份
- [ ] 邮件/微信通知

## 参考链接

- [Playwright 文档](https://playwright.dev/)
- [Browserless 文档](https://docs.browserless.io/)
- [夸克网盘](https://pan.quark.cn/)
