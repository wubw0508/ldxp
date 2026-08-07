# -*- coding: utf-8 -*-
"""
链动小铺 全站 GPT Plus/Team 商品搜索（≤ 指定价格）
通过商家后台货源广场接口 merchantApi/MyParent/searchGoodsList 跨店搜索全站商品，
直接取接口返回的权威 price，按价格上限过滤。

凭据来自项目已有脚本：账号 yoyowu / 密码 wubowen187。
首次无 cookie 时用 Playwright 登录获取 cookie，之后用 curl/requests 直调接口翻页。
"""
import json, os, time, re, sys
import urllib.request

USERNAME = 'yoyowu'
PASSWORD = 'wubowen187'
COOKIE_FILE = '/tmp/opencode/ldxp_cookies.json'
COOKIE_HEADER_FILE = '/tmp/ldxp_cookie_header.txt'
LOGIN_URL = 'https://pay.ldxp.cn/merchant/login'
SQUARE_URL = 'https://pay.ldxp.cn/merchant/my_parent/source_square'
SEARCH_API = 'https://pay.ldxp.cn/merchantApi/MyParent/searchGoodsList'
UA = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/120.0.0.0 Safari/537.36'

# 价格上限（元）
MAX_PRICE = int(sys.argv[1]) if len(sys.argv) > 1 else 20

# 搜索关键词（全站商品搜索，每个关键词独立翻页，最后合并去重）
SEARCH_KEYWORDS = ['gpt plus', 'chatgpt plus', 'gpt team', 'chatgpt team',
                    'plus 成品', 'team 成品', 'codex plus', 'plus成品', 'plus']

# 排除词（非 plus/team 账号本身）
EXCLUDE = ['接码', 'api中转', 'api额度', '中转站', '刀卡',
           'gemini', 'claude', 'grok', 'midjourney', 'netflix', 'spotify',
           'cursor', 'copilot', '教程', '体验卡', '试用']

def is_plus_or_team(name):
    n = name.lower()
    if any(k in n for k in EXCLUDE):
        return False
    plus_kw = ['gpt plus', 'gpt-plus', 'chatgpt plus', 'chatgpt-plus',
               'plus成品', 'plus 成品', 'plus月卡', 'plus 月卡', 'plus会员',
               'plus 试用', 'plus试用', 'codex plus', 'codex-plus', 'plus']
    team_kw = ['gpt team', 'chatgpt team', 'gpt-team', 'team成品', 'team 成品',
               'team月卡', 'team 月卡', 'team账号', 'team账号', 'team会员', 'team席位']
    return any(k in n for k in plus_kw) or any(k in n for k in team_kw)

def login_and_save_cookie():
    """用 Playwright 登录并保存 cookie（含 header 形式）"""
    from playwright.sync_api import sync_playwright
    os.makedirs(os.path.dirname(COOKIE_FILE), exist_ok=True)
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        ctx = browser.new_context(user_agent=UA, viewport={'width': 1366, 'height': 900})
        page = ctx.new_page()
        page.goto(LOGIN_URL, timeout=40000)
        try: page.wait_for_load_state('networkidle', timeout=30000)
        except: pass
        time.sleep(2)
        try:
            page.locator('input[placeholder="请输入用户名"]').fill(USERNAME)
            page.locator('input[placeholder="请输入密码"]').fill(PASSWORD)
            page.locator('button:has-text("立即登录")').first.click()
        except Exception as e:
            print("登录失败:", e)
        time.sleep(5)
        cookies = ctx.cookies()
        json.dump(cookies, open(COOKIE_FILE, 'w'))
        ck = '; '.join(f"{c['name']}={c['value']}" for c in cookies if c.get('name') and c.get('value'))
        open(COOKIE_HEADER_FILE, 'w').write(ck)
        browser.close()
        print(f"✓ 登录完成，cookie 已保存（{len(cookies)} 条）")

def get_cookie_header():
    if os.path.exists(COOKIE_HEADER_FILE) and os.path.getsize(COOKIE_HEADER_FILE) > 0:
        return open(COOKIE_HEADER_FILE).read().strip()
    login_and_save_cookie()
    return open(COOKIE_HEADER_FILE).read().strip()

def search_page(keywords, current, page_size, cookie_header):
    """调用全站商品搜索接口，返回 (total, list)"""
    body = json.dumps({"current": current, "pageSize": page_size,
                       "name": "", "goods_type": "card", "keywords": keywords}).encode()
    req = urllib.request.Request(SEARCH_API, data=body, method='POST')
    req.add_header('Content-Type', 'application/json')
    req.add_header('Cookie', cookie_header)
    req.add_header('User-Agent', UA)
    req.add_header('Referer', SQUARE_URL)
    req.add_header('Accept-Encoding', 'identity')
    with urllib.request.urlopen(req, timeout=30) as resp:
        data = resp.read()
        if data[:1] == b'\x1f':
            import gzip
            data = gzip.decompress(data)
        d = json.loads(data)
    if d.get('code') != 1:
        raise RuntimeError(f"接口返回异常: {d}")
    return d['data']['total'], d['data']['list']

def main():
    print("=" * 70)
    print(f"链动小铺 全站 GPT Plus/Team 商品搜索（真实价 ≤ ¥{MAX_PRICE}）")
    print("=" * 70)

    cookie = get_cookie_header()

    all_items = {}  # link -> item（去重）
    for kw in SEARCH_KEYWORDS:
        try:
            total, first = search_page(kw, 1, 20, cookie)
        except Exception as e:
            # cookie 可能过期，重登一次
            print(f"[{kw}] 调用失败({e})，重登后重试...")
            login_and_save_cookie()
            cookie = get_cookie_header()
            total, first = search_page(kw, 1, 20, cookie)

        print(f"\n关键词 '{kw}' 命中 {total} 个商品")
        page_items = list(first)
        # 翻页：拉取全部结果（每页20条，最多500页）
        pages = min((total + 19) // 20, 500)
        for pg in range(2, pages + 1):
            try:
                _, lst = search_page(kw, pg, 20, cookie)
                page_items.extend(lst)
            except Exception as e:
                print(f"  翻页 {pg} 失败: {e}")
                break
        print(f"  拉取 {len(page_items)} 条")

        for g in page_items:
            link = g.get('link')
            price = g.get('price')
            name = g.get('name', '')
            if not link or price is None:
                continue
            # 仅保留：已上架(status==1) 且 有库存(stock_count>0)
            if g.get('status') != 1:
                continue
            stock = g.get('stock_count')
            if stock is None or stock <= 0:
                continue
            if price > MAX_PRICE:
                continue
            if not is_plus_or_team(name):
                continue
            # 去重（按 link）
            if link not in all_items or all_items[link]['price'] > price:
                shop = g.get('user') or {}
                all_items[link] = {
                    'name': name[:100],
                    'price': price,
                    'link': link,
                    'stock': stock,
                    'shop': shop.get('nickname', ''),
                    'shop_url': shop.get('link', ''),
                    'category': (g.get('category') or {}).get('name', ''),
                    'kw': kw,
                }

    results = sorted(all_items.values(), key=lambda x: x['price'])
    print("\n" + "=" * 70)
    print(f"筛选结果：真实价 ≤ ¥{MAX_PRICE} 且 已上架有库存 的 GPT Plus/Team 商品（{len(results)} 个）")
    print("=" * 70)
    for i, it in enumerate(results, 1):
        print(f"\n{i}. ¥{it['price']}  库存{it['stock']}件  [{it['shop']}]  {it['name']}")
        print(f"   购买链接: {it['link']}")
        print(f"   店铺: {it['shop_url']}")

    # 导出
    out = '/tmp/ldxp_plus_team_le%d.json' % MAX_PRICE
    json.dump(results, open(out, 'w'), ensure_ascii=False, indent=2)
    print(f"\n✓ 已导出 {out}")
    print("=" * 70)
    print("完成")
    print("=" * 70)

if __name__ == '__main__':
    main()
