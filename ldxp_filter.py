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

def has_warranty(text):
    """检查是否包含质保关键词"""
    warranty_keywords = ['质保', '保修', '保障', '售后', '包换', '退款']
    for keyword in warranty_keywords:
        if keyword in text:
            return True
    return False

def is_item_valid(page, url):
    """检查商品是否状态正常且已上架"""
    try:
        page.goto(url, timeout=30000)
        page.wait_for_load_state('networkidle', timeout=30000)
        time.sleep(2)
        
        content = page.content()
        
        # 使用精确检查方法：检查是否有购买按钮和价格
        has_buy_button = False
        has_price = False
        
        # 检查购买按钮
        buy_button_selectors = [
            'button:has-text("立即购买")',
            'button:has-text("购买")',
            'button:has-text("加入购物车")'
        ]
        
        for selector in buy_button_selectors:
            try:
                element = page.locator(selector).first
                if element.is_visible():
                    has_buy_button = True
                    break
            except:
                pass
        
        # 检查价格
        price_patterns = [r'[¥￥]\s*(\d+\.?\d*)', r'(\d+\.?\d*)\s*元']
        for pattern in price_patterns:
            matches = re.findall(pattern, content)
            if matches:
                has_price = True
                break
        
        # 如果没有购买按钮或价格，返回False
        if not has_buy_button or not has_price:
            return False
        
        return True
    except:
        return False

def main():
    print("=" * 60)
    print("链动小铺 GPT 商品筛选脚本")
    print("条件：价格 < 30元 且 有质保 且 状态正常已上架")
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
        
        page.locator('input[placeholder="请输入用户名"]').fill('yoyowu')
        page.locator('input[placeholder="请输入密码"]').fill('wubowen187')
        
        page.screenshot(path='/tmp/opencode/ldxp_login_debug.png')
        
        print("✓ 已自动输入账号和密码")
        
        # 尝试自动点击登录按钮
        try:
            login_btn = page.locator('button:has-text("立即登录")').first
            login_btn.click()
            print("✓ 已自动点击登录按钮")
        except:
            print("⚠ 无法自动点击登录按钮，请手动点击")
        
        print("")
        print("=" * 60)
        print("请在浏览器中手动完成登录")
        print("等待 120 秒让用户完成登录操作...")
        print("=" * 60)
        
        # 等待用户手动登录
        time.sleep(120)
        
        page.screenshot(path='/tmp/opencode/ldxp_after_login.png')
        
        # 检查登录状态
        current_url = page.url
        print("当前 URL: {}".format(current_url))
        if 'login' in current_url:
            print("⚠ 警告：可能未登录成功，尝试继续...")
        else:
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
        
        # 4. 获取所有商品
        print("\n[步骤4] 获取商品...")
        items = page.locator('a[href*="/item/"]').all()
        print("找到 {} 个商品".format(len(items)))
        
        # 5. 筛选符合条件的商品
        print("\n[步骤5] 筛选商品...")
        print("条件：价格 < 30元 且 有质保 且 状态正常已上架")
        print("-" * 60)
        
        qualified_items = []
        
        for i, item in enumerate(items):
            try:
                text = item.inner_text().strip()
                href = item.get_attribute('href')
                
                # 检查是否有质保
                if not has_warranty(text):
                    continue
                
                # 检查商品状态是否正常且已上架
                if not is_item_valid(page, href):
                    print("✗ 跳过（状态异常或未上架）: {}".format(text[:50]))
                    continue
                
                # 获取价格
                price = get_item_price(page, href)
                
                if price is not None and price < 30:
                    qualified_items.append({
                        'name': text[:80],
                        'url': href,
                        'price': price
                    })
                    print("✓ ¥{:.2f} - {}".format(price, text[:60]))
                    print("  链接: {}".format(href))
                
            except Exception as e:
                continue
        
        # 6. 输出结果
        print("\n" + "=" * 60)
        print("筛选结果")
        print("=" * 60)
        
        if qualified_items:
            # 按价格排序
            qualified_items.sort(key=lambda x: x['price'])
            
            print("\n找到 {} 个符合条件的商品：\n".format(len(qualified_items)))
            
            for i, item in enumerate(qualified_items):
                print("{}. {}".format(i+1, item['name']))
                print("   价格: ¥{:.2f}".format(item['price']))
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
