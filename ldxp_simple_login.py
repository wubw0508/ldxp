# -*- coding: utf-8 -*-
from playwright.sync_api import sync_playwright
import time
import re

def get_item_price(page, url):
    """获取商品价格"""
    try:
        page.goto(url, timeout=30000)
        page.wait_for_load_state('networkidle', timeout=30000)
        time.sleep(2)
        
        content = page.content()
        price_patterns = [r'[¥￥]\s*(\d+\.?\d*)', r'(\d+\.?\d*)\s*元']
        
        for pattern in price_patterns:
            matches = re.findall(pattern, content)
            if matches:
                return float(matches[0])
        
        return None
    except:
        return None

def main():
    print("=" * 60)
    print("链动小铺 GPT 商品价格分析脚本")
    print("=" * 60)
    
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        context = browser.new_context(
            user_agent='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
        )
        page = context.new_page()
        
        # 1. 登录
        print("\n[步骤1] 登录...")
        page.goto('https://pay.ldxp.cn/merchant/login')
        page.wait_for_load_state('networkidle')
        time.sleep(3)
        
        # 输入账号密码
        page.locator('input[placeholder="请输入用户名"]').fill('yoyowu')
        page.locator('input[placeholder="请输入密码"]').fill('wubowen187')
        
        # 截图登录前
        page.screenshot(path='/tmp/opencode/ldxp_before_click.png')
        print("登录前截图已保存")
        
        # 立即点击登录按钮
        print("正在点击登录按钮...")
        login_btn = page.locator('button:has-text("立即登录")').first
        if login_btn:
            login_btn.click()
            print("已点击登录按钮")
        else:
            print("未找到登录按钮")
        
        time.sleep(5)
        
        # 截图登录后
        page.screenshot(path='/tmp/opencode/ldxp_after_click.png')
        print("登录后截图已保存")
        
        # 检查登录状态
        current_url = page.url
        print("当前 URL: {}".format(current_url))
        if 'login' in current_url:
            print("✗ 登录失败")
            browser.close()
            return
        print("✓ 登录成功！")
        
        # 2. 访问货源广场
        print("\n[步骤2] 访问货源广场...")
        page.goto('https://pay.ldxp.cn/merchant/my_parent/source_square')
        page.wait_for_load_state('networkidle')
        time.sleep(3)
        
        # 3. 搜索"GPT"
        print("\n[步骤3] 搜索'GPT'...")
        search_input = page.locator('input[placeholder="请输入商品名称"]').first
        search_input.fill('GPT')
        search_input.press('Enter')
        time.sleep(3)
        
        # 4. 获取商品
        print("\n[步骤4] 获取商品...")
        items = page.locator('a[href*="/item/"]').all()
        print("找到 {} 个商品".format(len(items)))
        
        # 5. 获取价格
        print("\n[步骤5] 获取价格...")
        print("-" * 60)
        
        item_list = []
        for i, item in enumerate(items[:10]):
            try:
                text = item.inner_text().strip()
                href = item.get_attribute('href')
                price = get_item_price(page, href)
                
                item_list.append({'name': text[:60], 'url': href, 'price': price})
                
                if price:
                    print("{}. ¥{:.2f} - {}".format(i+1, price, text[:50]))
                else:
                    print("{}. 价格未找到 - {}".format(i+1, text[:50]))
            except:
                continue
        
        # 6. 找最便宜的
        print("\n" + "=" * 60)
        print("最便宜的 GPT 商品")
        print("=" * 60)
        
        priced_items = [item for item in item_list if item['price'] is not None]
        
        if priced_items:
            priced_items.sort(key=lambda x: x['price'])
            cheapest = priced_items[0]
            
            print("\n★ 最便宜的商品：")
            print("  名称: {}".format(cheapest['name']))
            print("  价格: ¥{:.2f}".format(cheapest['price']))
            print("  链接: {}".format(cheapest['url']))
            
            print("\n所有商品价格排序：")
            for i, item in enumerate(priced_items):
                print("{}. ¥{:.2f} - {}".format(i+1, item['price'], item['name'][:50]))
        else:
            print("未找到价格信息")
        
        print("\n" + "=" * 60)
        print("脚本执行完成！")
        print("=" * 60)
        
        browser.close()

if __name__ == '__main__':
    main()
