# Security Policy

## 支持版本

| 版本 | 支持状态 |
|------|----------|
| 1.0.x | ✅ 支持中 |

## 报告安全漏洞

发现安全漏洞时，请按以下步骤报告：

1. **不要** 公开漏洞信息
2. 通过 GitHub Security Advisory 报告：https://github.com/4568876543/quark-browser-auto-backup/security/advisories
3. 或发送邮件到：18974100690@189.cn

## 安全建议

### Cookies 安全

- 不要将 `cookies.json` 提交到 Git
- 定期更新夸克网盘登录 cookies
- 使用环境变量存储敏感信息

### Docker 安全

- 限制 Docker 端口访问（9222）
- 使用防火墙规则保护 CDP 端口
- 定期更新 Docker 镜像

### 系统安全

- 使用非 root 用户运行服务（如果可能）
- 限制备份目录的读取权限
- 定期审查日志文件

## 已知安全问题

目前没有已知安全问题。
