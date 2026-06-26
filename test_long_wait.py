# -*- coding: utf-8 -*-
from playwright.sync_api import sync_playwright
import time

print("测试长等待时间...")
with sync_playwright() as p:
    browser = p.chromium.launch(headless=True)
    context = browser.new_context(
        user_agent='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
    )
    page = context.new_page()
    
    # 打开登录页面
    page.goto('https://pay.ldxp.cn/merchant/login')
    page.wait_for_load_state('networkidle')
    time.sleep(10)  # 增加等待时间
    
    # 输入账号密码
    page.locator('input[placeholder="请输入用户名"]').fill('yoyowu')
    page.locator('input[placeholder="请输入密码"]').fill('wubowen187')
    time.sleep(2)
    
    # 点击登录按钮
    print("点击登录按钮...")
    page.locator('button:has-text("立即登录")').click()
    time.sleep(15)  # 增加等待时间
    
    # 检查登录状态
    print("当前 URL: {}".format(page.url))
    if 'login' not in page.url:
        print("✓ 登录成功！")
    else:
        print("✗ 登录失败")
    
    browser.close()
