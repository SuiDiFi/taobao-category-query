"""
淘宝商品查询API - 终极整合版！
支持：
1. Playwright爬取 (优先，免费)
2. 万邦API (备选，已配置)
3. 旧版爬取 (兜底)
4. 本地类目ID映射 (兜底)
"""
import requests
import re
import json
from urllib.parse import urlparse, parse_qs, unquote
from collections import Counter


def get_category_from_url_with_playwright(url):
    """
    使用Playwright从淘宝页面提取类目ID
    这个方法能绕过大部分反爬虫机制
    """
    try:
        from playwright.sync_api import sync_playwright
    except ImportError:
        return None
    
    try:
        with sync_playwright() as p:
            # 启动无头浏览器
            browser = p.chromium.launch(headless=True)
            page = browser.new_page()
            
            # 设置User-Agent
            page.set_extra_http_headers({
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/125.0.0.0 Safari/537.36'
            })
            
            # 访问页面 - 改用domcontentloaded避免等待网络请求
            page.goto(url, timeout=30000, wait_until='domcontentloaded')
            
            # 等待页面基本加载
            page.wait_for_timeout(3000)
            
            # 获取页面内容
            html = page.content()
            
            browser.close()
        
        # 提取 g_config 中的 category
        match = re.search(r'var\s+g_config\s*=\s*(\{.*?\});', html, re.DOTALL)
        if match:
            try:
                data = json.loads(match.group(1))
                if data.get("category"):
                    return data.get("category")
            except:
                pass
        
        # 尝试查找 "category":
        match2 = re.search(r'"category"\s*:\s*"(\d{6,10})"', html)
        if match2:
            return match2.group(1)
        
        # 尝试查找 categoryId
        match3 = re.search(r'"categoryId"\s*:\s*"?(\d{6,10})"?', html)
        if match3:
            return match3.group(1)
        
        # 尝试查找 cid
        match4 = re.search(r'"cid"\s*:\s*"?(\d{6,10})"?', html)
        if match4:
            return match4.group(1)
        
        # 尝试查找 data-cid
        match5 = re.search(r'data-cid=["\'](\d{6,10})["\']', html)
        if match5:
            return match5.group(1)
        
        # 尝试在script标签中查找
        match6 = re.search(r'category["\']?\s*:\s*["\']?(\d{6,10})', html)
        if match6:
            return match6.group(1)
        
        return None
    except Exception as e:
        print(f"Playwright爬取失败: {e}")
        return None


class TaobaoAPI:
    """淘宝API - 支持多种方式获取商品信息"""
    
    def __init__(self, key=None, secret=None, api_url="https://api-gw.onebound.cn/taobao/item_get"):
        self.key = key
        self.secret = secret
        self.api_url = api_url
        self.session = requests.Session()
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/125.0.0.0 Safari/537.36',
        }
    
    @staticmethod
    def extract_item_id(url):
        """从链接中提取商品ID"""
        if not url:
            return None
        parsed = urlparse(url)
        query_params = parse_qs(parsed.query)
        if 'id' in query_params:
            return query_params['id'][0]
        match = re.search(r'/item/(\d+)', parsed.path)
        if match:
            return match.group(1)
        return None
    
    def get_item_info(self, num_iid):
        """
        获取商品信息 - 智能回退！
        顺序：Playwright爬取 -> 万邦API -> 旧版爬取 -> 返回部分信息
        """
        result = {
            'num_iid': str(num_iid),
            'title': '',
            'cid': '',
            'category_name': '',
            'nick': ''
        }
        
        # ========== 方式1：优先用Playwright爬取（免费！） ==========
        print(f"[查询] 尝试用Playwright爬取淘宝页面...")
        try:
            # 构建URL
            if 'taobao.com' in str(num_iid) or 'tmall.com' in str(num_iid):
                url = num_iid if 'http' in str(num_iid) else f"https://item.taobao.com/item.htm?id={num_iid}"
            else:
                url = f"https://item.taobao.com/item.htm?id={num_iid}"
            
            cid = get_category_from_url_with_playwright(url)
            if cid:
                result['cid'] = cid
                # 用本地映射补全类目名称
                result['category_name'] = get_category_name_by_cid(cid)
                # 尝试获取标题
                title = self._try_get_title(num_iid)
                if title:
                    result['title'] = title
                print(f"✅ Playwright爬取成功！类目ID: {cid}")
                return result
        except Exception as e:
            print(f"❌ Playwright爬取失败：{e}")
        
        # ========== 方式2：万邦API ==========
        if self.key and self.secret:
            print(f"[查询] 尝试用万邦API获取商品 {num_iid}...")
            try:
                data = self._get_item_info_onebound(num_iid)
                if data and data.get('title'):
                    result.update(data)
                    # 尝试用本地映射补全类目名称
                    if result.get('cid') and not result.get('category_name'):
                        result['category_name'] = get_category_name_by_cid(result['cid'])
                    print(f"✅ 万邦API获取成功！")
                    return result
            except Exception as e:
                print(f"❌ 万邦API失败：{e}")
        
        # ========== 方式3：尝试旧版爬取 ==========
        print(f"[查询] 尝试旧版爬取淘宝页面...")
        try:
            data = self._try_crawl(num_iid)
            if data and data.get('title'):
                result.update(data)
                if result.get('cid') and not result.get('category_name'):
                    result['category_name'] = get_category_name_by_cid(result['cid'])
                print(f"✅ 旧版爬取成功！")
                return result
        except Exception as e:
            print(f"❌ 旧版爬取失败：{e}")
        
        # ========== 方式4：至少返回商品ID ==========
        print(f"⚠️ 所有方式都未获取完整信息，返回基础信息")
        return result
    
    def _try_get_title(self, num_iid):
        """尝试获取商品标题"""
        try:
            url = f"https://item.taobao.com/item.htm?id={num_iid}"
            response = self.session.get(url, headers=self.headers, timeout=10, allow_redirects=True)
            text = response.text
            title_match = re.search(r'<title[^>]*>([^<]+)</title>', text, re.IGNORECASE)
            if title_match:
                title = title_match.group(1).strip()
                title = re.sub(r'[-|]淘宝.*$', '', title).strip()
                if title and '详情页' not in title:
                    return title
        except:
            pass
        return None
    
    def _get_item_info_onebound(self, num_iid):
        """万邦API方式"""
        params = {
            'key': self.key,
            'secret': self.secret,
            'num_iid': num_iid
        }
        response = self.session.get(self.api_url, params=params, timeout=10)
        response.raise_for_status()
        result = response.json()
        if result.get('success') == 0:
            raise Exception(result.get('error', 'API调用失败'))
        if 'item' in result:
            item = result['item']
            cid = str(item.get('cid', '')) if item.get('cid') else ''
            category_name = item.get('cat_name', '') or item.get('category_name', '')
            
            # 尝试从item中获取更完整的类目路径
            if not category_name and 'category_path' in item:
                category_name = item['category_path']
            if not category_name and 'cid_name' in item:
                category_name = item['cid_name']
                
            return {
                'num_iid': item.get('num_iid'),
                'title': item.get('title'),
                'cid': cid,
                'category_name': category_name,
                'nick': item.get('nick')
            }
        return None
    
    def _try_crawl(self, num_iid):
        """尝试爬取淘宝页面"""
        result = {}
        
        # 尝试H5页面
        try:
            url = f'https://h5.m.taobao.com/awp/core/detail.htm?id={num_iid}'
            response = self.session.get(url, headers=self.headers, timeout=10, allow_redirects=True)
            text = response.text
            
            # 提取标题
            title_match = re.search(r'<title[^>]*>([^<]+)</title>', text, re.IGNORECASE)
            if title_match:
                title = title_match.group(1).strip()
                title = re.sub(r'[-|]淘宝.*$', '', title).strip()
                title = re.sub(r'[-|]天猫.*$', '', title).strip()
                if title and '详情页' not in title:
                    result['title'] = title
            
            # 提取所有数字ID找cid
            all_numbers = re.findall(r'"(\d{6,12})"', text)
            if all_numbers:
                num_counts = Counter(all_numbers)
                for num, count in num_counts.most_common(5):
                    if num != num_iid and len(num) >= 6:
                        result['cid'] = num
                        break
            
            # 提取nick
            nick_matches = re.findall(r'"nick"\s*:\s*"([^"]{2,30})"', text)
            if nick_matches:
                for nick in nick_matches:
                    if nick and len(nick) > 1 and 'cid' not in nick.lower():
                        result['nick'] = nick
                        break
            
            if result.get('title') or result.get('cid'):
                return result
        except:
            pass
        
        # 尝试PC页面
        try:
            url = f'https://item.taobao.com/item.htm?id={num_iid}'
            response = self.session.get(url, headers=self.headers, timeout=10, allow_redirects=True)
            text = response.text
            
            # 提取标题
            if not result.get('title'):
                title_match = re.search(r'<title[^>]*>([^<]+)</title>', text, re.IGNORECASE)
                if title_match:
                    title = title_match.group(1).strip()
                    title = re.sub(r'[-|]淘宝.*$', '', title).strip()
                    if title and '详情页' not in title:
                        result['title'] = title
            
            if result.get('title') or result.get('cid'):
                return result
        except:
            pass
        
        return result


# ========== 本地类目ID映射表 ==========
CATEGORY_MAP = {
    # 服饰鞋包类
    '16': '女装/女士精品',
    '50000697': '男装',
    '50008165': '女鞋',
    '50011740': '男鞋',
    '50006843': '箱包皮具/热销女包/男包',
    '50012029': '服饰配件/皮带/帽子/围巾',
    '50013864': '女士内衣/男士内衣/家居服',
    
    # 母婴类
    '1801': '母婴',
    '50008589': '童装/婴儿装/亲子装',
    '50014386': '玩具/童车/益智/积木/模型',
    '50022521': '奶粉/辅食/营养品/零食',
    '50022522': '尿片/洗护/喂哺/推车床',
    '35': '孕妇装/孕产妇用品/营养',
    
    # 美妆个护类
    '50022517': '彩妆/香水/美妆工具',
    '1802': '美容护肤/美体/精油',
    '50023818': '洗护清洁剂/卫生巾/纸/香薰',
    '127240010': '美发护发/假发',
    
    # 食品生鲜类
    '50002766': '零食/坚果/特产',
    '50016428': '茶',
    '50017116': '咖啡/麦片/冲饮',
    '50008141': '粮油调味/速食/干货/烘焙',
    '50026316': '水产肉类/新鲜蔬果/熟食',
    '122650002': '酒类',
    
    # 数码家电类
    '50012100': '手机',
    '1101': '电脑硬件/显示器/电脑周边',
    '50018298': '笔记本电脑',
    '50024457': '3C数码配件',
    '50008090': 'MP3/MP4/iPod/录音笔',
    '50011972': '数码相机/单反相机/摄像机',
    '50018004': '办公设备/耗材/相关服务',
    '50007216': '大家电',
    '50012082': '生活电器',
    '50012108': '厨房电器',
    '125134002': '个人护理/保健/按摩器材',
    
    # 家居家装类
    '50003891': '居家日用',
    '50020484': '床上用品',
    '27': '家装主材',
    '50020332': '基础建材',
    '50008163': '住宅家具',
    '50016380': '家居饰品',
    '122928002': '特色手工艺',
    
    # 运动户外类
    '50013886': '运动服/休闲服装',
    '50010728': '运动鞋new',
    '50010788': '运动/瑜伽/健身/球迷用品',
    '50003800': '户外/登山/野营/旅行用品',
    '50014822': '户外装备>多功能工具',
    '50022858': '运动包/户外包/配件',
    
    # 汽车用品类
    '50011699': '汽车/用品/配件/改装',
    '26': '摩托车/装备/配件',
    '50027088': '电动车/配件/交通工具',
    
    # 图书文娱类
    '33': '书籍/杂志/报纸',
    '50016423': '书籍/杂志',
    '50020275': '音乐/影视/明星/音像',
    '50025864': '鲜花速递/花卉仿真/绿植园艺',
    
    # 宠物生活类
    '50020805': '宠物/宠物食品及用品',
    
    # 珠宝饰品类
    '50004958': '珠宝/钻石/翡翠/黄金',
    '50011397': '饰品/流行首饰/时尚饰品新',
    '50013193': 'ZIPPO/瑞士军刀/眼镜',
    
    # 文具办公类
    '1213': '文具电教/文化用品/商务用品',
    
    # 游戏动漫类
    '20': '电玩/配件/游戏/攻略',
    '50007305': '玩具/模型/动漫/早教/益智',
    
    # 其他服务类
    '201159706': '商务/设计服务-设计服务-2D/3D绘图',
    '124090002': '购物提货券/蛋糕面包',
    
    # 乐器类
    '50019095': '乐器/吉他/钢琴/配件',
    
    # 更多常用类目
    '50006523': '鲜花速递/花卉仿真/绿植园艺',
    '50022718': '医疗及健康服务',
    '50005002': '家庭/个人清洁工具',
    '50012711': '收纳整理',
    '50013870': '餐饮具',
    '50016348': '厨房/烹饪用具',
    '50016364': '家庭环境清洁',
    '50014961': '节庆用品/礼品',
    '50022850': '婚庆/创意礼品',
    '50012716': '洗护清洁剂/卫生巾/纸/香薰',
    '50014938': '居家布艺',
    '50012713': '保暖防护',
    '50019412': '缝纫/针织用品',
    '50022868': '特色手工艺',
    '50012968': '个性定制/设计服务/DIY',
    '122654002': '网店/网络服务/软件',
    '50012765': '本地生活服务',
    '124272002': '外卖/外送/订餐服务',
    '50022707': '电影/演出/体育赛事',
    '50025598': '休闲娱乐',
    '50024527': '购物提货券',
    '50024283': '餐饮美食卡券',
    '50024284': '休闲娱乐卡券',
    '50023497': '本地化生活服务',
    '201108003': '生活娱乐充值',
    '124094002': '餐饮美食',
    '124096002': '生活服务',
    '124104002': '酒店客栈',
    '50022703': '景点门票/实景演出/周边游',
    '50022704': '国内机票/国际机票/增值服务',
    '50022705': '旅游度假/邮轮/签证',
    '50025599': '特价酒店/特色客栈/公寓旅馆',
    '50026532': '租车/租车自驾游',
}


def get_category_name_by_cid(cid):
    """根据类目ID获取类目名称"""
    if not cid:
        return ""
    cid_str = str(cid)
    if cid_str in CATEGORY_MAP:
        return CATEGORY_MAP[cid_str]
    
    # 尝试模糊匹配
    for map_cid, name in CATEGORY_MAP.items():
        if cid_str.startswith(map_cid[:4]) or map_cid.startswith(cid_str[:4]):
            return f"{name} (推测)"
    
    return ""


def add_category_mapping(cid, name):
    """添加新的类目映射"""
    CATEGORY_MAP[str(cid)] = name
