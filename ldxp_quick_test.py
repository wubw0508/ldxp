# -*- coding: utf-8 -*-
from playwright.sync_api import sync_playwright
import time

def main():
    print("=" * 60)
    print("快速测试脚本 - 检查登录页面")
    print("=" * 60)
    
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=False)
        context = browser.new_context()
        page = context.new_page()
        
        # 1. 访问登录页面
        print("\n[步骤1] 访问登录页面...")
        page.goto('https://pay.ldxp.cn/merchant/login')
        page.wait_for_load_state('networkidle')
        time.sleep(3)
        
        # 截图登录页面
        page.screenshot(path='/tmp/opencode/ldxp_login_page.png')
        print("✓ 登录页面截图已保存")
        
        # 输入账号密码
        page.locator('input[placeholder="请输入用户名"]').fill('yoyowu')
        page.locator('input[placeholder="请输入密码"]').fill('wubowen187')
        
        print("✓ 已自动输入账号和密码")
        
        # 截图验证码
        page.screenshot(path='/tmp/opencode/ldxp_captcha.png')
        print("✓ 验证码截图已保存")
        
        print("")
        print("=" * 60)
        print("请在浏览器中手动完成登录")
        print("验证码截图已保存到: /tmp/opencode/ldxp_captcha.png")
        print("=" * 60)
        
        # 等待用户手动登录（减少到30秒）
        print("\n等待 30 秒让用户完成登录操作...")
        time.sleep(30)
        
        # 检查登录状态
        current_url = page.url
        print("当前 URL: {}".format(current_url))
        
        if 'login' in current_url:
            print("⚠ 警告：可能未登录成功")
            print("请检查验证码截图，确保已正确输入验证码")
        else:
            print("✓ 登录成功！")
            
            # 访问货源广场
            print("\n[步骤2] 访问货源广场...")
            page.goto('https://pay.ldxp.cn/merchant/my_parent/source_square')
            page.wait_for_load_state('networkidle')
            time.sleep(3)
            
            # 截图货源广场
            page.screenshot(path='/tmp/opencode/ldxp_source_square.png')
            print("✓ 货源广场截图已保存")
            
            # 搜索GPT
            print("\n[步骤3] 搜索'GPT'...")
            search_input = page.locator('input[placeholder="请输入商品名称"]').first
            search_input.fill('GPT')
            search_input.press('Enter')
            time.sleep(3)
            
            # 截图搜索结果
            page.screenshot(path='/tmp/opencode/ldxp_search_result.png')
            print("✓ 搜索结果截图已保存")
            
            # 获取商品数量
            items = page.locator('a[href*="/item/"]').all()
            print("找到 {} 个商品".format(len(items)))
        
        print("\n" + "=" * 60)
        print("测试完成！")
        print("=" * 60)
        
        browser.close()

if __name__ == '__main__':
    main()