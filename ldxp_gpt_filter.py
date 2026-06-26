# -*- coding: utf-8 -*-
"""
链动小铺 GPT Plus / Team 商品全站筛选脚本
通过多种方式发现店铺，筛选有库存、已上架的 GPT Plus 和 Team 商品
支持获取具体商品的购买链接
"""
from playwright.sync_api import sync_playwright
import time
import re

BASE_URL = 'https://pay.ldxp.cn'

# 价格上限（元）：只保留售价不超过此价格的 GPT Plus / Team 商品
MAX_PRICE = 20

# 已确认存在的链动小铺GPT相关店铺（来源：搜索引擎、比价网站、用户分享等）
KNOWN_SHOPS = [
    'YXCTJAH4', 'caitou', 'ZGD5QFB5', 'WURK0XWX',
    'shenqianAI', 'VR2QADTP', 'plus7', 'ChatShare',
    'plusmall', 'hleeee', 'z.muooy',
    'YVKR2Y55', 'Z5TYQAAH',
]

# GPT Plus / Team 相关关键词
GPT_PLUS_TEAM_KEYWORDS = [
    'gpt plus', 'gpt-plus', 'chatgpt plus', 'chatgpt-plus',
    'gpt team', 'chatgpt team', 'gpt business', 'chatgpt business',
    'plus成品号', 'plus月卡', 'plus充值', 'plus独享', 'plus会员',
    '成品plus', '成品 plus',
    'team月卡', 'team账号', 'team席位', 'team会员', 'k12 team',
    'gpt5', 'gpt-5', 'gpt 5',
    'plus 月卡', 'plus 成品', 'plus独享',
    '官方充值', '官充', '正规充值',
    'k12 plus',
    'gpt-plus成品', 'gpt plus成品',
]

# 排除的关键词（非 GPT Plus/Team 商品）
EXCLUDE_KEYWORDS = [
    '接码', 'api中转', 'api额度', '中转站', '体验卡',
    'codex接码', '刀卡', '0刀卡', '接码服务',
    'gemini', 'claude', 'grok', 'midjourney',
    'netflix', 'spotify', 'youtube',
]

def is_gpt_plus_or_team(name):
    """判断是否是 GPT Plus 或 Team 相关商品"""
    name_lower = name.lower()

    # 排除不相关的商品
    if any(kw in name_lower for kw in EXCLUDE_KEYWORDS):
        return False

    # 检查是否包含 GPT Plus / Team 关键词
    return any(kw in name_lower for kw in GPT_PLUS_TEAM_KEYWORDS)

def get_card_item_url(page, card, name):
    """点击单张商品卡片，从弹窗里取 /item/ 购买链接（取不到则回退到店铺页）"""
    try:
        card.scroll_into_view_if_needed(timeout=2000)
        card.click(timeout=3000)
        page.wait_for_timeout(500)

        href = None
        try:
            modal = page.locator('.arco-modal, .arco-drawer, [role=dialog]').first
            if modal and modal.is_visible(timeout=1500):
                link = modal.locator('a[href*="/item/"]').first
                href = link.get_attribute('href') if link else None
        except Exception:
            href = None

        # 关闭弹窗
        try:
            close = page.locator('button:has-text("取消"), .arco-modal-close, .arco-icon-close, [aria-label="Close"]').first
            if close and close.is_visible(timeout=800):
                close.click(timeout=1000)
            else:
                page.keyboard.press('Escape')
        except Exception:
            page.keyboard.press('Escape')
        page.wait_for_timeout(250)

        if href:
            return BASE_URL + href if href.startswith('/') else href
    except Exception:
        pass
    return None

def parse_shop_items(page, shop_id):
    """解析店铺页面，支持两种页面结构：
    1. 旧版 .goods_item（.name / .nowPrice / .stock）
    2. 新版 .goods-group-item（.goods-item-info-title / .goods-item-price-main / .stock）
    """
    url = f'{BASE_URL}/shop/{shop_id}'
    items = []

    try:
        page.goto(url, timeout=15000)
        page.wait_for_load_state('networkidle', timeout=15000)
        time.sleep(3)

        # 先尝试新版结构，再回退到旧版
        cards = page.locator('.goods-group-item').all()
        if not cards:
            cards = page.locator('.goods_item').all()
        if not cards:
            return items

        # 第一遍：不点击，只读 name/price/stock
        records = []
        for card in cards:
            try:
                name = card.locator('.goods-item-info-title, .name').first.inner_text(timeout=2000).strip()
            except Exception:
                name = ''
            if not name:
                continue
            if not is_gpt_plus_or_team(name):
                continue

            price = None
            try:
                ptxt = card.locator('.goods-item-price-main, .nowPrice').first.inner_text(timeout=2000).strip()
                m = re.search(r'\d+(?:\.\d+)?', ptxt)
                if m:
                    price = float(m.group())
            except Exception:
                price = None
            if price is None or price > MAX_PRICE:
                continue

            status = '未知'
            try:
                st = card.locator('.stock').first.inner_text(timeout=1000).strip()
                if st:
                    status = st
            except Exception:
                pass

            records.append({'card': card, 'name': name, 'price': price, 'status': status})

        # 第二遍：逐卡点击取购买链接
        for r in records:
            has_stock = '缺货' not in r['status']
            has_warranty = any(kw in r['name'] for kw in ['质保', '保修', '保障', '售后'])
            item_url = get_card_item_url(page, r['card'], r['name'])
            items.append({
                'name': r['name'][:100],
                'price': r['price'],
                'status': r['status'] or '未知',
                'has_stock': has_stock,
                'has_warranty': has_warranty,
                'shop': shop_id,
                'shop_url': url,
                'item_url': item_url or url,
            })
    except Exception:
        pass

    return items

def main():
    print("=" * 60)
    print("链动小铺 GPT Plus / Team 商品全站筛选脚本")
    print(f"筛选条件：GPT Plus 或 Team 相关 且 售价 <= {MAX_PRICE} 元 且 已上架有库存")
    print("=" * 60)

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        context = browser.new_context(
            user_agent='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
        )
        page = context.new_page()

        all_items = []
        shops_with_items = []

        total_shops = len(KNOWN_SHOPS)
        for idx, shop_id in enumerate(KNOWN_SHOPS, 1):
            print(f"\n[{idx}/{total_shops}] 搜索店铺: {shop_id}")
            items = parse_shop_items(page, shop_id)
            if items:
                all_items.extend(items)
                shops_with_items.append(shop_id)
                print(f"  -> 找到 {len(items)} 个 GPT Plus/Team 商品")
            else:
                print(f"  - 无 GPT Plus/Team 商品")

        # 输出结果
        print("\n" + "=" * 60)
        print("筛选结果")
        print("=" * 60)
        print(f"\n搜索了 {total_shops} 个店铺，其中 {len(shops_with_items)} 个店铺有 GPT Plus/Team 商品")
        print(f"有商品的店铺: {', '.join(shops_with_items)}")

        if all_items:
            # 去重（基于商品名称和价格）
            unique_items = []
            seen = set()
            for item in all_items:
                key = (item['name'], item['price'])
                if key not in seen:
                    seen.add(key)
                    unique_items.append(item)

            # 分类：有库存 vs 缺货
            in_stock = [i for i in unique_items if i['has_stock']]
            out_of_stock = [i for i in unique_items if not i['has_stock']]

            # 按价格排序
            in_stock.sort(key=lambda x: x['price'])
            out_of_stock.sort(key=lambda x: x['price'])

            print(f"\n[OK] 有库存商品（{len(in_stock)} 个）：\n")
            for i, item in enumerate(in_stock):
                print(f"{i+1}. {item['name']}")
                print(f"   价格: ¥{item['price']}")
                print(f"   库存: {item['status']}")
                print(f"   质保: {'有' if item['has_warranty'] else '无'}")
                print(f"   店铺: {item['shop']}")
                print(f"   购买链接: {item['item_url']}")
                print()

            print(f"\n[缺货] 缺货商品（{len(out_of_stock)} 个）：\n")
            for i, item in enumerate(out_of_stock):
                print(f"{i+1}. {item['name']}")
                print(f"   价格: ¥{item['price']}")
                print(f"   库存: {item['status']}")
                print(f"   质保: {'有' if item['has_warranty'] else '无'}")
                print(f"   店铺: {item['shop']}")
                print(f"   购买链接: {item['item_url']}")
                print()
        else:
            print("\n未找到符合条件的商品")

        print("=" * 60)
        print("脚本执行完成！")
        print("=" * 60)

        browser.close()

if __name__ == '__main__':
    main()
