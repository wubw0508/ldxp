# -*- coding: utf-8 -*-
"""
全网 GPT Plus/Team/Codex Plus 商品搜索 — 扩展平台（≤ 指定价格）

独立于 ldxp_web_search.py，覆盖更多平台：
  搜索引擎:
    1. Bing (bing.com)
    2. 百度 (baidu.com)
    3. 搜狗 (sogou.com)
  电商平台:
    4. 微店 (weidian.com)
    5. 转转 (zhuanzhuan.com)
    6. 淘宝 (taobao.com) — 尝试无登录搜索
  发卡平台:
    7. 卡卡森林 (kakaslf.com)
    8. catfk.com
    9. 独角数卡 (dujiaoka.com)
  论坛社区:
    10. V2EX (v2ex.com)
    11. Hostloc (hostloc.com)
    12. GitHub (github.com)
    13. 吾爱破解 (52pojie.cn)

用法:
  python3 ldxp_global_search.py 20             # 全部平台
  python3 ldxp_global_search.py 20 --bing       # 仅 Bing
  python3 ldxp_global_search.py 20 --baidu      # 仅百度
  python3 ldxp_global_search.py 20 --sogou      # 仅搜狗
  python3 ldxp_global_search.py 20 --weidian    # 仅微店
  python3 ldxp_global_search.py 20 --zhuanzhuan # 仅转转
  python3 ldxp_global_search.py 20 --taobao     # 仅淘宝
  python3 ldxp_global_search.py 20 --kakaslf     # 仅卡卡森林
  python3 ldxp_global_search.py 20 --catfk      # 仅 catfk.com
  python3 ldxp_global_search.py 20 --dujiaoka    # 仅独角数卡
  python3 ldxp_global_search.py 20 --v2ex        # 仅 V2EX
  python3 ldxp_global_search.py 20 --hostloc     # 仅 Hostloc
  python3 ldxp_global_search.py 20 --github      # 仅 GitHub
  python3 ldxp_global_search.py 20 --52pojie     # 仅吾爱破解
  python3 ldxp_global_search.py 20 --se           # 所有搜索引擎
  python3 ldxp_global_search.py 20 --shop         # 所有电商平台
  python3 ldxp_global_search.py 20 --card         # 所有发卡平台
  python3 ldxp_global_search.py 20 --forum        # 所有论坛社区
"""
import json, os, time, re, sys, urllib.request, urllib.parse, urllib.error

UA = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/120.0.0.0 Safari/537.36'
MOBILE_UA = 'Mozilla/5.0 (iPhone; CPU iPhone OS 16_0 like Mac OS X) AppleWebKit/605.1.15 Mobile/15E148 Safari/604.1'

MAX_PRICE = int(sys.argv[1]) if len(sys.argv) > 1 else 20

PLATFORM_FLAGS = set(f for f in sys.argv[2:] if f.startswith('--'))
ALL = not PLATFORM_FLAGS

SE_GROUP = {'--bing', '--baidu', '--sogou'}
SHOP_GROUP = {'--weidian', '--zhuanzhuan', '--taobao'}
CARD_GROUP = {'--kakaslf', '--catfk', '--dujiaoka'}
FORUM_GROUP = {'--v2ex', '--hostloc', '--github', '--52pojie'}

def flag(name):
    if ALL:
        return True
    if name in PLATFORM_FLAGS:
        return True
    if '--se' in PLATFORM_FLAGS and name in SE_GROUP:
        return True
    if '--shop' in PLATFORM_FLAGS and name in SHOP_GROUP:
        return True
    if '--card' in PLATFORM_FLAGS and name in CARD_GROUP:
        return True
    if '--forum' in PLATFORM_FLAGS and name in FORUM_GROUP:
        return True
    return False

EXCLUDE = ['接码', 'api中转', 'api额度', '中转站', '刀卡',
           'gemini', 'claude', 'grok', 'midjourney', 'netflix', 'spotify',
           'cursor', 'copilot', '教程', '体验卡', '试用']

SEARCH_KEYWORDS = [
    'GPT Plus 账号 购买 低价',
    'ChatGPT Plus 成品号',
    'GPT Team 账号 购买',
    'Codex Plus 账号',
    'ChatGPT Plus 20元',
    'GPT Plus 月卡 便宜',
    'ChatGPT Free 账号 购买',
    'ChatGPT 免费账号 成品',
    'Fresh Token 账号 购买',
    'fresh token GPT',
]

def is_plus_or_team(name):
    n = name.lower()
    if any(k in n for k in EXCLUDE):
        return False
    plus_kw = ['gpt plus', 'gpt-plus', 'chatgpt plus', 'chatgpt-plus',
               'plus成品', 'plus 成品', 'plus月卡', 'plus 月卡', 'plus会员',
               'codex plus', 'codex-plus', 'plus']
    team_kw = ['gpt team', 'chatgpt team', 'gpt-team', 'team成品', 'team 成品',
               'team月卡', 'team 月卡', 'team账号', 'team会员', 'team席位',
               'k12', 'business']
    free_kw = ['gpt free', 'chatgpt free', 'gpt-free', 'free账号', 'free 账号',
               '免费账号', '免费成品', 'free成品']
    fresh_kw = ['fresh token', 'fresh-token', 'fresh_token', 'freshtoken',
                'fresh']
    return (any(k in n for k in plus_kw) or any(k in n for k in team_kw)
            or any(k in n for k in free_kw) or any(k in n for k in fresh_kw))

def parse_price(text):
    if text is None:
        return None
    if isinstance(text, (int, float)):
        return float(text)
    m = re.search(r'(\d+\.?\d*)', str(text))
    return float(m.group(1)) if m else None

def url_fetch(url, timeout=20, headers=None):
    """用 urllib 获取页面内容"""
    h = {'User-Agent': UA, 'Accept': 'text/html,application/json,*/*'}
    if headers:
        h.update(headers)
    req = urllib.request.Request(url, headers=h)
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        data = resp.read()
        if data[:1] == b'\x1f':
            import gzip
            data = gzip.decompress(data)
        return data.decode('utf-8', errors='ignore')


# ============================================================
# 1. Bing 搜索 (bing.com)
# ============================================================
def search_bing():
    print("\n" + "=" * 70)
    print("【Bing 搜索】")
    print("=" * 70)
    results = []
    try:
        from playwright.sync_api import sync_playwright
        with sync_playwright() as p:
            browser = p.chromium.launch(headless=True)
            ctx = browser.new_context(user_agent=UA, viewport={'width': 1366, 'height': 900})
            page = ctx.new_page()
            for kw in SEARCH_KEYWORDS[:4]:
                url = 'https://www.bing.com/search?q=' + urllib.parse.quote(kw)
                print(f"  搜索: {kw}")
                try:
                    page.goto(url, timeout=30000)
                    time.sleep(3)
                    try: page.wait_for_load_state('networkidle', timeout=10000)
                    except: pass
                    html = page.content()
                    # Bing 搜索结果
                    items = re.findall(
                        r'<li[^>]*class="b_algo"[^>]*>.*?<h2[^>]*><a[^>]*href="([^"]+)"[^>]*>(.*?)</a>',
                        html, re.S
                    )
                    count = 0
                    for link, title_html in items:
                        title = re.sub(r'<[^>]+>', '', title_html).strip()
                        if not title or len(title) < 5:
                            continue
                        price = parse_price(title)
                        results.append({
                            'platform': 'Bing',
                            'name': title[:100],
                            'price': price if price else 0,
                            'link': link,
                            'stock': 0,
                            'shop': '',
                            'shop_url': '',
                        })
                        count += 1
                    print(f"    找到 {count} 个结果")
                except Exception as e:
                    print(f"    搜索失败: {e}")
                time.sleep(1)
            browser.close()
    except ImportError:
        print("  Playwright 未安装，跳过 Bing 搜索")
    except Exception as e:
        print(f"  Bing 搜索异常: {e}")
    seen = set()
    deduped = []
    for r in results:
        if r['link'] not in seen:
            seen.add(r['link'])
            deduped.append(r)
    print(f"  Bing：找到 {len(deduped)} 个去重后链接")
    return deduped


# ============================================================
# 2. 百度搜索 (baidu.com)
# ============================================================
def search_baidu():
    print("\n" + "=" * 70)
    print("【百度搜索】")
    print("=" * 70)
    results = []
    try:
        from playwright.sync_api import sync_playwright
        with sync_playwright() as p:
            browser = p.chromium.launch(headless=True)
            ctx = browser.new_context(user_agent=UA, viewport={'width': 1366, 'height': 900})
            page = ctx.new_page()
            for kw in SEARCH_KEYWORDS[:4]:
                url = 'https://www.baidu.com/s?wd=' + urllib.parse.quote(kw)
                print(f"  搜索: {kw}")
                try:
                    page.goto(url, timeout=30000)
                    time.sleep(3)
                    try: page.wait_for_load_state('networkidle', timeout=10000)
                    except: pass
                    html = page.content()
                    # 百度搜索结果
                    items = re.findall(
                        r'<div[^>]*class="result[^"]*"[^>]*>.*?<a[^>]*href="([^"]+)"[^>]*>(.*?)</a>',
                        html, re.S
                    )
                    count = 0
                    for link, title_html in items:
                        title = re.sub(r'<[^>]+>', '', title_html).strip()
                        if not title or len(title) < 5:
                            continue
                        results.append({
                            'platform': '百度',
                            'name': title[:100],
                            'price': 0,
                            'link': link,
                            'stock': 0,
                            'shop': '',
                            'shop_url': '',
                        })
                        count += 1
                    print(f"    找到 {count} 个结果")
                except Exception as e:
                    print(f"    搜索失败: {e}")
                time.sleep(2)
            browser.close()
    except ImportError:
        print("  Playwright 未安装，跳过百度搜索")
    except Exception as e:
        print(f"  百度搜索异常: {e}")
    seen = set()
    deduped = []
    for r in results:
        if r['link'] not in seen:
            seen.add(r['link'])
            deduped.append(r)
    print(f"  百度：找到 {len(deduped)} 个去重后链接")
    return deduped


# ============================================================
# 3. 搜狗搜索 (sogou.com)
# ============================================================
def search_sogou():
    print("\n" + "=" * 70)
    print("【搜狗搜索】")
    print("=" * 70)
    results = []
    try:
        from playwright.sync_api import sync_playwright
        with sync_playwright() as p:
            browser = p.chromium.launch(headless=True)
            ctx = browser.new_context(user_agent=UA, viewport={'width': 1366, 'height': 900})
            page = ctx.new_page()
            for kw in SEARCH_KEYWORDS[:4]:
                url = 'https://www.sogou.com/web?query=' + urllib.parse.quote(kw)
                print(f"  搜索: {kw}")
                try:
                    page.goto(url, timeout=30000)
                    time.sleep(3)
                    try: page.wait_for_load_state('networkidle', timeout=10000)
                    except: pass
                    html = page.content()
                    # 搜狗搜索结果
                    items = re.findall(
                        r'<h3[^>]*class="vr-title"[^>]*>.*?<a[^>]*href="([^"]+)"[^>]*>(.*?)</a>',
                        html, re.S
                    )
                    count = 0
                    for link, title_html in items:
                        title = re.sub(r'<[^>]+>', '', title_html).strip()
                        if not title or len(title) < 5:
                            continue
                        results.append({
                            'platform': '搜狗',
                            'name': title[:100],
                            'price': 0,
                            'link': link,
                            'stock': 0,
                            'shop': '',
                            'shop_url': '',
                        })
                        count += 1
                    print(f"    找到 {count} 个结果")
                except Exception as e:
                    print(f"    搜索失败: {e}")
                time.sleep(1)
            browser.close()
    except ImportError:
        print("  Playwright 未安装，跳过搜狗搜索")
    except Exception as e:
        print(f"  搜狗搜索异常: {e}")
    seen = set()
    deduped = []
    for r in results:
        if r['link'] not in seen:
            seen.add(r['link'])
            deduped.append(r)
    print(f"  搜狗：找到 {len(deduped)} 个去重后链接")
    return deduped


# ============================================================
# 4. 微店搜索 (weidian.com)
# ============================================================
def search_weidian():
    print("\n" + "=" * 70)
    print("【微店搜索】")
    print("=" * 70)
    results = []
    try:
        from playwright.sync_api import sync_playwright
        with sync_playwright() as p:
            browser = p.chromium.launch(headless=True)
            ctx = browser.new_context(user_agent=UA, viewport={'width': 1366, 'height': 900})
            page = ctx.new_page()
            keywords = ['GPT Plus 账号', 'ChatGPT Plus', 'GPT Team 账号', 'Codex Plus', 'Fresh Token']
            for kw in keywords:
                url = f'https://www.weidian.com/search/?keyword={urllib.parse.quote(kw)}'
                print(f"  搜索: {kw}")
                try:
                    page.goto(url, timeout=30000)
                    time.sleep(5)
                    try: page.wait_for_load_state('networkidle', timeout=15000)
                    except: pass
                    html = page.content()
                    # 微店商品链接
                    links = re.findall(r'href="(https?://[^"]*weidian\.com/item[^"]*)"', html)
                    prices = re.findall(r'[¥￥]\s*(\d+\.?\d*)', html)
                    titles = re.findall(r'(?:title|alt)="([^"]*(?:plus|gpt|chatgpt|team|codex)[^"]*)"', html, re.I)
                    count = 0
                    for i, link in enumerate(links[:20]):
                        price = 0
                        if i < len(prices):
                            price = float(prices[i])
                        if price > 0 and price > MAX_PRICE:
                            continue
                        title = titles[i] if i < len(titles) else kw
                        results.append({
                            'platform': '微店',
                            'name': title[:100],
                            'price': price,
                            'link': link,
                            'stock': 0,
                            'shop': '',
                            'shop_url': '',
                        })
                        count += 1
                    print(f"    页面: {len(links)}链接, {len(prices)}价格, {len(titles)}标题")
                    print(f"    符合条件: {count} 个")
                except Exception as e:
                    print(f"    搜索失败: {e}")
            browser.close()
    except ImportError:
        print("  Playwright 未安装，跳过微店搜索")
    except Exception as e:
        print(f"  微店搜索异常: {e}")
    print(f"  微店：找到 {len(results)} 个符合条件商品")
    return results


# ============================================================
# 5. 转转搜索 (zhuanzhuan.com)
# ============================================================
def search_zhuanzhuan():
    print("\n" + "=" * 70)
    print("【转转搜索】")
    print("=" * 70)
    results = []
    try:
        from playwright.sync_api import sync_playwright
        with sync_playwright() as p:
            browser = p.chromium.launch(headless=True)
            ctx = browser.new_context(user_agent=UA, viewport={'width': 1366, 'height': 900})
            page = ctx.new_page()
            keywords = ['GPT Plus 账号', 'ChatGPT Plus 成品号', 'GPT Team 账号', 'Fresh Token']
            for kw in keywords:
                url = f'https://www.zhuanzhuan.com/search?keyword={urllib.parse.quote(kw)}'
                print(f"  搜索: {kw}")
                try:
                    page.goto(url, timeout=30000)
                    time.sleep(5)
                    try: page.wait_for_load_state('networkidle', timeout=15000)
                    except: pass
                    html = page.content()
                    links = re.findall(r'href="(/detail/[^"]+)"', html)
                    prices = re.findall(r'[¥￥]\s*(\d+\.?\d*)', html)
                    titles = re.findall(r'(?:title|alt)="([^"]*(?:plus|gpt|chatgpt|team)[^"]*)"', html, re.I)
                    count = 0
                    for i, link in enumerate(links[:20]):
                        full_link = 'https://www.zhuanzhuan.com' + link
                        price = float(prices[i]) if i < len(prices) else 0
                        if price > 0 and price > MAX_PRICE:
                            continue
                        title = titles[i] if i < len(titles) else kw
                        results.append({
                            'platform': '转转',
                            'name': title[:100],
                            'price': price,
                            'link': full_link,
                            'stock': 0,
                            'shop': '',
                            'shop_url': '',
                        })
                        count += 1
                    print(f"    页面: {len(links)}链接, {len(prices)}价格, {len(titles)}标题")
                    print(f"    符合条件: {count} 个")
                except Exception as e:
                    print(f"    搜索失败: {e}")
            browser.close()
    except ImportError:
        print("  Playwright 未安装，跳过转转搜索")
    except Exception as e:
        print(f"  转转搜索异常: {e}")
    print(f"  转转：找到 {len(results)} 个符合条件商品")
    return results


# ============================================================
# 6. 淘宝搜索 (taobao.com) — 尝试无登录
# ============================================================
def search_taobao():
    print("\n" + "=" * 70)
    print("【淘宝搜索】")
    print("=" * 70)
    results = []
    try:
        from playwright.sync_api import sync_playwright
        with sync_playwright() as p:
            browser = p.chromium.launch(headless=True)
            ctx = browser.new_context(user_agent=UA, viewport={'width': 1366, 'height': 900})
            page = ctx.new_page()
            keywords = ['GPT Plus 账号', 'ChatGPT Plus 成品号', 'GPT Team 账号', 'Fresh Token']
            for kw in keywords:
                url = f'https://s.taobao.com/search?q={urllib.parse.quote(kw)}'
                print(f"  搜索: {kw}")
                try:
                    page.goto(url, timeout=30000)
                    time.sleep(5)
                    try: page.wait_for_load_state('networkidle', timeout=15000)
                    except: pass
                    html = page.content()
                    # 淘宝商品链接
                    links = re.findall(r'href="(//detail\.taobao\.com/item\.htm[^"]*)"', html)
                    prices = re.findall(r'[¥￥]\s*(\d+\.?\d*)', html)
                    titles = re.findall(r'(?:title|alt)="([^"]*(?:plus|gpt|chatgpt|team)[^"]*)"', html, re.I)
                    count = 0
                    for i, link in enumerate(links[:20]):
                        full_link = 'https:' + link
                        price = float(prices[i]) if i < len(prices) else 0
                        if price > 0 and price > MAX_PRICE:
                            continue
                        title = titles[i] if i < len(titles) else kw
                        results.append({
                            'platform': '淘宝',
                            'name': title[:100],
                            'price': price,
                            'link': full_link,
                            'stock': 0,
                            'shop': '',
                            'shop_url': '',
                        })
                        count += 1
                    print(f"    页面: {len(links)}链接, {len(prices)}价格, {len(titles)}标题")
                    print(f"    符合条件: {count} 个")
                except Exception as e:
                    print(f"    搜索失败: {e}")
            browser.close()
    except ImportError:
        print("  Playwright 未安装，跳过淘宝搜索")
    except Exception as e:
        print(f"  淘宝搜索异常: {e}")
    print(f"  淘宝：找到 {len(results)} 个符合条件商品")
    return results


# ============================================================
# 7. 卡卡森林 (kakaslf.com)
# ============================================================
def search_kakaslf():
    print("\n" + "=" * 70)
    print("【卡卡森林】搜索")
    print("=" * 70)
    results = []
    # 尝试多个已知的卡卡森林域名
    domains = [
        'https://www.kakaslf.com',
        'https://kakaslf.com',
        'https://www.kakaslf.cn',
    ]
    for base in domains:
        try:
            html = url_fetch(base, timeout=15)
            if html and len(html) > 500:
                print(f"  连接成功: {base}")
                # 搜索商品
                links = re.findall(r'href="(/(?:buy|product|goods|item)/[^"]+)"', html)
                prices = re.findall(r'[¥￥]\s*(\d+\.?\d*)', html)
                titles = re.findall(r'(?:title|alt)="([^"]*(?:plus|gpt|chatgpt|team|codex)[^"]*)"', html, re.I)
                count = 0
                for i, link in enumerate(links[:20]):
                    full_link = base + link
                    price = float(prices[i]) if i < len(prices) else 0
                    if price > 0 and price > MAX_PRICE:
                        continue
                    title = titles[i] if i < len(titles) else ''
                    results.append({
                        'platform': '卡卡森林',
                        'name': title[:100],
                        'price': price,
                        'link': full_link,
                        'stock': 0,
                        'shop': '',
                        'shop_url': base,
                    })
                    count += 1
                print(f"    页面: {len(links)}链接, {len(prices)}价格, {len(titles)}标题")
                print(f"    符合条件: {count} 个")
                break
        except Exception as e:
            print(f"  连接失败 {base}: {e}")
    print(f"  卡卡森林：找到 {len(results)} 个符合条件商品")
    return results


# ============================================================
# 8. catfk.com
# ============================================================
def search_catfk():
    print("\n" + "=" * 70)
    print("【catfk.com】搜索")
    print("=" * 70)
    results = []
    try:
        base = 'https://catfk.com'
        # 尝试搜索接口
        for kw in ['gpt plus', 'gpt team', 'codex plus']:
            try:
                url = f'{base}/search?keyword={urllib.parse.quote(kw)}'
                html = url_fetch(url, timeout=15)
                links = re.findall(r'href="(/item/[^"]+)"', html)
                prices = re.findall(r'[¥￥]\s*(\d+\.?\d*)', html)
                titles = re.findall(r'<title>(.*?)</title>', html)
                count = 0
                for i, link in enumerate(links[:20]):
                    full_link = base + link
                    price = float(prices[i]) if i < len(prices) else 0
                    if price > 0 and price > MAX_PRICE:
                        continue
                    results.append({
                        'platform': 'catfk',
                        'name': kw,
                        'price': price,
                        'link': full_link,
                        'stock': 0,
                        'shop': '',
                        'shop_url': base,
                    })
                    count += 1
                print(f"  搜索 '{kw}': {len(links)}链接, {len(prices)}价格, 符合: {count}个")
            except Exception as e:
                print(f"  搜索 '{kw}' 失败: {e}")
    except Exception as e:
        print(f"  catfk 搜索异常: {e}")
    print(f"  catfk：找到 {len(results)} 个符合条件商品")
    return results


# ============================================================
# 9. 独角数卡 (dujiaoka.com) — 尝试已知站点
# ============================================================
def search_dujiaoka():
    print("\n" + "=" * 70)
    print("【独角数卡站点】搜索")
    print("=" * 70)
    results = []
    # 独角数卡是开源发卡系统，很多站点使用
    # 尝试一些已知的独角数卡站点
    sites = [
        'https://shop.dujiaoka.com',
        'https://dujiaoka.com',
        'https://www.dujiaoka.com',
        'https://card.dujiaoka.com',
    ]
    for base in sites:
        try:
            html = url_fetch(base, timeout=10)
            if html and len(html) > 500:
                print(f"  连接成功: {base}")
                links = re.findall(r'href="(/(?:buy|product|goods)[^"]*)"', html)
                prices = re.findall(r'[¥￥]\s*(\d+\.?\d*)', html)
                count = 0
                for i, link in enumerate(links[:20]):
                    full_link = base + link
                    price = float(prices[i]) if i < len(prices) else 0
                    if price > 0 and price > MAX_PRICE:
                        continue
                    results.append({
                        'platform': '独角数卡',
                        'name': '',
                        'price': price,
                        'link': full_link,
                        'stock': 0,
                        'shop': '',
                        'shop_url': base,
                    })
                    count += 1
                print(f"    页面: {len(links)}链接, {len(prices)}价格, 符合: {count}个")
                break
        except Exception as e:
            print(f"  连接失败 {base}: {str(e)[:50]}")
    print(f"  独角数卡：找到 {len(results)} 个符合条件商品")
    return results


# ============================================================
# 10. V2EX (v2ex.com)
# ============================================================
def search_v2ex():
    print("\n" + "=" * 70)
    print("【V2EX】搜索")
    print("=" * 70)
    results = []
    try:
        for kw in ['GPT Plus', 'ChatGPT Plus', 'GPT Team', 'Codex Plus']:
            try:
                url = f'https://www.v2ex.com/api/topics/search.json?q={urllib.parse.quote(kw)}'
                html = url_fetch(url, timeout=15, headers={'Accept': 'application/json'})
                data = json.loads(html)
                topics = data if isinstance(data, list) else data.get('results', data.get('topics', []))
                count = 0
                for t in topics[:10]:
                    title = t.get('title', '')
                    link = f"https://www.v2ex.com/t/{t.get('id', '')}"
                    content = t.get('content', '')[:200]
                    price = parse_price(title) or parse_price(content)
                    results.append({
                        'platform': 'V2EX',
                        'name': title[:100],
                        'price': price if price else 0,
                        'link': link,
                        'stock': 0,
                        'shop': t.get('member', {}).get('username', ''),
                        'shop_url': '',
                    })
                    count += 1
                print(f"  搜索 '{kw}': {count} 条帖子")
            except Exception as e:
                print(f"  搜索 '{kw}' 失败: {str(e)[:50]}")
    except Exception as e:
        print(f"  V2EX 搜索异常: {e}")
    print(f"  V2EX：找到 {len(results)} 个结果")
    return results


# ============================================================
# 11. Hostloc (hostloc.com)
# ============================================================
def search_hostloc():
    print("\n" + "=" * 70)
    print("【Hostloc】搜索")
    print("=" * 70)
    results = []
    try:
        from playwright.sync_api import sync_playwright
        with sync_playwright() as p:
            browser = p.chromium.launch(headless=True)
            ctx = browser.new_context(user_agent=UA, viewport={'width': 1366, 'height': 900})
            page = ctx.new_page()
            for kw in ['GPT Plus', 'ChatGPT Plus', 'GPT Team']:
                url = f'https://hostloc.com/search.php?searchsubmit=yes&srchtxt={urllib.parse.quote(kw)}'
                print(f"  搜索: {kw}")
                try:
                    page.goto(url, timeout=30000)
                    time.sleep(3)
                    try: page.wait_for_load_state('networkidle', timeout=10000)
                    except: pass
                    html = page.content()
                    # Hostloc 帖子链接
                    items = re.findall(
                        r'<a[^>]*href="(thread-[^"]+)"[^>]*class="s_xst"[^>]*>(.*?)</a>',
                        html, re.S
                    )
                    count = 0
                    for link, title_html in items[:10]:
                        title = re.sub(r'<[^>]+>', '', title_html).strip()
                        full_link = f'https://hostloc.com/{link}'
                        results.append({
                            'platform': 'Hostloc',
                            'name': title[:100],
                            'price': 0,
                            'link': full_link,
                            'stock': 0,
                            'shop': '',
                            'shop_url': '',
                        })
                        count += 1
                    print(f"    找到 {count} 条帖子")
                except Exception as e:
                    print(f"    搜索失败: {str(e)[:50]}")
                time.sleep(1)
            browser.close()
    except ImportError:
        print("  Playwright 未安装，跳过 Hostloc 搜索")
    except Exception as e:
        print(f"  Hostloc 搜索异常: {e}")
    print(f"  Hostloc：找到 {len(results)} 个结果")
    return results


# ============================================================
# 12. GitHub (github.com)
# ============================================================
def search_github():
    print("\n" + "=" * 70)
    print("【GitHub】搜索")
    print("=" * 70)
    results = []
    try:
        for kw in ['chatgpt plus account', 'gpt plus account share', 'chatgpt team invite']:
            try:
                url = f'https://api.github.com/search/repositories?q={urllib.parse.quote(kw)}&sort=stars&per_page=5'
                html = url_fetch(url, timeout=15, headers={'Accept': 'application/json'})
                data = json.loads(html)
                items = data.get('items', [])
                count = 0
                for item in items:
                    title = item.get('full_name', '')
                    desc = item.get('description', '') or ''
                    link = item.get('html_url', '')
                    results.append({
                        'platform': 'GitHub',
                        'name': f"{title}: {desc}"[:100],
                        'price': 0,
                        'link': link,
                        'stock': 0,
                        'shop': item.get('owner', {}).get('login', ''),
                        'shop_url': item.get('owner', {}).get('html_url', ''),
                    })
                    count += 1
                print(f"  搜索 '{kw}': {count} 个仓库")
            except Exception as e:
                print(f"  搜索 '{kw}' 失败: {str(e)[:50]}")
    except Exception as e:
        print(f"  GitHub 搜索异常: {e}")
    print(f"  GitHub：找到 {len(results)} 个结果")
    return results


# ============================================================
# 13. 吾爱破解 (52pojie.cn)
# ============================================================
def search_52pojie():
    print("\n" + "=" * 70)
    print("【吾爱破解】搜索")
    print("=" * 70)
    results = []
    try:
        from playwright.sync_api import sync_playwright
        with sync_playwright() as p:
            browser = p.chromium.launch(headless=True)
            ctx = browser.new_context(user_agent=UA, viewport={'width': 1366, 'height': 900})
            page = ctx.new_page()
            for kw in ['ChatGPT Plus', 'GPT Plus 账号', 'GPT Team']:
                url = f'https://www.52pojie.cn/search.php?searchsubmit=yes&srchtxt={urllib.parse.quote(kw)}'
                print(f"  搜索: {kw}")
                try:
                    page.goto(url, timeout=30000)
                    time.sleep(3)
                    try: page.wait_for_load_state('networkidle', timeout=10000)
                    except: pass
                    html = page.content()
                    # 吾爱破解帖子链接
                    items = re.findall(
                        r'<a[^>]*href="(thread-[^"]+)"[^>]*class="s_xst"[^>]*>(.*?)</a>',
                        html, re.S
                    )
                    count = 0
                    for link, title_html in items[:10]:
                        title = re.sub(r'<[^>]+>', '', title_html).strip()
                        full_link = f'https://www.52pojie.cn/{link}'
                        results.append({
                            'platform': '吾爱破解',
                            'name': title[:100],
                            'price': 0,
                            'link': full_link,
                            'stock': 0,
                            'shop': '',
                            'shop_url': '',
                        })
                        count += 1
                    print(f"    找到 {count} 条帖子")
                except Exception as e:
                    print(f"    搜索失败: {str(e)[:50]}")
                time.sleep(1)
            browser.close()
    except ImportError:
        print("  Playwright 未安装，跳过吾爱破解搜索")
    except Exception as e:
        print(f"  吾爱破解搜索异常: {e}")
    print(f"  吾爱破解：找到 {len(results)} 个结果")
    return results


# ============================================================
# 主函数
# ============================================================
def main():
    print("=" * 70)
    print(f"全网扩展搜索 GPT Plus/Team/Codex Plus 商品（真实价 ≤ ¥{MAX_PRICE}）")
    platforms = []
    if flag('--bing'): platforms.append('Bing')
    if flag('--baidu'): platforms.append('百度')
    if flag('--sogou'): platforms.append('搜狗')
    if flag('--weidian'): platforms.append('微店')
    if flag('--zhuanzhuan'): platforms.append('转转')
    if flag('--taobao'): platforms.append('淘宝')
    if flag('--kakaslf'): platforms.append('卡卡森林')
    if flag('--catfk'): platforms.append('catfk')
    if flag('--dujiaoka'): platforms.append('独角数卡')
    if flag('--v2ex'): platforms.append('V2EX')
    if flag('--hostloc'): platforms.append('Hostloc')
    if flag('--github'): platforms.append('GitHub')
    if flag('--52pojie'): platforms.append('吾爱破解')
    print(f"平台: {' '.join(platforms)}")
    print(f"（链动小铺搜索请使用: python3 ldxp_all_search.py {MAX_PRICE}）")
    print(f"（PriceAI/魔卡/闲鱼/拼多多请使用: python3 ldxp_web_search.py {MAX_PRICE}）")
    print("=" * 70)

    all_results = []

    if flag('--bing'):
        try: all_results.extend(search_bing())
        except Exception as e: print(f"  Bing 搜索失败: {e}")
    if flag('--baidu'):
        try: all_results.extend(search_baidu())
        except Exception as e: print(f"  百度搜索失败: {e}")
    if flag('--sogou'):
        try: all_results.extend(search_sogou())
        except Exception as e: print(f"  搜狗搜索失败: {e}")
    if flag('--weidian'):
        try: all_results.extend(search_weidian())
        except Exception as e: print(f"  微店搜索失败: {e}")
    if flag('--zhuanzhuan'):
        try: all_results.extend(search_zhuanzhuan())
        except Exception as e: print(f"  转转搜索失败: {e}")
    if flag('--taobao'):
        try: all_results.extend(search_taobao())
        except Exception as e: print(f"  淘宝搜索失败: {e}")
    if flag('--kakaslf'):
        try: all_results.extend(search_kakaslf())
        except Exception as e: print(f"  卡卡森林搜索失败: {e}")
    if flag('--catfk'):
        try: all_results.extend(search_catfk())
        except Exception as e: print(f"  catfk 搜索失败: {e}")
    if flag('--dujiaoka'):
        try: all_results.extend(search_dujiaoka())
        except Exception as e: print(f"  独角数卡搜索失败: {e}")
    if flag('--v2ex'):
        try: all_results.extend(search_v2ex())
        except Exception as e: print(f"  V2EX 搜索失败: {e}")
    if flag('--hostloc'):
        try: all_results.extend(search_hostloc())
        except Exception as e: print(f"  Hostloc 搜索失败: {e}")
    if flag('--github'):
        try: all_results.extend(search_github())
        except Exception as e: print(f"  GitHub 搜索失败: {e}")
    if flag('--52pojie'):
        try: all_results.extend(search_52pojie())
        except Exception as e: print(f"  吾爱破解搜索失败: {e}")

    # 去重
    seen = set()
    deduped = []
    for r in all_results:
        key = r.get('link') or r.get('name', '')
        if key and key not in seen:
            seen.add(key)
            deduped.append(r)

    deduped.sort(key=lambda x: x.get('price', 0))

    print("\n" + "=" * 70)
    print(f"全网扩展搜索结果（{len(deduped)} 个）")
    print("=" * 70)
    for i, it in enumerate(deduped, 1):
        stock_str = f"库存{it['stock']}件" if it.get('stock', 0) > 0 else "库存未知"
        price_str = f"¥{it.get('price', '?')}" if it.get('price', 0) > 0 else "价格未知"
        print(f"\n{i}. {price_str}  {stock_str}  [{it.get('platform', '?')}]  {it.get('name', '')}")
        if it.get('link'):
            print(f"   链接: {it.get('link', '')}")

    out = '/tmp/global_plus_team_le%d.json' % MAX_PRICE
    json.dump(deduped, open(out, 'w'), ensure_ascii=False, indent=2)
    print(f"\n✓ 已导出 {out}")
    print("=" * 70)
    print("完成")
    print("=" * 70)

if __name__ == '__main__':
    main()
