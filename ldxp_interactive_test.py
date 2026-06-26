# -*- coding: utf-8 -*-
from playwright.sync_api import sync_playwright
import time

def main():
    print("=" * 60)
    print("交互式登录测试")
    print("=" * 60)
    
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=False)
        context = browser.new_context()
        page = context.new_page()
        
        # 访问登录页面
        print("\n[步骤1] 访问登录页面...")
        page.goto('https://pay.ldxp.cn/merchant/login')
        page.wait_for_load_state('networkidle')
        time.sleep(3)
        
        # 输入账号密码
        page.locator('input[placeholder="请输入用户名"]').fill('yoyowu')
        page.locator('input[placeholder="请输入密码"]').fill('wubowen187')
        
        # 截图验证码
        page.screenshot(path='/tmp/opencode/ldxp_captcha_interactive.png')
        print("✓ 验证码截图已保存到: /tmp/opencode/ldxp_captcha_interactive.png")
        
        print("")
        print("=" * 60)
        print("请在浏览器中手动完成以下操作：")
        print("1. 查看验证码截图")
        print("2. 在浏览器中输入验证码")
        print("3. 点击'立即登录'按钮")
        print("=" * 60)
        
        # 等待用户手动登录
        print("\n等待 90 秒让用户完成登录操作...")
        time.sleep(90)
        
        # 检查登录状态
        current_url = page.url
        print("当前 URL: {}".format(current_url))
        
        if 'login' in current_url:
            print("✗ 登录失败")
            print("请确保已正确输入验证码并点击登录按钮")
        else:
            print("✓ 登录成功！")
            
            # 访问货源广场
            print("\n[步骤2] 访问货源广场...")
            page.goto('https://pay.ldxp.cn/merchant/my_parent/source_square')
            page.wait_for_load_state('networkidle')
            time.sleep(3)
            
            # 搜索GPT
            print("\n[步骤3] 搜索'GPT'...")
            search_input = page.locator('input[placeholder="请输入商品名称"]').first
            search_input.fill('GPT')
            search_input.press('Enter')
            time.sleep(3)
            
            # 获取商品数量
            items = page.locator('a[href*="/item/"]').all()
            print("找到 {} 个商品".format(len(items)))
            
            if items:
                # 检查第一个商品状态
                print("\n[步骤4] 检查第一个商品状态...")
                first_item = items[0]
                text = first_item.inner_text().strip()
                href = first_item.get_attribute('href')
                
                print("商品: {}".format(text[:50]))
                print("链接: {}".format(href))
                
                # 访问商品页面
                page.goto(href, timeout=30000)
                page.wait_for_load_state('networkidle', timeout=30000)
                time.sleep(2)
                
                # 检查购买按钮
                has_buy_button = False
                buy_button_selectors = [
                    'button:has-text("立即购买")',
                    'button:has-text("购买")',
                    'button:has-text("加入购物车")'
                ]
                
                for selector in buy_button_selectors:
                    try:
                        element = page.locator(selector).first
                        if element.is_visible():
                            print("✓ 发现购买按钮")
                            has_buy_button = True
                            break
                    except:
                        pass
                
                if not has_buy_button:
                    print("⚠ 未发现购买按钮")
                
                # 检查价格
                import re
                content = page.content()
                price_patterns = [r'[¥￥]\s*(\d+\.?\d*)', r'(\d+\.?\d*)\s*元']
                has_price = False
                
                for pattern in price_patterns:
                    matches = re.findall(pattern, content)
                    if matches:
                        print("✓ 发现价格: {}".format(matches[0]))
                        has_price = True
                        break
                
                if not has_price:
                    print("⚠ 未发现价格显示")
                
                # 最终判断
                print("\n" + "=" * 60)
                print("状态判断结果")
                print("=" * 60)
                
                if has_buy_button and has_price:
                    print("✓ 商品状态正常（有购买按钮和价格）")
                else:
                    print("✗ 商品状态异常")
        
        print("\n" + "=" * 60)
        print("测试完成！")
        print("=" * 60)
        
        browser.close()

if __name__ == '__main__':
    main()