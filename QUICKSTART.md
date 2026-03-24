# 快速开始指南

## 5 分钟快速部署

### 1. 运行安装脚本

```bash
cd /root/quark-browser
bash install.sh
```

### 2. 查询公网 IP

```bash
# 自动显示登录地址
./get-ip.sh

# 或
./manage.sh status
```

输出示例：
```
  公网 IP: 154.64.236.247
  登录地址：http://154.64.236.247:3000
```

### 3. 登录夸克网盘

```bash
# 在本地浏览器打开
http://<你的 VPS IP>:3000
```

1. 点击 **"New Session"**
2. 在地址栏输入 `https://pan.quark.cn/`
3. 使用夸克 APP 扫码登录

### 3. 启动备份服务

```bash
# 启动服务（后台运行）
./manage.sh start

# 查看状态
./manage.sh status

# 立即执行一次备份
./manage.sh run
```

### 4. 查看日志

```bash
# 实时查看备份日志
tail -f auto-backup.log

# 查看看门狗日志
tail -f watchdog.log
```

---

## 常用命令

```bash
# 启动服务
./manage.sh start

# 停止服务
./manage.sh stop

# 重启服务
./manage.sh restart

# 查看状态
./manage.sh status

# 执行一次备份
./manage.sh run

# 安装为系统服务（开机自启）
./manage.sh install
```

---

## 配置备份目录

编辑 `auto-backup.py`，找到 `paths_to_backup` 列表：

```python
paths_to_backup = [
    '/root/backups',              # 备份文件
    '/root/important-backup',     # 重要备份
    '/root/cpa',                  # CPA 项目
    '/root/MoneyPrinterTurbo',    # 视频生成服务
    # 添加更多目录...
]
```

---

## 故障排查

### 容器未运行

```bash
docker start quark-browser
```

### 未登录错误

访问 `http://localhost:3000` 手动登录

### 服务卡死

```bash
./manage.sh restart
```

---

## 下一步

- 📖 查看完整文档：[README.md](README.md)
- 🔧 配置环境变量：复制 `.env.example` 为 `.env`
- 🐳 使用 Docker Compose：`docker-compose up -d`
