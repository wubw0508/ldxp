# -*- coding: utf-8 -*-
"""
链动小铺 GPT 商品搜索脚本（支持Cookie复用）
首次运行需要手动登录，之后可以复用Cookie
"""
from playwright.sync_api import sync_playwright
import time
import json
import os
import re

COOKIE_FILE = '/tmp/opencode/ldxp_cookies.json'

def save_cookies(context):
    """保存Cookies到文件"""
    cookies = context.cookies()
    os.makedirs(os.path.dirname(COOKIE_FILE), exist_ok=True)
    with open(COOKIE_FILE, 'w') as f:
        json.dump(cookies, f)
    print("✓ Cookies已保存到: {}".format(COOKIE_FILE))

def load_cookies(context):
    """从文件加载Cookies"""
    if os.path.exists(COOKIE_FILE):
        with open(COOKIE_FILE, 'r') as f:
            cookies = json.load(f)
        context.add_cookies(cookies)
        print("✓ 已加载保存的Cookies")
        return True
    return False

def check_login(page):
    """检查是否已登录"""
    page.goto('https://pay.ldxp.cn/merchant/my_parent/source_square', timeout=30000)
    page.wait_for_load_state('networkidle', timeout=30000)
    time.sleep(2)
    return 'login' not in page.url

def login(page, context):
    """执行登录流程"""
    print("\n[登录] 打开登录页面...")
    page.goto('https://pay.ldxp.cn/merchant/login', timeout=60000)
    page.wait_for_load_state('networkidle', timeout=60000)
    time.sleep(3)
    
    # 自动输入账号密码
    try:
        page.locator('input[placeholder="请输入用户名"]').fill('yoyowu')
        page.locator('input[placeholder="请输入密码"]').fill('wubowen187')
        print("✓ 已自动输入账号和密码")
    except Exception as e:
        print("⚠ 输入账号密码失败: {}".format(str(e)))
    
    print("\n" + "=" * 60)
    print("请在浏览器中手动完成登录：")
    print("  1. 输入验证码")
    print("  2. 点击'立即登录'按钮")
    print("=" * 60)
    
    # 等待登录成功
    max_wait = 180
    start_time = time.time()
    
    while time.time() - start_time < max_wait:
        current_url = page.url
        if 'login' not in current_url:
            print("✓ 登录成功！")
            save_cookies(context)
            return True
        time.sleep(2)
    
    print("⚠ 登录超时")
    return False

def search_gpt_items(page):
    """搜索GPT商品并筛选"""
    print("\n[搜索] 访问货源广场...")
    page.goto('https://pay.ldxp.cn/merchant/my_parent/source_square', timeout=30000)
    page.wait_for_load_state('networkidle', timeout=30000)
    time.sleep(3)
    
    # 搜索GPT
    print("[搜索] 搜索'GPT'...")
    search_input = page.locator('input[placeholder="请输入商品名称"]').first
    if search_input and search_input.is_visible():
        search_input.fill('GPT')
        search_input.press('Enter')
        time.sleep(3)
        print("✓ 搜索完成")
    else:
        print("⚠ 未找到搜索框")
        return []
    
    # 获取商品列表
    print("\n[筛选] 获取商品列表...")
    items = page.locator('a[href*="/item/"]').all()
    print("找到 {} 个商品链接".format(len(items)))
    
    # 筛选商品
    print("\n[筛选] 检查商品状态和价格...")
    print("-" * 60)
    
    warranty_keywords = ['质保', '保修', '保障', '售后']
    qualified_items = []
    
    for i, item in enumerate(items):
        try:
            text = item.inner_text().strip()
            href = item.get_attribute('href')
            
            if not href or '/item/' not in href:
                continue
            
            # 检查是否有质保关键词
            has_warranty = any(keyword in text for keyword in warranty_keywords)
            
            # 访问商品页面获取详情
            try:
                page.goto(href, timeout=20000)
                page.wait_for_load_state('networkidle', timeout=20000)
                time.sleep(1)
            except:
                continue
            
            content = page.content()
            
            # 检查购买按钮
            has_buy_button = False
            buy_selectors = [
                'button:has-text("立即购买")',
                'button:has-text("购买")',
                'button:has-text("加入购物车")'
            ]
            for selector in buy_selectors:
                try:
                    if page.locator(selector).first.is_visible():
                        has_buy_button = True
                        break
                except:
                    pass
            
            # 检查价格
            price = None
            price_patterns = [r'[¥￥]\s*(\d+\.?\d*)', r'(\d+\.?\d*)\s*元']
            for pattern in price_patterns:
                matches = re.findall(pattern, content)
                if matches:
                    price = float(matches[0])
                    break
            
            # 判断状态
            if not has_buy_button or price is None:
                print("✗ 跳过（状态异常）: {}".format(text[:50]))
                continue
            
            # 应用筛选条件：价格 <= 30元
            if price <= 30:
                # 检查是否是GPT/Team相关
                text_lower = text.lower()
                is_gpt = any(kw in text_lower for kw in ['gpt', 'chatgpt', 'team', 'openai', 'ai账号'])
                
                if is_gpt:
                    qualified_items.append({
                        'name': text[:80],
                        'url': href,
                        'price': price,
                        'has_warranty': has_warranty
                    })
                    print("✓ ¥{:.2f} - {}".format(price, text[:60]))
                    print("  质保: {} | 链接: {}".format("有" if has_warranty else "无", href))
            
        except Exception as e:
            continue
    
    return qualified_items

def main():
    print("=" * 60)
    print("链动小铺 GPT 商品搜索脚本（支持Cookie复用）")
    print("筛选条件: GPT/Team相关 且 价格<=30元 且 已上架有库存")
    print("=" * 60)
    
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        context = browser.new_context(
            user_agent='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
        )
        page = context.new_page()
        
        # 尝试加载Cookie
        has_cookies = load_cookies(context)
        
        # 检查登录状态
        if has_cookies:
            print("\n[检查] 验证登录状态...")
            if check_login(page):
                print("✓ Cookie有效，已登录")
            else:
                print("⚠ Cookie已过期，需要重新登录")
                if not login(page, context):
                    browser.close()
                    return
        else:
            print("\n[首次] 需要登录...")
            if not login(page, context):
                browser.close()
                return
        
        # 搜索GPT商品
        results = search_gpt_items(page)
        
        # 输出结果
        print("\n" + "=" * 60)
        print("搜索结果")
        print("=" * 60)
        
        if results:
            results.sort(key=lambda x: x['price'])
            
            print("\n找到 {} 个符合条件的商品：\n".format(len(results)))
            
            for i, item in enumerate(results):
                print("{}. {}".format(i+1, item['name']))
                print("   价格: ¥{:.2f}".format(item['price']))
                print("   质保: {}".format("有" if item['has_warranty'] else "无"))
                print("   链接: {}".format(item['url']))
                print()
        else:
            print("\n未找到符合条件的商品")
        
        print("=" * 60)
        print("脚本执行完成！")
        print("=" * 60)
        
        browser.close()

if __name__ == '__main__':
    main()
