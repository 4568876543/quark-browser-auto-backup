# Contributing to Quark Browser Auto Backup

欢迎参与 Quark Browser Auto Backup 项目开发！

## 🤝 如何贡献

### 报告 Bug

如果发现 Bug，请提交 Issue 并包含：
- 问题描述
- 复现步骤
- 预期行为
- 实际行为
- 环境信息（Python 版本、Docker 版本、操作系统）

### 提出新功能

新功能建议请提交 Issue 并说明：
- 功能描述
- 使用场景
- 实现思路（可选）

### 提交代码

1. Fork 本仓库
2. 创建特性分支 (`git checkout -b feature/AmazingFeature`)
3. 提交更改 (`git commit -m 'feat: add some AmazingFeature'`)
4. 推送到分支 (`git push origin feature/AmazingFeature`)
5. 开启 Pull Request

### 代码风格

- 遵循 PEP 8 规范
- 使用 4 空格缩进
- 添加必要的注释和文档字符串
- 提交信息使用语义化格式：
  - `feat:` 新功能
  - `fix:` Bug 修复
  - `docs:` 文档更新
  - `style:` 代码格式调整
  - `refactor:` 重构
  - `test:` 测试相关
  - `chore:` 构建/工具相关

## 📦 开发环境设置

```bash
# 克隆仓库
git clone https://github.com/yourusername/quark-browser-auto-backup.git
cd quark-browser-auto-backup

# 创建虚拟环境
python3 -m venv venv
source venv/bin/activate

# 安装依赖
pip install -r requirements.txt

# 安装 Playwright
playwright install chromium
```

## 🧪 测试

```bash
# 运行测试（如果有）
pytest

# 代码检查
flake8 .
```

## 📄 许可证

本项目采用 MIT 许可证

## 🙏 致谢

感谢所有贡献者！
