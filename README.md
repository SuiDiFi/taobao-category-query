# 淘宝/天猫商品类目查询工具

基于 Flask + Playwright + DeepSeek AI 的淘宝/天猫商品类目智能查询工具。通过 Cookie 登录后爬取商品页面，AI 自动分析并推荐最合适的商品类目。

## 功能特性

- 🔍 支持淘宝/天猫商品链接查询
- 🤖 AI 智能分析商品类目
- 🔐 管理后台 - 安全的配置管理
- 🎨 科技感 Web 界面
- 🚀 支持 Docker/宝塔/一键部署

## 在线演示

访问 http://你的服务器IP:5000

## 快速开始

### 环境要求

- Python 3.8+
- Linux 服务器（Ubuntu/CentOS）
- 淘宝账号 Cookie
- 阿里云百炼 API Key

### 安装依赖

```bash
pip install -r requirements.txt
python -m playwright install chromium
```

### 配置

1. 复制配置文件：
```bash
cp config.example.py config.py
```

2. 编辑 `config.py`：
```python
ADMIN_PASSWORD = "你的管理密码"
TAOBAO_COOKIE = "你的淘宝Cookie"
QWEN_API_KEY = "你的阿里云百炼API Key"
```

3. 启动服务：
```bash
python app.py
```

## 使用方法

### 1. 访问首页
浏览器打开 http://localhost:5000

### 2. 配置凭证
- 点击右上角「⚙️ 管理页面」
- 登录后配置淘宝 Cookie 和阿里云 API Key

### 3. 查询商品类目
- 输入淘宝/天猫商品链接
- 或直接输入商品 ID
- 点击查询获取 AI 分析结果

## 部署方式

### 方式一：宝塔面板（推荐）

详细教程请查看 [部署指南.md](部署指南.md)

1. 安装 Python 项目管理器
2. 上传项目文件
3. 配置反向代理
4. 访问域名

### 方式二：一键部署脚本

```bash
chmod +x deploy.sh
sudo ./deploy.sh
```

### 方式三：Docker 部署

```bash
# 构建镜像
docker build -t taobao-crawler .

# 运行容器
docker run -d -p 5000:5000 \
  -v $(pwd)/config.py:/app/config.py \
  taobao-crawler
```

## 获取凭证

### 淘宝 Cookie

1. 登录淘宝网页版
2. 按 F12 打开开发者工具
3. 切换到 Network 标签
4. 刷新页面，点击任意请求
5. 在 Headers 中找到 Cookie 字段
6. 复制完整的 Cookie 值

### 阿里云百炼 API Key

1. 访问 https://dashscope.console.aliyun.com/
2. 创建 API Key
3. 复制 Key 到管理页面

## 项目结构

```
taobao-crawler/
├── app.py                    # Flask 主程序
├── taobao_api_extension.py   # Cookie爬虫 + AI分析
├── config.example.py         # 配置模板
├── requirements.txt          # Python依赖
├── deploy.sh                 # 一键部署脚本
├── 部署指南.md                # 详细部署教程
└── templates/
    ├── index.html            # 查询页面
    └── admin.html            # 管理页面
```

## 技术栈

- **后端**: Flask, Playwright, Requests
- **前端**: HTML5, CSS3, JavaScript
- **AI**: DeepSeek (阿里云百炼)

## 安全建议

1. 修改默认管理密码
2. 配置 HTTPS 访问
3. 定期更新 Cookie
4. 使用环境变量存储敏感信息

## 常见问题

### Q: Cookie 多久过期？
通常几天到几周不等。当查询失败时，请重新导出 Cookie。

### Q: 查询速度慢？
Playwright 需要启动浏览器，首次约 15-20 秒，后续约 8-12 秒。

### Q: 支持哪些商品？
支持淘宝/天猫大部分商品，虚拟商品、成人用品等特殊类目除外。

## License

MIT License

## 免责声明

本工具仅供学习研究使用，请勿用于商业违规用途。
