# 淘宝/天猫商品类目查询工具

<p align="center">
  <a href="https://github.com/yourusername/taobao-category-crawler">
    <img src="https://img.shields.io/github/stars/yourusername/taobao-category-crawler.svg?style=social" alt="GitHub Stars">
  </a>
  <a href="https://github.com/yourusername/taobao-category-crawler/blob/main/LICENSE">
    <img src="https://img.shields.io/github/license/yourusername/taobao-category-crawler.svg" alt="License">
  </a>
  <a href="https://python.org">
    <img src="https://img.shields.io/badge/python-3.8%2B-blue.svg" alt="Python Version">
  </a>
</p>

基于 Flask + Playwright + DeepSeek AI 的淘宝/天猫商品类目智能查询工具。通过 Cookie 登录后爬取商品页面，AI 自动分析并推荐最合适的商品类目。

## ✨ 功能特性

- 🔍 **商品链接查询** - 支持淘宝/天猫商品链接或商品ID查询
- 🤖 **AI 智能分析** - DeepSeek AI 自动分析商品类目，精准推荐
- 🔐 **安全管理后台** - 密码保护的配置管理页面
- 🎨 **科技感界面** - 炫酷的赛博朋克风格前端界面
- 🚀 **多种部署方式** - 支持 Docker/宝塔/一键部署脚本

## 🖼️ 界面预览

### 查询页面
![查询页面](https://github.com/yourusername/taobao-category-crawler/assets/xxx/xxx)

### 管理后台
![管理后台](https://github.com/yourusername/taobao-category-crawler/assets/xxx/xxx)

## 🚀 快速开始

### 环境要求

- Python 3.8+
- Linux 服务器（Ubuntu/CentOS 推荐）
- 淘宝账号 Cookie
- 阿里云百炼 API Key

### 安装依赖

```bash
# 安装Python依赖
pip install -r requirements.txt

# 安装Playwright浏览器
python -m playwright install chromium
```

### 配置运行

```bash
# 复制配置文件
cp config.example.py config.py

# 编辑配置文件（设置密码、Cookie、API Key）
vim config.py

# 启动服务
python app.py
```

访问 http://localhost:5000 即可使用！

## 📖 使用方法

### 1. 访问首页
浏览器打开 http://你的服务器IP:5000

### 2. 配置凭证
- 点击右上角「⚙️ 管理页面」
- 输入管理密码登录
- 配置淘宝 Cookie 和阿里云 API Key

### 3. 查询商品类目
- 输入淘宝/天猫商品链接或商品ID
- 点击「查询」按钮
- 等待 AI 分析结果（约10-20秒）

## 📦 部署方式

### 方式一：宝塔面板（推荐）

详细教程请查看 [部署指南.md](部署指南.md)

1. 安装 Python 项目管理器
2. 上传项目文件到网站目录
3. 创建虚拟环境并安装依赖
4. 配置反向代理（推荐使用 Nginx）
5. 配置 SSL 证书（HTTPS）

### 方式二：一键部署脚本

```bash
chmod +x deploy.sh
sudo ./deploy.sh
```

### 方式三：Docker 部署

```bash
# 构建镜像
docker build -t taobao-category-crawler .

# 运行容器
docker run -d -p 5000:5000 \
  -v $(pwd)/config.py:/app/config.py \
  --name taobao-crawler \
  taobao-category-crawler
```

## 🔑 获取凭证

### 淘宝 Cookie

1. 使用 Chrome/Firefox 浏览器登录淘宝网页版
2. 按 F12 打开开发者工具
3. 切换到 Network 标签页
4. 刷新页面，点击任意请求
5. 在 Request Headers 中找到 Cookie 字段
6. 复制完整的 Cookie 值

### 阿里云百炼 API Key

1. 访问 [阿里云百炼控制台](https://dashscope.console.aliyun.com/)
2. 注册/登录阿里云账号
3. 创建 API Key
4. 复制 API Key 到配置页面

## 📁 项目结构

```
taobao-category-crawler/
├── app.py                    # Flask 主程序入口
├── taobao_api_extension.py   # 淘宝爬虫 + AI分析核心模块
├── config.example.py         # 配置文件模板
├── requirements.txt          # Python 依赖列表
├── deploy.sh                 # 一键部署脚本
├── 部署指南.md                # 宝塔详细部署教程
└── templates/
    ├── index.html            # 商品查询页面
    └── admin.html            # 管理员配置页面
```

## 🛠️ 技术栈

| 分类 | 技术 | 版本 |
|------|------|------|
| 后端框架 | Flask | 2.x |
| 浏览器自动化 | Playwright | 1.x |
| HTTP 请求 | Requests | 2.x |
| AI 服务 | DeepSeek (阿里云百炼) | - |
| 前端 | HTML5 + CSS3 + JavaScript | - |

## 🔒 安全建议

1. **修改默认密码** - 务必修改 `config.py` 中的默认管理密码
2. **启用 HTTPS** - 使用 Let's Encrypt 配置 SSL 证书
3. **定期更新 Cookie** - Cookie 会过期，建议定期重新获取
4. **限制访问** - 可配置 Nginx 限制特定 IP 访问管理页面
5. **环境变量存储** - 生产环境建议使用环境变量存储敏感信息

## ❓ 常见问题

### Q: Cookie 多久过期？
A: 通常几天到几周不等，取决于淘宝的安全策略。当查询失败时，请重新导出 Cookie。

### Q: 查询速度慢？
A: Playwright 需要启动浏览器并加载页面，首次查询约 15-20 秒，后续查询约 8-12 秒。

### Q: 支持哪些商品？
A: 支持淘宝/天猫大部分实物商品。虚拟商品、成人用品等特殊类目可能无法查询。

### Q: AI 分析不准确？
A: 可尝试更换商品链接或调整查询词，AI 分析基于商品标题和描述，复杂商品可能需要人工确认。

### Q: 部署后无法访问？
A: 请检查服务器防火墙设置，确保 5000 端口已开放；或配置 Nginx 反向代理。

## 📄 许可证

MIT License - 详见 [LICENSE](LICENSE)

## ⚠️ 免责声明

本工具仅供学习和研究使用，请勿用于商业违规用途。使用前请确保遵守淘宝平台规则和相关法律法规。

## 🤝 贡献

欢迎提交 Issue 和 Pull Request！

## 📧 联系方式

如有问题或建议，欢迎通过以下方式联系：
- GitHub Issues: [提交问题](https://github.com/yourusername/taobao-category-crawler/issues)

---

⭐ 如果这个项目对你有帮助，请给个 Star 支持一下！
