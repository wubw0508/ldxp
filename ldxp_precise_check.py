# -*- coding: utf-8 -*-
from playwright.sync_api import sync_playwright
import time
import re

def main():
    print("=" * 60)
    print("精确状态检查测试")
    print("=" * 60)
    
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=False)
        context = browser.new_context()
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
        print("等待 60 秒让用户完成登录操作...")
        print("=" * 60)
        
        time.sleep(60)
        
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
        
        # 4. 获取第一个商品
        print("\n[步骤4] 获取第一个商品...")
        items = page.locator('a[href*="/item/"]').all()
        print("找到 {} 个商品".format(len(items)))
        
        if items:
            first_item = items[0]
            text = first_item.inner_text().strip()
            href = first_item.get_attribute('href')
            
            print("第一个商品: {}".format(text[:50]))
            print("链接: {}".format(href))
            
            # 5. 精确检查商品状态
            print("\n[步骤5] 精确检查商品状态...")
            page.goto(href, timeout=30000)
            page.wait_for_load_state('networkidle', timeout=30000)
            time.sleep(2)
            
            # 获取页面标题和关键区域
            title = page.title()
            print("页面标题: {}".format(title))
            
            # 检查是否有"已下架"或"已售罄"的提示
            # 这些通常是页面上的明确提示
            off_shelf_selectors = [
                'text=已下架',
                'text=已售罄',
                'text=暂无库存',
                'text=已结束',
                'text=已过期',
                '.off-shelf',
                '.sold-out',
                '.out-of-stock'
            ]
            
            print("\n检查异常状态标识...")
            found_abnormal = False
            for selector in off_shelf_selectors:
                try:
                    element = page.locator(selector).first
                    if element.is_visible():
                        print("✗ 发现异常状态: {}".format(selector))
                        found_abnormal = True
                except:
                    pass
            
            if not found_abnormal:
                print("✓ 未发现异常状态标识")
            
            # 检查是否有购买按钮（正常状态的标志）
            print("\n检查购买按钮...")
            buy_button_selectors = [
                'button:has-text("立即购买")',
                'button:has-text("购买")',
                'button:has-text("加入购物车")',
                '.buy-btn',
                '.purchase-btn'
            ]
            
            found_buy_button = False
            for selector in buy_button_selectors:
                try:
                    element = page.locator(selector).first
                    if element.is_visible():
                        print("✓ 发现购买按钮: {}".format(selector))
                        found_buy_button = True
                        break
                except:
                    pass
            
            if not found_buy_button:
                print("⚠ 未发现购买按钮")
            
            # 检查价格是否显示
            print("\n检查价格显示...")
            price_selectors = [
                '.price',
                '.nowPrice',
                '[class*="price"]',
                'text=/¥\d+/'
            ]
            
            found_price = False
            for selector in price_selectors:
                try:
                    element = page.locator(selector).first
                    if element.is_visible():
                        price_text = element.inner_text()
                        print("✓ 发现价格: {}".format(price_text))
                        found_price = True
                        break
                except:
                    pass
            
            if not found_price:
                print("⚠ 未发现价格显示")
            
            # 最终判断
            print("\n" + "=" * 60)
            print("状态判断结果")
            print("=" * 60)
            
            if found_abnormal:
                print("✗ 商品状态异常（有下架/售罄标识）")
                print("  建议: 跳过此商品")
            elif found_buy_button and found_price:
                print("✓ 商品状态正常（有购买按钮和价格）")
                print("  建议: 保留此商品")
            else:
                print("⚠ 商品状态不明")
                print("  建议: 保守策略，跳过此商品")
        else:
            print("未找到商品")
        
        print("\n" + "=" * 60)
        print("测试完成！")
        print("=" * 60)
        
        browser.close()

if __name__ == '__main__':
    main()