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
LOGIN_URL = 'https://wzyp.cn/merchant/login'
SQUARE_URL = 'https://wzyp.cn/merchant/my_parent/source_square'
SEARCH_API = 'https://wzyp.cn/merchantApi/MyParent/searchGoodsList'
UA = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/120.0.0.0 Safari/537.36'

# 价格上限（元）
MAX_PRICE = int(sys.argv[1]) if len(sys.argv) > 1 else 20

# 搜索关键词（全站商品搜索，每个关键词独立翻页，最后合并去重）
SEARCH_KEYWORDS = ['gpt plus', 'chatgpt plus', 'gpt team', 'chatgpt team',
                    'plus 成品', 'team 成品', 'codex plus', 'plus成品', 'plus',
                    'gpt free', 'chatgpt free', 'free 成品', '免费账号', 'free账号',
                    'fresh token', 'fresh_token', 'freshtoken', 'fresh']

# 排除词（非 plus/team 账号本身）
EXCLUDE = ['接码', 'api中转', 'api额度', '中转站', '刀卡',
           'gemini', 'claude', 'grok', 'midjourney', 'netflix', 'spotify',
           'cursor', 'copilot', '教程', '体验卡', '试用', '免费试用']

def is_plus_or_team(name):
    n = name.lower()
    if any(k in n for k in EXCLUDE):
        return False
    plus_kw = ['gpt plus', 'gpt-plus', 'chatgpt plus', 'chatgpt-plus',
               'plus成品', 'plus 成品', 'plus月卡', 'plus 月卡', 'plus会员',
               'plus 试用', 'plus试用', 'codex plus', 'codex-plus', 'plus']
    team_kw = ['gpt team', 'chatgpt team', 'gpt-team', 'team成品', 'team 成品',
               'team月卡', 'team 月卡', 'team账号', 'team账号', 'team会员', 'team席位']
    free_kw = ['gpt free', 'chatgpt free', 'gpt-free', 'free账号', 'free 账号',
               '免费账号', '免费成品', 'free成品']
    fresh_kw = ['fresh token', 'fresh-token', 'fresh_token', 'freshtoken',
                'fresh_token', 'fresh']
    return (any(k in n for k in plus_kw) or any(k in n for k in team_kw)
            or any(k in n for k in free_kw) or any(k in n for k in fresh_kw))

def login_and_save_cookie():
    """用 Playwright 登录并保存 cookie（含 header 形式）
    由于登录页有验证码，需用有头浏览器让用户手动输入验证码。"""
    from playwright.sync_api import sync_playwright
    os.makedirs(os.path.dirname(COOKIE_FILE), exist_ok=True)
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=False)
        ctx = browser.new_context(user_agent=UA, viewport={'width': 1366, 'height': 900})
        page = ctx.new_page()
        page.goto(LOGIN_URL, timeout=40000)
        try: page.wait_for_load_state('networkidle', timeout=30000)
        except: pass
        time.sleep(2)
        try:
            page.locator('input[placeholder="请输入用户名"]').fill(USERNAME)
            page.locator('input[placeholder="请输入密码"]').fill(PASSWORD)
        except Exception as e:
            print("填充用户名/密码失败:", e)
        print("=" * 50)
        print("⚠ 登录页需要验证码！")
        print("请在弹出的浏览器窗口中：")
        print("  1. 输入验证码")
        print("  2. 点击「立即登录」按钮")
        print("等待登录完成（最多 5 分钟）...")
        print("=" * 50)
        # 等待用户手动输入验证码并登录
        for _ in range(300):
            time.sleep(1)
            if 'login' not in page.url:
                break
        if 'login' in page.url:
            print("⚠ 登录超时，cookie 可能无效")
        else:
            print("✓ 检测到页面跳转，登录成功")
        time.sleep(3)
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

def search_page(keywords, current, page_size, cookie_header, retries=5):
    """调用全站商品搜索接口，返回 (total, list)。遇限流/反爬自动退避重试"""
    import gzip
    for attempt in range(retries):
        body = json.dumps({"current": current, "pageSize": page_size,
                           "name": "", "goods_type": "card", "keywords": keywords}).encode()
        req = urllib.request.Request(SEARCH_API, data=body, method='POST')
        req.add_header('Content-Type', 'application/json')
        req.add_header('Cookie', cookie_header)
        req.add_header('User-Agent', UA)
        req.add_header('Referer', SQUARE_URL)
        req.add_header('Accept-Encoding', 'identity')
        try:
            with urllib.request.urlopen(req, timeout=30) as resp:
                data = resp.read()
        except Exception as e:
            print(f"  ⚠ 第{attempt+1}次请求异常: {e}")
            time.sleep(20 * (attempt + 1))
            continue
        if data[:1] == b'\x1f':
            data = gzip.decompress(data)
        # 被限流时返回 HTML
        if data[:1:].lstrip()[:1] in (b'<', b'{') and b'doctype' in data[:200].lower():
            print(f"  ⚠ 第{attempt+1}次被限流(HTML)，退避 {30*(attempt+1)}s 后重试")
            time.sleep(30 * (attempt + 1))
            continue
        try:
            d = json.loads(data)
        except Exception:
            print(f"  ⚠ 第{attempt+1}次 JSON 解析失败，退避 {20*(attempt+1)}s 后重试")
            time.sleep(20 * (attempt + 1))
            continue
        if d.get('code') != 1:
            print(f"  ⚠ 第{attempt+1}次接口异常: {d.get('msg')}")
            time.sleep(15 * (attempt + 1))
            continue
        return d['data']['total'], d['data']['list']
    raise RuntimeError(f"关键词 {keywords} 第{current}页重试{retries}次仍失败")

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
            try:
                login_and_save_cookie()
            except Exception as le:
                print(f"  重登失败: {le}")
            cookie = get_cookie_header()
            try:
                total, first = search_page(kw, 1, 20, cookie)
            except Exception as e2:
                print(f"[{kw}] 重试后仍失败({e2})，跳过该关键词继续")
                continue

        print(f"\n关键词 '{kw}' 命中 {total} 个商品")
        page_items = list(first)
        # 翻页：拉取全部结果（每页20条，最多500页）
        pages = min((total + 19) // 20, 500)
        for pg in range(2, pages + 1):
            time.sleep(0.5)  # 页间延时，降低触发限流概率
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
        # 增量保存，避免中途崩溃丢失已抓数据
        inc = '/tmp/ldxp_plus_team_le%d_partial.json' % MAX_PRICE
        json.dump(sorted(all_items.values(), key=lambda x: x['price']), open(inc, 'w'), ensure_ascii=False, indent=2)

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
