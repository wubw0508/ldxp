# -*- coding: utf-8 -*-
from playwright.sync_api import sync_playwright
import time

print("测试 JavaScript 点击登录...")
with sync_playwright() as p:
    browser = p.chromium.launch(headless=True)
    context = browser.new_context(
        user_agent='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
    )
    page = context.new_page()
    
    # 打开登录页面
    page.goto('https://pay.ldxp.cn/merchant/login')
    page.wait_for_load_state('networkidle')
    time.sleep(5)
    
    # 输入账号密码
    page.locator('input[placeholder="请输入用户名"]').fill('yoyowu')
    page.locator('input[placeholder="请输入密码"]').fill('wubowen187')
    time.sleep(1)
    
    # 使用 JavaScript 点击登录按钮
    print("使用 JavaScript 点击登录按钮...")
    page.evaluate('''
        const buttons = document.querySelectorAll('button');
        for (let btn of buttons) {
            if (btn.textContent.includes('立即登录')) {
                btn.click();
                break;
            }
        }
    ''')
    time.sleep(8)
    
    # 检查登录状态
    print("当前 URL: {}".format(page.url))
    if 'login' not in page.url:
        print("✓ 登录成功！")
    else:
        print("✗ 登录失败")
    
    browser.close()
