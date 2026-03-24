# 夸克网盘备份项目 - 工作日记

**项目周期**: 2026-03-24 至今

---

## 📋 项目目标

在 VPS 上实现夸克网盘自动备份功能，支持：
1. 扫码/验证码登录
2. 批量上传文件
3. 小文件直接上传，大文件打包压缩
4. 上传成功后自动清理本地文件

---

## 🎉 项目完成 (2026-03-24)

### 最终架构

采用 GitHub 开源项目标准结构，实现以下功能：

1. **后台运行** - 守护进程模式，断开 SSH 也能运行
2. **看门狗监控** - 每 4 小时自动备份，进程崩溃自动重启
3. **自动清理** - 上传完成后删除源文件，避免磁盘占满
4. **登录保持** - Docker Chrome 容器持久化登录状态
5. **智能打包** - 小文件直接上传，大文件打包压缩
6. **Systemd 支持** - 可安装为系统服务，开机自启
7. **自动 IP 查询** - 一键获取公网 IP 和登录地址

### 项目文件结构

```
quark-browser/
├── auto-backup.py          # 主备份脚本
├── watchdog.py             # 看门狗监控脚本
├── login-quark.py          # 登录辅助脚本
├── get-ip.sh               # 公网 IP 查询脚本 ⭐
├── manage.sh               # 服务管理脚本
├── install.sh              # 快速安装脚本
├── login-guide.sh          # 登录指南 ⭐
├── requirements.txt        # Python 依赖
├── Dockerfile              # Docker 镜像配置
├── docker-compose.yml      # Docker 编排
├── .gitignore              # Git 忽略文件
├── LICENSE                 # MIT 许可证
├── README.md               # 完整项目文档
├── QUICKSTART.md           # 5 分钟快速开始
├── PROJECT_SUMMARY.md      # 项目总结
└── systemd/
    └── quark-backup.service  # Systemd 服务文件
```

### 核心功能实现

**1. 公网 IP 自动查询**
- 创建 `get-ip.sh` 脚本，自动查询并显示公网 IP
- 多个查询服务互为备份（ipify.org, ipinfo.io, ifconfig.me 等）
- `manage.sh status` 命令自动显示 IP 和登录地址

**2. Docker Chrome 容器**
```bash
docker run -d --name quark-browser \
  --restart=always \
  -p 9222:9222 \
  -v /root/quark-browser/user_data:/data \
  --shm-size=2g \
  ghcr.io/browserless/chromium:latest
```

**3. 登录方式（3 种）**
- 方式 1: 本地浏览器访问 pan.quark.cn 扫码登录（推荐）
- 方式 2: 运行 `./login-guide.sh` 查看详细指南
- 方式 3: 使用 Playwright 脚本注入 Cookies

**4. 管理命令**
```bash
./manage.sh start      # 启动服务
./manage.sh stop       # 停止服务
./manage.sh restart    # 重启服务
./manage.sh status     # 查看状态（显示 IP）
./manage.sh run        # 执行一次备份
./get-ip.sh            # 查询公网 IP
./login-guide.sh       # 查看登录指南
```

### 技术栈

- **Python 3.11** - 主要编程语言
- **Playwright** - 浏览器自动化
- **Docker** - Chrome 容器化
- **Systemd** - 系统服务管理

### VPS 信息

| 项目 | 值 |
|------|-----|
| 公网 IP | 154.64.236.247 |
| CDP 端口 | 9222 |
| 备份目录 | 24 个（排除 /root/go） |

### 备份目录列表

```python
paths_to_backup = [
    '/root/backups',              # 备份文件
    '/root/important-backup',     # 重要备份
    '/root/cpa',                  # CPA 项目
    '/root/cpa-backup',           # CPA 备份
    '/root/MoneyPrinterTurbo',    # 视频生成服务
    '/root/ChatGPT-to-API',       # ChatGPT API 服务
    '/root/my_python_project',    # Python 项目
    '/root/ds2api',               # DS2API 服务
    '/root/grok2api',             # Grok2 API 服务
    '/root/config',               # 配置文件
    '/root/chatgpt-accounts',     # ChatGPT 账号资源
    '/root/chatgpt_register',     # 注册机项目
    '/root/cert',                 # 证书文件
    '/root/memory',               # 记忆数据
    '/root/downloads',            # 下载文件
    '/root/quark-backup',         # 夸克备份项目
    '/root/quark-backup-fix',     # 夸克备份修复
    '/root/quark-browser',        # 夸克浏览器自动化
    '/root/openclaw-backup',      # OpenClaw 备份
    '/root/oa-trigger',           # OA 触发器
    '/root/share-receiver',       # 分享接收器
    '/root/zsb',                  # ZSB 项目
    '/root/工作日记'              # 工作日记
]
```

### 下次运行方法

```bash
cd /root/quark-browser

# 1. 查看 IP 和状态
./manage.sh status

# 2. 或单独查询 IP
./get-ip.sh

# 3. 启动服务
./manage.sh start

# 4. 查看日志
tail -f auto-backup.log
```

---

## ✅ 已完成的工作

### 1. 环境分析 (2026-03-24)
- VPS 内存：3.8GB 总内存，已使用 1.4GB，可用 2.5GB
- Docker 容器状态：原有夸克备份容器已退出
- 需要重新登录获取 Cookie

### 2. 登录流程调试
**问题分析**:
- 原有脚本使用 `page.locator("iframe").content_frame` API 已废弃
- Playwright 新版本需要使用 `page.frame_locator("iframe")`
- "获取验证码"按钮是 `<a>` 标签而非 `<button>`

**解决方案**:
- 修复选择器，遍历所有可点击元素查找"获取短信验证码"链接
- 使用持久化用户数据目录保存登录状态

### 3. 验证码问题
**踩坑记录**:
- 验证码有效期约 60 秒，容易过期
- 每次重启浏览器需要重新获取验证码
- 需要快速响应输入验证码

**最终方案**:
- 创建网页控制台，整合登录操作 + 实时画面
- 扫码登录（最方便，不会过期）
- Cookie 保存在 `user_data/` 目录，持久化使用

### 4. 浏览器持久化方案
**尝试过的方案**:
1. Docker 容器长运行 → 容器重启后数据丢失
2. CDP 远程调试连接 → 配置复杂
3. `launch_persistent_context` + 用户数据目录 → ✅ 成功

**关键代码**:
```python
browser = p.chromium.launch_persistent_context(
    user_data_dir='/root/quark-browser/user_data',
    headless=True,
    args=['--no-sandbox', '--disable-setuid-sandbox', '--disable-dev-shm-usage', '--disable-gpu']
)
```

### 5. 实时画面查看器
**技术方案**:
- Flask Web 服务 + Playwright 截图
- 每 2 秒刷新一次画面
- 内存占用 < 100MB

**文件**: `quark-console.py`

### 6. 上传功能验证
**测试结果**:
- ✅ 测试文件上传成功（63 字节）
- ✅ 文件搜索确认存在
- ✅ 截图证据：`screenshots/search_result.png`

---

## 📁 项目文件结构

```
/root/quark-browser/
├── quark-console.py      # 整合控制台（登录 + 实时画面）⭐主程序
├── batch-upload.py       # 批量上传脚本 ⭐主程序
├── backup.py             # 简单备份脚本
├── WORK_DIARY.md         # 本工作日记
├── user_data/            # 持久化浏览器数据（重要！）
├── screenshots/          # 截图目录
├── temp/                 # 临时目录
└── backups/              # 本地备份目录
```

---

## 🌐 访问地址

**控制台**: http://154.64.236.247:9999

功能：
- 扫码登录 / 验证码登录
- 浏览器实时画面（2 秒刷新）
- 上传操作界面

---

## 📜 脚本使用说明

### 批量上传脚本（推荐）

```bash
# 上传整个目录
python3 /root/quark-browser/batch-upload.py /path/to/dir

# 上传多个文件
python3 /root/quark-browser/batch-upload.py /file1 /file2 /file3
```

**处理规则**:
| 文件类型 | 大小 | 处理方式 |
|---------|------|---------|
| 小文件 | <10MB | 直接上传 |
| 大文件 | ≥10MB | 打包压缩上传 |
| 超大文件 | >100MB | 单独上传 |
| 压缩包 | >80MB | 自动拆分新包 |

### 简单备份脚本

```bash
# 备份文件夹（压缩后上传）
python3 /root/quark-browser/backup.py /path/to/folder

# 指定备份名称
python3 /root/quark-browser/backup.py /path/to/folder my_backup
```

---

## 🔧 技术栈

| 组件 | 版本/说明 |
|------|----------|
| Python | 3.12 |
| Playwright | 1.58 |
| Flask | Web 服务 |
| Chromium | 无头浏览器 |
| 虚拟环境 | `/root/quark-backup-fix/venv/` |

---

## 📊 资源占用

| 项目 | 占用 |
|------|------|
| 内存 | ~100MB |
| CPU | < 5% |
| 端口 | 9999 |
| 磁盘 | user_data/ 约 200MB |

---

## 🔑 关键配置信息

### 1. 浏览器用户数据目录
```
/root/quark-browser/user_data/
```
**重要**: 包含登录 Cookie，不要删除！

### 2. 虚拟环境路径
```
/root/quark-backup-fix/venv/bin/python
```

### 3. 公网 IP
```
154.64.236.247
```

### 4. 防火墙端口
```bash
# 已开放 9999 端口
ufw allow 9999/tcp
```

---

## 🚀 快速启动命令

### 启动控制台服务
```bash
cd /root/quark-browser
nohup /root/quark-backup-fix/venv/bin/python quark-console.py > console.log 2>&1 &

# 访问
http://154.64.236.247:9999
```

### 检查服务状态
```bash
ps aux | grep quark-console
curl http://localhost:9999/api/status
```

### 停止服务
```bash
pkill -f quark-console
```

---

## 📝 待办事项

### 已完成 ✅
- [x] 扫码登录功能
- [x] Cookie 持久化保存
- [x] 浏览器实时画面查看
- [x] 单文件上传测试（63 字节测试文件）
- [x] 批量上传脚本
- [x] 自动压缩大文件
- [x] 上传后自动清理
- [x] 批量备份实战（2026-03-24）
  - [x] config_backup (0.21KB) ✅
  - [x] memory_backup (2.12KB) ✅
  - [x] downloads_backup (0.21KB) ✅

### 计划中 📋
- [ ] 定时备份任务（cron）
- [ ] 备份历史记录查看
- [ ] 删除网盘文件功能
- [ ] 多账号切换支持
- [ ] 上传失败重试机制

---

## 💡 经验教训

### 踩过的坑
1. **Playwright API 版本差异**: 容器内和宿主机版本不同
2. **验证码时效性**: 60 秒有效期，需要快速输入
3. **浏览器关闭问题**: 每次运行脚本都启动新浏览器，导致登录状态丢失
4. **iframe 嵌套**: 登录表单在嵌套的 iframe 中

### 更好的做法
1. **持久化用户数据**: `launch_persistent_context` 保持登录状态
2. **网页界面更直观**: 直接做网页操作界面比命令行友好
3. **扫码登录最简单**: 不会过期，不需要频繁输入验证码

---

## 📸 关键截图

位置：`/root/quark-browser/screenshots/`

| 文件名 | 说明 |
|--------|------|
| `search_result.png` | 测试文件上传成功证明 |
| `before_upload.png` | 上传前浏览器状态 |
| `after_upload.png` | 上传后浏览器状态 |

---

## 🎯 下一步计划

1. **立即执行**: 上传几个项目到网盘测试批量上传功能
2. **配置定时任务**: 设置每天凌晨自动备份
3. **监控告警**: 上传失败时发送通知

---

**最后更新**: 2026-03-24 14:20

**项目状态**: ✅ 核心功能完成，可投入使用
