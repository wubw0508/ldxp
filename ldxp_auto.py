# -*- coding: utf-8 -*-
from playwright.sync_api import sync_playwright
import time

def main():
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=False)
        context = browser.new_context()
        page = context.new_page()
        
        print("正在访问登录页面...")
        page.goto('https://pay.ldxp.cn/merchant/login')
        page.wait_for_load_state('networkidle')
        
        page.screenshot(path='/tmp/opencode/ldxp_login.png', full_page=True)
        print("登录页面截图已保存")
        
        print("\n查找登录表单元素...")
        inputs = page.locator('input').all()
        for i, inp in enumerate(inputs):
            input_type = inp.get_attribute('type') or ''
            input_name = inp.get_attribute('name') or ''
            input_placeholder = inp.get_attribute('placeholder') or ''
            print("Input {}: type={}, name={}, placeholder={}".format(i, input_type, input_name, input_placeholder))
        
        buttons = page.locator('button').all()
        for i, btn in enumerate(buttons):
            btn_text = btn.inner_text()
            print("Button {}: {}".format(i, btn_text))
        
        browser.close()

if __name__ == '__main__':
    main()
