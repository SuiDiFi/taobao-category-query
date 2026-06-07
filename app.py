from flask import Flask, render_template, request, jsonify
from taobao_api_extension import crawl_product_with_cookie, analyze_category_with_deepseek, BrowserPool
import os
import importlib
import sys

app = Flask(__name__)

# 当前配置
current_taobao_cookie = ""
current_qwen_api_key = ""
current_admin_password = ""

def load_config():
    """动态加载配置"""
    global current_taobao_cookie, current_qwen_api_key, current_admin_password
    if 'config' in sys.modules:
        importlib.reload(sys.modules['config'])
    else:
        import config
    from config import TAOBAO_COOKIE, QWEN_API_KEY, ADMIN_PASSWORD
    current_taobao_cookie = TAOBAO_COOKIE
    current_qwen_api_key = QWEN_API_KEY
    current_admin_password = ADMIN_PASSWORD
    print(f"[配置] TAOBAO_COOKIE长度: {len(current_taobao_cookie) if current_taobao_cookie else 0}", flush=True)
    print(f"[配置] QWEN_API_KEY: {'已设置' if current_qwen_api_key else '未设置'}", flush=True)
    print(f"[配置] ADMIN_PASSWORD: {'已设置' if current_admin_password else '未设置'}", flush=True)

load_config()


def detect_input_type(query):
    """智能识别输入类型"""
    query = query.strip()
    
    # 1. 判断是否是URL
    if 'taobao.com' in query or 'tmall.com' in query or 'https://' in query or 'http://' in query:
        return 'url'
    
    # 2. 判断是否是纯数字的商品ID
    if query.isdigit() and len(query) >= 8 and len(query) <= 20:
        return 'item_id'
    
    # 3. 否则认为是商品名称
    return 'name'


def extract_item_id_from_url(url):
    """从URL中提取商品ID"""
    from urllib.parse import urlparse, parse_qs
    parsed = urlparse(url)
    query_params = parse_qs(parsed.query)
    if 'id' in query_params:
        return query_params['id'][0]
    
    # 备用正则匹配
    import re
    match = re.search(r'/item/(\d+)', parsed.path)
    if match:
        return match.group(1)
    match = re.search(r'id=(\d+)', url)
    if match:
        return match.group(1)
    
    return None


@app.route('/')
def index():
    return render_template('index.html')


@app.route('/query', methods=['POST'])
def query():
    query_text = request.form.get('query', '').strip()
    
    if not query_text:
        return jsonify({'success': False, 'error': '请输入商品链接或商品ID'})
    
    if not current_taobao_cookie:
        return jsonify({'success': False, 'error': '请先在管理页面配置淘宝Cookie'})
    
    if not current_qwen_api_key:
        return jsonify({'success': False, 'error': '请先在管理页面配置QWEN_API_KEY'})
    
    # 智能识别输入类型
    detected_type = detect_input_type(query_text)
    item_id = None
    
    if detected_type == 'url':
        item_id = extract_item_id_from_url(query_text)
        if not item_id:
            return jsonify({'success': False, 'error': '无法从链接中提取商品ID，请检查链接是否正确'})
    elif detected_type == 'item_id':
        item_id = query_text
    else:
        return jsonify({
            'success': False,
            'error': '暂不支持通过商品名称直接查询，请输入淘宝/天猫商品链接或商品ID'
        })
    
    try:
        print(f"[查询] 使用Cookie+DeepSeek方案...", flush=True)
        print(f"[调试] 原始输入: {query_text}, 识别类型: {detected_type}, 商品ID: {item_id}", flush=True)

        # 构建URL
        if 'taobao.com' in query_text or 'tmall.com' in query_text:
            url = query_text if query_text.startswith('http') else f"https://{query_text}"
        else:
            url = f"https://item.taobao.com/item.htm?id={item_id}"

        print(f"[调试] 构建的URL: {url}", flush=True)

        # 1. 使用Cookie爬取商品信息
        product_info = crawl_product_with_cookie(url, current_taobao_cookie)
        print(f"[调试] 爬取结果: {product_info}", flush=True)

        if not product_info:
            return jsonify({
                'success': False,
                'error': 'Cookie已过期或无法访问商品页面，请重新导出Cookie'
            })

        # 2. 使用DeepSeek分析商品类目
        ai_analysis = analyze_category_with_deepseek(product_info, current_qwen_api_key)

        # 3. 返回结果
        result = {
            'num_iid': item_id,
            'title': product_info['title'],
            'description': product_info.get('description', ''),
            'category_analysis': ai_analysis
        }

        return jsonify({
            'success': True,
            'data': result,
            'detected_type': detected_type
        })

    except Exception as e:
        return jsonify({'success': False, 'error': str(e)})


# 管理页面
@app.route('/admin')
def admin_page():
    return render_template('admin.html')


# 验证密码
@app.route('/admin/verify', methods=['POST'])
def verify_password():
    data = request.get_json()
    password = data.get('password', '')
    
    if password == current_admin_password:
        return jsonify({'success': True})
    else:
        return jsonify({'success': False, 'error': '密码错误'})


# 获取当前配置（安全版本 - 不返回完整敏感数据）
@app.route('/admin/config', methods=['GET'])
def get_config():
    return jsonify({
        'success': True,
        'data': {
            'taobao_cookie': current_taobao_cookie,
            'qwen_api_key': current_qwen_api_key
        }
    })


# 保存配置
@app.route('/admin/save', methods=['POST'])
def save_config():
    global current_taobao_cookie, current_qwen_api_key
    try:
        data = request.get_json()
        
        new_cookie = data.get('taobao_cookie', '').strip()
        new_api_key = data.get('qwen_api_key', '').strip()
        
        # 读取当前 config.py
        config_path = os.path.join(os.path.dirname(__file__), 'config.py')
        
        with open(config_path, 'r', encoding='utf-8') as f:
            content = f.read()
        
        # 更新 Cookie
        if new_cookie:
            if 'TAOBAO_COOKIE = ' in content:
                import re
                content = re.sub(r'TAOBAO_COOKIE\s*=\s*["\'].*?["\']', f'TAOBAO_COOKIE = {repr(new_cookie)}', content, flags=re.DOTALL)
            else:
                content += f'\nTAOBAO_COOKIE = {repr(new_cookie)}\n'
            current_taobao_cookie = new_cookie
        
        # 更新 API Key
        if new_api_key:
            if 'QWEN_API_KEY = ' in content:
                import re
                content = re.sub(r'QWEN_API_KEY\s*=\s*["\'].*?["\']', f'QWEN_API_KEY = {repr(new_api_key)}', content, flags=re.DOTALL)
            else:
                content += f'\nQWEN_API_KEY = {repr(new_api_key)}\n'
            current_qwen_api_key = new_api_key
        
        # 保存文件
        with open(config_path, 'w', encoding='utf-8') as f:
            f.write(content)
        
        print(f"[配置] 已更新配置", flush=True)
        
        return jsonify({'success': True})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)})


if __name__ == '__main__':
    try:
        app.run(debug=False, host='0.0.0.0', port=5000)
    finally:
        BrowserPool.close()
