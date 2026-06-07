
import re
import requests
from playwright.sync_api import sync_playwright

# 全局Playwright浏览器单例
class BrowserPool:
    """Playwright浏览器连接池，复用浏览器实例加速查询"""
    _instance = None
    _browser = None
    _playwright = None
    _failed_attempts = 0
    _max_failed_attempts = 3

    @classmethod
    def get_browser(cls):
        """获取浏览器实例（单例模式），带自动重置功能"""
        try:
            if cls._browser is None:
                cls._failed_attempts = 0
                print("🚀 初始化Playwright浏览器（首次较慢，后续复用）...")
                cls._playwright = sync_playwright().start()
                cls._browser = cls._playwright.chromium.launch(headless=True)
                print("✅ 浏览器初始化完成")
            elif not cls._browser.is_connected():
                print("⚠️ 浏览器连接断开，尝试重新连接...")
                cls._failed_attempts += 1
                if cls._failed_attempts >= cls._max_failed_attempts:
                    print("🔄 多次重连失败，重置浏览器...")
                    cls.close()
                    cls._failed_attempts = 0
                    cls._playwright = sync_playwright().start()
                    cls._browser = cls._playwright.chromium.launch(headless=True)
                    print("✅ 浏览器重新初始化完成")
                else:
                    cls._browser = None
                    cls._playwright = sync_playwright().start()
                    cls._browser = cls._playwright.chromium.launch(headless=True)
            return cls._browser
        except Exception as e:
            print(f"❌ 浏览器获取失败: {e}，重置中...")
            cls.close()
            return cls.get_browser()

    @classmethod
    def close(cls):
        """关闭浏览器"""
        try:
            if cls._browser:
                cls._browser.close()
        except:
            pass
        cls._browser = None
        try:
            if cls._playwright:
                cls._playwright.stop()
        except:
            pass
        cls._playwright = None
        print("🔒 浏览器已关闭")


def crawl_product_with_cookie(url, cookie, max_retries=2):
    """
    使用Cookie爬取商品信息（复用浏览器实例）

    Args:
        url: 商品URL
        cookie: 淘宝Cookie
        max_retries: 最大重试次数

    Returns:
        商品信息字典
    """
    for attempt in range(max_retries):
        try:
            browser = BrowserPool.get_browser()

            # 创建新的上下文和页面（每个请求独立）
            context = browser.new_context()

            # 解析并添加Cookie
            cookies = []
            for part in cookie.split(';'):
                part = part.strip()
                if '=' in part:
                    name, value = part.split('=', 1)
                    cookies.append({
                        'name': name.strip(),
                        'value': value.strip(),
                        'domain': '.taobao.com',
                        'path': '/'
                    })

            context.add_cookies(cookies)

            # 创建页面
            page = context.new_page()

            # 设置User-Agent
            page.set_extra_http_headers({
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/125.0.0.0 Safari/537.36'
            })

            # 访问页面
            page.goto(url, timeout=15000, wait_until='domcontentloaded')
            page.wait_for_timeout(1500)

            # 检查是否需要登录
            page_info = page.evaluate('''() => {
                return {
                    title: document.title,
                    isLoginPage: window.location.href.includes('login.taobao.com') || document.title === '登录'
                };
            }''')

            if page_info['isLoginPage']:
                print("❌ Cookie已过期，需要重新导出")
                context.close()
                return None

            # 获取页面内容
            html = page.content()
            context.close()

            # 提取标题
            title_match = re.search(r'<title[^>]*>([^<]+)</title>', html, re.IGNORECASE)
            title = ""
            if title_match:
                title = title_match.group(1).strip()
                title = re.sub(r'[-|_]淘宝.*$', '', title).strip()

            # 提取描述
            desc_match = re.search(r'<meta[^>]*name=["\']description["\'][^>]*content=["\']([^"\']+)["\']', html, re.IGNORECASE)
            description = desc_match.group(1) if desc_match else ""

            # 提取关键词
            keywords_match = re.search(r'<meta[^>]*name=["\']keywords["\'][^>]*content=["\']([^"\']+)["\']', html, re.IGNORECASE)
            keywords = keywords_match.group(1) if keywords_match else ""

            if not title:
                print("⚠️ 无法提取商品标题，但Cookie有效，继续处理")
                title = "未获取到商品标题"

            print(f"✅ 成功提取商品标题: {title}")

            return {
                'title': title,
                'description': description,
                'keywords': keywords,
                'url': url
            }

        except Exception as e:
            print(f"❌ Cookie爬取失败 (尝试 {attempt + 1}/{max_retries}): {e}")
            if attempt == max_retries - 1:
                return None
            # 重置浏览器并重试
            BrowserPool.close()

    return None


def analyze_category_with_deepseek(product_info, api_key):
    """
    使用DeepSeek分析商品类目

    Args:
        product_info: 商品信息字典
        api_key: DeepSeek API Key

    Returns:
        AI分析结果
    """
    # 阿里云百炼 API地址
    api_url = "https://dashscope.aliyuncs.com/compatible-mode/v1/chat/completions"

    # 构造提示词
    prompt = f"""你是一个专业的淘宝商品分类专家。请根据以下商品信息，推断其在淘宝平台上的商品类目。

商品标题：{product_info['title']}
商品描述：{product_info.get('description') or '无'}
关键词：{product_info.get('keywords') or '无'}

请分析这个商品的：
1. 主要类型/品类
2. 具体类目（尽量具体到二级或三级类目）
3. 关键特征

请用以下格式回答：
商品类型：[主要类型]
推荐类目：[具体类目路径，例如：数码 > 手机 > 智能手机]
关键特征：[2-3个主要特征]

只回答以上内容，不要其他说明。
"""

    # 请求头
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json"
    }

    # 请求体
    payload = {
        "model": "deepseek-v4-pro",
        "messages": [
            {
                "role": "user",
                "content": prompt
            }
        ],
        "max_tokens": 500,
        "temperature": 0.7
    }

    print("🤖 正在调用DeepSeek分析...")

    try:
        # 发送请求
        response = requests.post(api_url, headers=headers, json=payload, timeout=60)

        if response.status_code == 200:
            result = response.json()

            # 解析结果
            if 'choices' in result and len(result['choices']) > 0:
                content = result['choices'][0]['message']['content']
                print("✅ DeepSeek分析成功！")
                return content
            else:
                print("❌ 响应格式错误")
                return None
        else:
            print(f"❌ API调用失败: {response.status_code}")
            print(f"错误信息: {response.text}")
            return None

    except Exception as e:
        print(f"❌ DeepSeek调用出错: {e}")
        return None
