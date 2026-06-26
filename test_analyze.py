# -*- coding: utf-8 -*-
from playwright.sync_api import sync_playwright
import time

print("分析页面结构...")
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
    
    # 获取页面内容
    content = page.content()
    print("页面内容长度: {}".format(len(content)))
    
    # 查找所有按钮
    buttons = page.locator('button').all()
    print("\n找到 {} 个按钮：".format(len(buttons)))
    for i, btn in enumerate(buttons):
        try:
            text = btn.inner_text().strip()
            print("  按钮 {}: {}".format(i, text))
        except:
            pass
    
    # 查找所有输入框
    inputs = page.locator('input').all()
    print("\n找到 {} 个输入框：".format(len(inputs)))
    for i, inp in enumerate(inputs):
        try:
            placeholder = inp.get_attribute('placeholder') or ''
            print("  输入框 {}: {}".format(i, placeholder))
        except:
            pass
    
    # 输入账号密码
    page.locator('input[placeholder="请输入用户名"]').fill('yoyowu')
    page.locator('input[placeholder="请输入密码"]').fill('wubowen187')
    
    # 点击登录按钮
    print("\n点击登录按钮...")
    login_btn = page.locator('button:has-text("立即登录")')
    print("找到登录按钮: {}".format(login_btn.is_visible()))
    login_btn.click()
    
    # 等待更长时间
    time.sleep(10)
    
    # 检查登录状态
    print("当前 URL: {}".format(page.url))
    if 'login' not in page.url:
        print("✓ 登录成功！")
    else:
        print("✗ 登录失败")
    
    browser.close()
