from flask import Flask, render_template, request, jsonify
from taobao_api import TaobaoAPI

app = Flask(__name__)

try:
    from config import ONEBOUND_KEY, ONEBOUND_SECRET, ONEBOUND_API_URL
    taobao = TaobaoAPI(ONEBOUND_KEY, ONEBOUND_SECRET, ONEBOUND_API_URL)
except ImportError:
    taobao = None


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
        # 商品名称 - 提示用户
        return jsonify({
            'success': False,
            'error': '暂不支持通过商品名称直接查询，请输入淘宝/天猫商品链接或商品ID'
        })
    
    if not taobao:
        return jsonify({'success': False, 'error': '请先配置 config.py 文件'})
    
    try:
        data = taobao.get_item_info(item_id)
        if data and data.get('title'):
            return jsonify({
                'success': True,
                'data': data,
                'detected_type': detected_type
            })
        else:
            return jsonify({'success': False, 'error': '未找到商品信息'})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)})


if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
