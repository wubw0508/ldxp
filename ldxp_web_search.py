# -*- coding: utf-8 -*-
"""
全网 GPT Plus/Team/Codex Plus 商品搜索（≤ 指定价格）

独立于链动小铺搜索（ldxp_all_search.py），覆盖以下全网平台：
  1. PriceAI 比价平台 (priceai.cc) — 聚合链动小铺公开 storefront 及其他卡密平台
  2. 16688.com.cn 店铺 API — 扫描指定店铺商品列表
  3. 魔卡Store (shop.moka-ai.com) — 独立卡密平台
  4. 闲鱼 (goofish.com) — Playwright 自动化搜索
  5. 拼多多 (yangkeduo.com) — Playwright 自动化搜索
  6. 搜索引擎 (DuckDuckGo) — 网页搜索 GPT Plus/Team 购买渠道

用法:
  python3 ldxp_web_search.py 20          # 全网搜索 ≤20 元的商品
  python3 ldxp_web_search.py 20 --priceai  # 仅搜 PriceAI
  python3 ldxp_web_search.py 20 --16688    # 仅搜 16688 店铺
  python3 ldxp_web_search.py 20 --moka     # 仅搜魔卡Store
  python3 ldxp_web_search.py 20 --xianyu   # 仅搜闲鱼
  python3 ldxp_web_search.py 20 --pdd      # 仅搜拼多多
  python3 ldxp_web_search.py 20 --web       # 仅搜搜索引擎

链动小铺 API 搜索请使用: python3 ldxp_all_search.py 20
"""
import json, os, time, re, sys, urllib.request, urllib.parse

UA = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/120.0.0.0 Safari/537.36'

MAX_PRICE = int(sys.argv[1]) if len(sys.argv) > 1 else 20

PLATFORM_FLAGS = [f for f in sys.argv[2:] if f.startswith('--')]
RUN_PRICEAI = not PLATFORM_FLAGS or '--priceai' in PLATFORM_FLAGS
RUN_16688   = not PLATFORM_FLAGS or '--16688' in PLATFORM_FLAGS
RUN_MOKA    = not PLATFORM_FLAGS or '--moka' in PLATFORM_FLAGS
RUN_XIANYU  = not PLATFORM_FLAGS or '--xianyu' in PLATFORM_FLAGS
RUN_PDD     = not PLATFORM_FLAGS or '--pdd' in PLATFORM_FLAGS
RUN_WEB     = not PLATFORM_FLAGS or '--web' in PLATFORM_FLAGS

EXCLUDE = ['接码', 'api中转', 'api额度', '中转站', '刀卡',
           'gemini', 'claude', 'grok', 'midjourney', 'netflix', 'spotify',
           'cursor', 'copilot', '教程', '体验卡', '试用']

WEB_SEARCH_KEYWORDS = [
    'GPT Plus 账号 购买 低价',
    'ChatGPT Plus 账号 购买',
    'GPT Team 账号 购买 低价',
    'Codex Plus 账号 购买',
    'GPT Plus 成品号 购买',
    'ChatGPT Free 账号 购买',
    'ChatGPT 免费账号 成品',
    'Fresh Token 账号 购买',
    'fresh token GPT',
]

XIANYU_KEYWORDS = ['GPT Plus 账号', 'ChatGPT Plus', 'GPT Plus 成品', 'GPT Team 账号', 'ChatGPT Free 账号', 'Fresh Token']
PDD_KEYWORDS = ['GPT Plus 账号', 'ChatGPT Plus', 'GPT Plus 成品号', 'GPT Team', 'ChatGPT Free 账号', 'Fresh Token']

def is_plus_or_team(name):
    n = name.lower()
    if any(k in n for k in EXCLUDE):
        return False
    plus_kw = ['gpt plus', 'gpt-plus', 'chatgpt plus', 'chatgpt-plus',
               'plus成品', 'plus 成品', 'plus月卡', 'plus 月卡', 'plus会员',
               'plus 试用', 'plus试用', 'codex plus', 'codex-plus', 'plus']
    team_kw = ['gpt team', 'chatgpt team', 'gpt-team', 'team成品', 'team 成品',
               'team月卡', 'team 月卡', 'team账号', 'team账号', 'team会员', 'team席位',
               'k12', 'business']
    free_kw = ['gpt free', 'chatgpt free', 'gpt-free', 'free账号', 'free 账号',
               '免费账号', '免费成品', 'free成品']
    fresh_kw = ['fresh token', 'fresh-token', 'fresh_token', 'freshtoken',
                'fresh token', 'fresh']
    return (any(k in n for k in plus_kw) or any(k in n for k in team_kw)
            or any(k in n for k in free_kw) or any(k in n for k in fresh_kw))

def parse_price(text):
    if text is None:
        return None
    if isinstance(text, (int, float)):
        return float(text)
    m = re.search(r'(\d+\.?\d*)', str(text))
    return float(m.group(1)) if m else None


# ============================================================
# 1. PriceAI 比价平台 (priceai.cc)
# ============================================================
PRICEAI_PAGES = [
    ('ChatGPT Plus', 'https://priceai.cc/products/chatgpt-plus?stock=available'),
    ('ChatGPT Team/Business', 'https://priceai.cc/products/chatgpt-team-business?stock=available'),
]

def search_priceai():
    print("\n" + "=" * 70)
    print("【PriceAI 比价平台】搜索")
    print("=" * 70)
    results = []
    try:
        from playwright.sync_api import sync_playwright
        with sync_playwright() as p:
            browser = p.chromium.launch(headless=True)
            ctx = browser.new_context(user_agent=UA, viewport={'width': 1366, 'height': 900})
            page = ctx.new_page()
            for label, url in PRICEAI_PAGES:
                print(f"  搜索: {label}")
                try:
                    page.goto(url, timeout=30000)
                    time.sleep(5)
                    try: page.wait_for_load_state('networkidle', timeout=15000)
                    except: pass
                    # Get buy links from HTML, in order
                    html = page.content()
                    buy_links_raw = re.findall(r'href="(https://[^\"]+)"[^>]*>[^<]*前往购买', html, re.S)
                    buy_links = [l.replace('&amp;', '&') for l in buy_links_raw]
                    # Get text lines from body
                    text = page.inner_text('body')
                    lines = [l.strip() for l in text.split('\n') if l.strip()]
                    count = 0
                    buy_idx = 0
                    for i, line in enumerate(lines):
                        if line != '前往购买':
                            continue
                        link = buy_links[buy_idx] if buy_idx < len(buy_links) else ''
                        buy_idx += 1
                        # Parse the block BEFORE this '前往购买'
                        start = max(0, i - 12)
                        block = lines[start:i]
                        stock = 0
                        name = ''
                        price = 0
                        shop = ''
                        for j, bl in enumerate(block):
                            if bl.startswith('库存 '):
                                stock = int(bl.replace('库存 ', '').replace(',', ''))
                                if j + 1 < len(block):
                                    shop = block[j + 1]
                            elif bl.startswith('¥'):
                                price_m = re.search(r'(\d+\.?\d*)', bl)
                                if price_m:
                                    price = float(price_m.group(1))
                                if j > 0:
                                    for k in range(j - 1, -1, -1):
                                        prev = block[k]
                                        if prev in ('有货', '库存') or prev.startswith('库存 '):
                                            continue
                                        if re.match(r'^\d+$', prev):
                                            continue
                                        if prev.startswith('收录') or prev.startswith('公开'):
                                            continue
                                        if prev.startswith('链动小铺') or prev.startswith('吴都'):
                                            continue
                                        name = prev
                                        break
                        if price > 0 and price <= MAX_PRICE:
                            results.append({
                                'platform': f'PriceAI/{label}',
                                'name': name[:100],
                                'price': price,
                                'link': link,
                                'stock': stock,
                                'shop': shop,
                                'shop_url': '',
                            })
                            count += 1
                    print(f"    找到 {count} 个 ≤¥{MAX_PRICE} 的有货商品")
                except Exception as e:
                    print(f"    搜索失败: {e}")
            browser.close()
    except ImportError:
        print("  Playwright 未安装，跳过 PriceAI 搜索")
    except Exception as e:
        print(f"  PriceAI 搜索异常: {e}")
    seen = set()
    deduped = []
    for r in results:
        key = r.get('link') or r.get('name', '')
        if key not in seen:
            seen.add(key)
            deduped.append(r)
    print(f"  PriceAI：找到 {len(deduped)} 个去重后商品")
    return deduped

def _parse_priceai_html(html, label, results):
    """从 PriceAI 页面 HTML 中提取有货商品信息"""
    count = 0
    buy_links = re.findall(r'href="(https://[^\"]+)"[^>]*>[^<]*前往购买', html, re.S)
    if not buy_links:
        return 0
    for i, raw_link in enumerate(buy_links):
        idx = html.find(raw_link)
        # Get text between this buy link and the next (or end)
        next_idx = html.find(buy_links[i+1]) if i+1 < len(buy_links) else len(html)
        if next_idx < idx:
            next_idx = len(html)
        block = html[idx:next_idx]
        link = raw_link.replace('&amp;', '&')
        # Extract price: find ¥XX.XX in block
        price_m = re.search(r'¥\s*(\d+\.?\d*)', block)
        if not price_m:
            continue
        price = float(price_m.group(1))
        if price > MAX_PRICE:
            continue
        # Extract stock: "有货" ... "库存" ... "数字"
        stock_m = re.search(r'库存\s*</[^>]*>\s*(\d+)', block)
        stock = int(stock_m.group(1)) if stock_m else 0
        # Extract shop name: text after stock number
        shop_m = re.search(r'库存\s*</[^>]*>\s*\d+\s*</[^>]*>\s*>\s*([^<]{2,50})\s*<', block)
        if not shop_m:
            shop_m = re.search(r'\d+\s*</[^>]*>\s*>\s*([^<]{2,50})\s*<', block)
        shop = shop_m.group(1).strip() if shop_m else ''
        # Extract name: text right before ¥XX
        texts = re.findall(r'>([^<]{5,150})<', block)
        texts = [t.strip() for t in texts if t.strip()]
        name = ''
        for t in reversed(texts):
            if '分钟前' in t or '小时前' in t or '天前' in t:
                continue
            if t.startswith('¥'):
                continue
            if t in ('前往购买', '有货', '库存'):
                continue
            if re.match(r'^\d+$', t):
                continue
            name = t
            break
        results.append({
            'platform': f'PriceAI/{label}',
            'name': name[:100],
            'price': price,
            'link': link,
            'stock': stock,
            'shop': shop,
            'shop_url': '',
        })
        count += 1
    return count


# ============================================================
# 2. 魔卡Store (shop.moka-ai.com)
# ============================================================
def search_moka():
    print("\n" + "=" * 70)
    print("【魔卡Store】搜索")
    print("=" * 70)
    results = []
    try:
        req = urllib.request.Request('https://shop.moka-ai.com/', headers={'User-Agent': UA})
        with urllib.request.urlopen(req, timeout=20) as resp:
            html = resp.read().decode('utf-8', errors='ignore')
        items = re.findall(
            r'(?:GPT|gpt|ChatGPT|chatgpt|Codex|codex|Plus|plus|Team|team)[^<]*'
            r'.*?¥\s*\*?\*?\s*(\d+\.?\d*)',
            html, re.S
        )
        links = re.findall(r'href="(/buy/\d+)"', html)
        names = re.findall(r'(?:GPT|Codex|Plus|Team|Claude|国产)[^<]{2,60}(?:</a>|</p>)', html)
        print(f"  找到 {len(links)} 个商品链接")
        count = 0
        for i, link in enumerate(links):
            full_link = 'https://shop.moka-ai.com' + link
            try:
                req2 = urllib.request.Request(full_link, headers={'User-Agent': UA})
                with urllib.request.urlopen(req2, timeout=15) as resp2:
                    detail_html = resp2.read().decode('utf-8', errors='ignore')
            except:
                continue
            title_m = re.search(r'<title>(.*?)</title>', detail_html)
            price_m = re.search(r'¥\s*(\d+\.?\d*)', detail_html)
            stock_m = re.search(r'库存\((\d+)\)', detail_html)
            if not (title_m and price_m):
                continue
            title = title_m.group(1).strip()
            price = float(price_m.group(1))
            stock = int(stock_m.group(1)) if stock_m else 0
            if price > MAX_PRICE:
                continue
            if stock == 0:
                continue
            if not is_plus_or_team(title):
                continue
            results.append({
                'platform': '魔卡Store',
                'name': title[:100],
                'price': price,
                'link': full_link,
                'stock': stock,
                'shop': '魔卡AI',
                'shop_url': 'https://shop.moka-ai.com/',
            })
            count += 1
            print(f"    ¥{price} 库存{stock}件 {title[:50]}")
        print(f"  符合条件: {count} 个")
    except Exception as e:
        print(f"  魔卡Store 搜索异常: {e}")
    return results


# ============================================================
# 3. 闲鱼搜索 (goofish.com)
# ============================================================
def search_xianyu():
    print("\n" + "=" * 70)
    print("【闲鱼】搜索")
    print("=" * 70)
    results = []
    try:
        from playwright.sync_api import sync_playwright
        with sync_playwright() as p:
            browser = p.chromium.launch(headless=True)
            ctx = browser.new_context(user_agent=UA, viewport={'width': 1366, 'height': 900})
            page = ctx.new_page()
            for kw in XIANYU_KEYWORDS:
                url = f'https://www.goofish.com/search?q={urllib.parse.quote(kw)}'
                print(f"  搜索: {kw}")
                try:
                    page.goto(url, timeout=30000)
                    time.sleep(5)
                    try: page.wait_for_load_state('networkidle', timeout=15000)
                    except: pass
                    html = page.content()
                    links = re.findall(r'href="(https?://[^"]+)"', html)
                    prices = re.findall(r'[¥￥]\s*(\d+\.?\d*)', html)
                    titles = re.findall(r'(?:title|alt)="([^"]*(?:plus|gpt|chatgpt|team)[^"]*)"', html, re.I)
                    item_links = [l for l in links if '/item/' in l or '/detail' in l]
                    print(f"    页面: {len(links)}链接, {len(prices)}价格, {len(titles)}标题, {len(item_links)}商品链接")
                    count = 0
                    for il in item_links[:20]:
                        results.append({
                            'platform': '闲鱼',
                            'name': kw,
                            'price': 0,
                            'link': il,
                            'stock': 0,
                            'shop': '',
                            'shop_url': '',
                        })
                        count += 1
                    print(f"    符合条件: {count} 个")
                except Exception as e:
                    print(f"    搜索失败: {e}")
            browser.close()
    except ImportError:
        print("  Playwright 未安装，跳过闲鱼搜索")
    except Exception as e:
        print(f"  闲鱼搜索异常: {e}")
    print(f"  闲鱼：找到 {len(results)} 个符合条件商品")
    return results


# ============================================================
# 4. 拼多多搜索 (yangkeduo.com)
# ============================================================
def search_pdd():
    print("\n" + "=" * 70)
    print("【拼多多】搜索")
    print("=" * 70)
    results = []
    try:
        from playwright.sync_api import sync_playwright
        with sync_playwright() as p:
            browser = p.chromium.launch(headless=True)
            ctx = browser.new_context(
                user_agent='Mozilla/5.0 (iPhone; CPU iPhone OS 16_0 like Mac OS X) AppleWebKit/605.1.15 Mobile/15E148 Safari/604.1',
                viewport={'width': 375, 'height': 812}
            )
            page = ctx.new_page()
            for kw in PDD_KEYWORDS:
                url = f'https://mobile.yangkeduo.com/search_result.html?search_key={urllib.parse.quote(kw)}'
                print(f"  搜索: {kw}")
                try:
                    page.goto(url, timeout=30000)
                    time.sleep(3)
                    try: page.wait_for_load_state('networkidle', timeout=15000)
                    except: pass
                    items = page.query_selector_all('[class*="goods"], [class*="item"], [class*="product"]')
                    print(f"    找到 {len(items)} 个元素")
                    count = 0
                    for item in items[:30]:
                        try:
                            text = item.inner_text()
                            price = parse_price(text)
                            if price is None or price > MAX_PRICE:
                                continue
                            if not is_plus_or_team(text):
                                continue
                            link_el = item.query_selector('a[href]')
                            link = link_el.get_attribute('href') if link_el else ''
                            if link and not link.startswith('http'):
                                link = 'https://mobile.yangkeduo.com' + link
                            results.append({
                                'platform': '拼多多',
                                'name': text[:100].replace('\n', ' ').strip(),
                                'price': price,
                                'link': link,
                                'stock': 1,
                                'shop': '',
                                'shop_url': '',
                            })
                            count += 1
                        except:
                            pass
                    print(f"    符合条件: {count} 个")
                except Exception as e:
                    print(f"    搜索失败: {e}")
            browser.close()
    except ImportError:
        print("  Playwright 未安装，跳过拼多多搜索")
    except Exception as e:
        print(f"  拼多多搜索异常: {e}")
    print(f"  拼多多：找到 {len(results)} 个符合条件商品")
    return results


# ============================================================
# 5. 搜索引擎 (DuckDuckGo) 搜索
# ============================================================
def search_web():
    print("\n" + "=" * 70)
    print("【搜索引擎 DuckDuckGo】搜索（Playwright）")
    print("=" * 70)
    results = []
    try:
        from playwright.sync_api import sync_playwright
        with sync_playwright() as p:
            browser = p.chromium.launch(headless=True)
            ctx = browser.new_context(user_agent=UA, viewport={'width': 1366, 'height': 900})
            page = ctx.new_page()
            for kw in WEB_SEARCH_KEYWORDS:
                url = 'https://html.duckduckgo.com/html/?q=' + urllib.parse.quote(kw)
                print(f"  搜索: {kw}")
                try:
                    page.goto(url, timeout=30000)
                    time.sleep(3)
                    try: page.wait_for_load_state('networkidle', timeout=15000)
                    except: pass
                    html = page.content()
                    raw = re.findall(r'class="result__a"[^>]*href="([^"]+)"[^>]*>(.*?)</a>', html, re.S)
                    count = 0
                    for raw_link, title in raw:
                        title_clean = re.sub(r'<[^>]+>', '', title).strip()
                        if not title_clean or len(title_clean) < 5:
                            continue
                        m = re.search(r'uddg=([^&]+)', raw_link)
                        if m:
                            link = urllib.parse.unquote(m.group(1))
                        else:
                            link = raw_link if raw_link.startswith('http') else 'https:' + raw_link
                        price = parse_price(title_clean)
                        results.append({
                            'platform': '搜索引擎',
                            'name': title_clean[:100],
                            'price': price if price else 0,
                            'link': link,
                            'stock': 0,
                            'shop': '',
                            'shop_url': '',
                        })
                        count += 1
                    print(f"    找到 {count} 个相关链接")
                except Exception as e:
                    print(f"    搜索失败: {e}")
                time.sleep(2)
            browser.close()
    except ImportError:
        print("  Playwright 未安装，跳过搜索引擎搜索")
    except Exception as e:
        print(f"  搜索引擎异常: {e}")
    seen = set()
    deduped = []
    for r in results:
        if r['link'] not in seen:
            seen.add(r['link'])
            deduped.append(r)
    print(f"  搜索引擎：找到 {len(deduped)} 个去重后链接")
    return deduped


# ============================================================
# 16688.com.cn 店铺 API 扫描
# ============================================================
SHOP_API = 'https://www.16688.com.cn/shopApi/goods/list'

# 默认扫描的16688店铺（可扩展）
DEFAULT_16688_SHOPS = [
    ('S123284', '圆梦AI'),
    ('U7YY', 'U7Y'),
]

EXCLUDE_16688 = ['接码', 'novproxy', 'codex接马', '自动接马', 'proxy动态', '流量']

def is_plus_team_relevant(name):
    n = name.lower()
    if any(k in n for k in EXCLUDE_16688):
        return False
    return any(k in n for k in ['plus', 'team', 'free', 'gpt'])

def is_reverse_only(name):
    n = name.lower()
    return '仅反代' in n or '带rt' in n

def search_16688_shops(shops=None):
    """通过 16688.com.cn shopApi/goods/list API 扫描指定店铺商品"""
    import urllib.request as ur
    print("\n" + "=" * 70)
    print("【16688.com.cn 店铺 API】搜索")
    print("=" * 70)
    if shops is None:
        shops = DEFAULT_16688_SHOPS

    results = []
    for shop_no, shop_name in shops:
        for page_num in range(1, 4):
            body = json.dumps({
                "shop_no": shop_no,
                "goods_category_no": "",
                "keywords": "",
                "sort": "default",
                "page": page_num,
                "pageSize": 50
            }).encode()
            req = ur.Request(SHOP_API, data=body, method='POST')
            req.add_header('Content-Type', 'application/json')
            req.add_header('User-Agent', UA)
            req.add_header('Referer', f'https://www.16688.com.cn/shop/{shop_no}')
            try:
                with ur.urlopen(req, timeout=15) as resp:
                    data = json.loads(resp.read())
            except Exception as e:
                print(f"  [{shop_name}] 第{page_num}页失败: {e}")
                break
            if data.get('code') != 1:
                print(f"  [{shop_name}] 第{page_num}页: {data.get('msg')}")
                break
            d = data.get('data')
            if not d:
                break
            goods_list = d.get('list', [])
            if not goods_list:
                break
            total = d.get('total', 0)
            print(f"  [{shop_name}] 第{page_num}页: {len(goods_list)} 个商品")
            for g in goods_list:
                name = g.get('name', '')
                price = g.get('price', 0)
                stock_qty = g.get('stock_available_quantity', 0)
                stock_status = g.get('stock_available_status', '')
                goods_no = g.get('goods_no', '')
                is_stock = stock_qty > 0 or stock_status in ('low', 'normal', 'high')
                in_price = 0 < price <= MAX_PRICE
                relevant = is_plus_team_relevant(name)
                reverse_only = is_reverse_only(name)
                if in_price and relevant and not reverse_only and is_stock:
                    link = f'https://www.16688.com.cn/goods/{goods_no}'
                    results.append({
                        'platform': f'16688/{shop_name}',
                        'name': name[:100],
                        'price': price,
                        'link': link,
                        'stock': stock_qty if stock_qty > 0 else 0,
                        'shop': shop_name,
                        'shop_url': f'https://www.16688.com.cn/shop/{shop_no}',
                    })
            if page_num * 50 >= (total or len(goods_list)):
                break

    seen = set()
    deduped = []
    for r in results:
        key = r.get('link') or r.get('name', '')
        if key not in seen:
            seen.add(key)
            deduped.append(r)
    print(f"  16688店铺：找到 {len(deduped)} 个有货商品")
    return deduped


# ============================================================
# 主函数
# ============================================================
def main():
    print("=" * 70)
    print(f"全网 GPT Plus/Team/Codex Plus 商品搜索（真实价 ≤ ¥{MAX_PRICE}）")
    platforms = []
    if RUN_PRICEAI: platforms.append('PriceAI')
    if RUN_16688: platforms.append('16688店铺')
    if RUN_MOKA: platforms.append('魔卡Store')
    if RUN_XIANYU: platforms.append('闲鱼')
    if RUN_PDD: platforms.append('拼多多')
    if RUN_WEB: platforms.append('搜索引擎')
    print(f"平台: {' '.join(platforms)}")
    print(f"（链动小铺 API 搜索请使用: python3 ldxp_all_search.py {MAX_PRICE}）")
    print("=" * 70)

    all_results = []

    if RUN_PRICEAI:
        try: all_results.extend(search_priceai())
        except Exception as e: print(f"  PriceAI 搜索失败: {e}")
    if RUN_16688:
        try: all_results.extend(search_16688_shops())
        except Exception as e: print(f"  16688店铺搜索失败: {e}")
    if RUN_MOKA:
        try: all_results.extend(search_moka())
        except Exception as e: print(f"  魔卡Store 搜索失败: {e}")
    if RUN_XIANYU:
        try: all_results.extend(search_xianyu())
        except Exception as e: print(f"  闲鱼搜索失败: {e}")
    if RUN_PDD:
        try: all_results.extend(search_pdd())
        except Exception as e: print(f"  拼多多搜索失败: {e}")
    if RUN_WEB:
        try: all_results.extend(search_web())
        except Exception as e: print(f"  搜索引擎搜索失败: {e}")

    all_results.sort(key=lambda x: x.get('price', 0))

    print("\n" + "=" * 70)
    print(f"全网搜索结果（{len(all_results)} 个）")
    print("=" * 70)
    for i, it in enumerate(all_results, 1):
        stock_str = f"库存{it['stock']}件" if it.get('stock', 0) > 0 else "库存未知"
        price_str = f"¥{it.get('price', '?')}" if it.get('price', 0) > 0 else "价格未知"
        print(f"\n{i}. {price_str}  {stock_str}  [{it.get('platform', '?')}]  {it.get('name', '')}")
        if it.get('link'):
            print(f"   链接: {it.get('link', '')}")

    out = '/tmp/web_plus_team_le%d.json' % MAX_PRICE
    json.dump(all_results, open(out, 'w'), ensure_ascii=False, indent=2)
    print(f"\n✓ 已导出 {out}")
    print("=" * 70)
    print("完成")
    print("=" * 70)

if __name__ == '__main__':
    main()
