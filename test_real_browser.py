# -*- coding: utf-8 -*-
from playwright.sync_api import sync_playwright
import time

print("测试真实浏览器配置...")
with sync_playwright() as p:
    browser = p.chromium.launch(
        headless=True,
        args=[
            '--disable-blink-features=AutomationControlled',
            '--disable-infobars',
            '--no-sandbox',
            '--disable-dev-shm-usage'
        ]
    )
    
    context = browser.new_context(
        viewport={'width': 1920, 'height': 1080},
        user_agent='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
        locale='zh-CN',
        timezone_id='Asia/Shanghai'
    )
    
    page = context.new_page()
    
    # 移除自动化标记
    page.add_init_script("""
        Object.defineProperty(navigator, 'webdriver', {get: () => undefined});
    """)
    
    # 打开登录页面
    page.goto('https://pay.ldxp.cn/merchant/login')
    page.wait_for_load_state('networkidle')
    time.sleep(5)
    
    # 输入账号密码
    page.locator('input[placeholder="请输入用户名"]').fill('yoyowu')
    page.locator('input[placeholder="请输入密码"]').fill('wubowen187')
    time.sleep(1)
    
    # 点击登录按钮
    print("点击登录按钮...")
    page.locator('button:has-text("立即登录")').click(force=True)
    time.sleep(8)
    
    # 检查登录状态
    print("当前 URL: {}".format(page.url))
    if 'login' not in page.url:
        print("✓ 登录成功！")
    else:
        print("✗ 登录失败")
    
    browser.close()
