# -*- coding: utf-8 -*-
from playwright.sync_api import sync_playwright
import time
import re

def check_item_status(page, url):
    """检查商品状态是否正常且已上架"""
    try:
        page.goto(url, timeout=30000)
        page.wait_for_load_state('networkidle', timeout=30000)
        time.sleep(2)
        
        content = page.content()
        
        has_buy_button = False
        has_price = False
        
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
        
        price_patterns = [r'[¥￥]\s*(\d+\.?\d*)', r'(\d+\.?\d*)\s*元']
        for pattern in price_patterns:
            matches = re.findall(pattern, content)
            if matches:
                has_price = True
                break
        
        if has_buy_button and has_price:
            return True, '正常'
        else:
            return False, '异常'
    except Exception as e:
        return False, '错误'

def main():
    print("=" * 60)
    print("链动小铺 GPT 商品筛选脚本（组合条件）")
    print("条件1: 价格 <= 30元 且 有质保")
    print("条件2: 价格 <= 5元 且 无质保")
    print("附加: 商品已上架且有库存")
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
        
        print("✓ 已自动输入账号和密码")
        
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
        
        time.sleep(120)
        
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
        print("-" * 60)
        
        warranty_keywords = ['质保', '保修', '保障', '售后']
        
        qualified_items = []
        
        for i, item in enumerate(items):
            try:
                text = item.inner_text().strip()
                href = item.get_attribute('href')
                
                has_warranty = any(keyword in text for keyword in warranty_keywords)
                
                # 获取商品页面内容
                page.goto(href, timeout=30000)
                page.wait_for_load_state('networkidle', timeout=30000)
                time.sleep(1)
                
                content = page.content()
                
                # 检查商品状态
                has_buy_button = False
                has_price = False
                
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
                
                price_patterns = [r'[¥￥]\s*(\d+\.?\d*)', r'(\d+\.?\d*)\s*元']
                for pattern in price_patterns:
                    matches = re.findall(pattern, content)
                    if matches:
                        has_price = True
                        break
                
                if not has_buy_button or not has_price:
                    print("✗ 跳过（状态异常）: {}".format(text[:50]))
                    continue
                
                # 获取价格
                price = None
                for pattern in price_patterns:
                    matches = re.findall(pattern, content)
                    if matches:
                        price = float(matches[0])
                        break
                
                if price is None:
                    print("✗ 跳过（无法获取价格）: {}".format(text[:50]))
                    continue
                
                # 应用筛选条件
                condition_met = False
                condition_desc = ""
                
                if has_warranty and price <= 30:
                    condition_met = True
                    condition_desc = "有质保，价格<=30元"
                elif not has_warranty and price <= 5:
                    condition_met = True
                    condition_desc = "无质保，价格<=5元"
                
                if condition_met:
                    qualified_items.append({
                        'name': text[:80],
                        'url': href,
                        'price': price,
                        'has_warranty': has_warranty,
                        'condition': condition_desc
                    })
                    print("✓ ¥{:.2f} - {}".format(price, text[:60]))
                    print("  条件: {}".format(condition_desc))
                    print("  链接: {}".format(href))
                
            except Exception as e:
                continue
        
        # 6. 输出结果
        print("\n" + "=" * 60)
        print("筛选结果")
        print("=" * 60)
        
        if qualified_items:
            qualified_items.sort(key=lambda x: x['price'])
            
            print("\n找到 {} 个符合条件的商品：\n".format(len(qualified_items)))
            
            for i, item in enumerate(qualified_items):
                print("{}. {}".format(i+1, item['name']))
                print("   价格: ¥{:.2f}".format(item['price']))
                print("   质保: {}".format("有" if item['has_warranty'] else "无"))
                print("   条件: {}".format(item['condition']))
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
