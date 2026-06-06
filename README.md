
# 淘宝类目查询工具

一个简单易用的淘宝/天猫商品类目查询工具，通过商品链接或ID查询商品类目信息。

## ✨ 功能特点

- 🔍 支持多种输入方式：商品链接、商品ID、商品名称
- 🎯 多种查询方式：免费爬取 + 付费API双路并行
- 📱 美观的响应式界面，支持PC和移动端
- ⚡ 闪电般的查询速度
- 🌟 炫酷的动态粒子效果

## 🚀 快速开始

### 前置要求

- Python 3.8+
- pip

### 安装步骤

#### 1. 克隆项目

```bash
git clone &lt;你的GitHub仓库地址&gt;
cd 淘宝目录查询
```

#### 2. 安装Python依赖

```bash
pip install -r requirements.txt
```

#### 3. 安装Playwright浏览器

```bash
python -m playwright install chromium
```

#### 4. 配置API（可选）

如果你想使用万邦API获取更完整的商品信息：

```bash
# 复制配置文件
copy config.example.py config.py
```

然后编辑 `config.py`，填入你的：
- `ONEBOUND_KEY`
- `ONEBOUND_SECRET`

注：如果没有万邦API，也可以直接使用免费爬取功能。

#### 5. 运行项目

```bash
python app.py
```

访问 http://localhost:5000 即可使用！

## 📁 项目结构

```
淘宝目录查询/
├── taobao_api.py          # 淘宝API封装类（支持多种查询方式）
├── app.py                 # Flask Web应用
├── config.example.py      # 配置示例文件
├── requirements.txt       # Python依赖
├── README.md             # 项目说明文档
└── templates/
    └── index.html        # 美观的查询前端页面
```

## 💡 使用说明

### 查询方式

1. **商品链接**：直接粘贴淘宝/天猫商品链接
   - 例如：`https://item.taobao.com/item.htm?id=123456789012`
   
2. **商品ID**：输入商品ID
   - 例如：`123456789012`
   
3. **商品名称**：输入商品名称（调用万邦API搜索）

### 查询结果

查询后会显示：
- 📦 商品标题
- 🏷️ 商品图片
- 🏪 卖家昵称
- 📂 类目ID
- 📋 类目名称（如果获取到）

### 查询流程

系统会按以下优先级尝试获取数据：

1. **Playwright免费爬取**（首选，完全免费）
2. **万邦API**（备用，需要配置API Key）
3. **旧版爬取**（兜底方案）

## 🔧 技术栈

- **后端**：Flask (Python)
- **前端**：HTML5 + CSS3 + JavaScript
- **爬取**：Playwright + Requests
- **API**：万邦API（可选）

## ⚠️ 注意事项

1. **Playwright免费爬取**：
   - 可能因为淘宝页面结构变化而失效
   - 类目数据可能需要手动去淘宝搜索
   
2. **万邦API**：
   - 最稳定可靠的方案
   - 需要付费使用

3. **类目名称**：
   - 如果只获取到类目ID，可以去淘宝卖家中心输入ID搜索类目
   - 系统内置了常用类目映射表

## 📝 开发相关

### 本地调试

```bash
# 调试模式运行
python app.py
# 访问 http://localhost:5000
```

### 测试Playwright功能

```bash
python test_playwright.py
```

## 🤝 贡献

欢迎提交 Issue 和 Pull Request！

## 📄 许可证

MIT License

---

**注意**：本工具仅供学习和个人使用。请遵守淘宝的服务条款，合理使用！

