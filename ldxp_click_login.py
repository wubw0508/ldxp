# -*- coding: utf-8 -*-
from playwright.sync_api import sync_playwright
import time

def main():
    print("=" * 60)
    print("自动点击登录按钮脚本")
    print("=" * 60)
    
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=False)
        context = browser.new_context()
        page = context.new_page()
        
        # 打开登录页面
        print("\n[步骤1] 打开登录页面...")
        page.goto('https://pay.ldxp.cn/merchant/login')
        page.wait_for_load_state('networkidle')
        time.sleep(3)
        
        # 自动输入账号密码
        page.locator('input[placeholder="请输入用户名"]').fill('yoyowu')
        page.locator('input[placeholder="请输入密码"]').fill('wubowen187')
        
        print("✓ 已自动输入账号和密码")
        print("")
        print("=" * 60)
        print("请在浏览器中输入验证码")
        print("输入完成后，脚本将自动点击'立即登录'按钮")
        print("=" * 60)
        
        # 等待验证码输入（给用户 30 秒时间）
        print("\n等待 30 秒让您输入验证码...")
        time.sleep(30)
        
        # 自动点击"立即登录"按钮
        print("\n正在点击'立即登录'按钮...")
        try:
            login_btn = page.locator('button:has-text("立即登录")').first
            if login_btn and login_btn.is_visible():
                login_btn.click()
                print("✓ 已点击登录按钮")
                time.sleep(5)
            else:
                print("✗ 未找到登录按钮")
        except Exception as e:
            print("✗ 点击按钮失败: {}".format(str(e)))
        
        # 检查登录状态
        current_url = page.url
        print("\n当前 URL: {}".format(current_url))
        
        if 'login' in current_url:
            print("✗ 登录失败")
        else:
            print("✓ 登录成功！")
        
        print("\n脚本执行完成！")
        print("按 Ctrl+C 关闭...")
        try:
            while True:
                time.sleep(1)
        except KeyboardInterrupt:
            browser.close()

if __name__ == '__main__':
    main()
