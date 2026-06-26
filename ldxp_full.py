# -*- coding: utf-8 -*-
from playwright.sync_api import sync_playwright
import time
import re

def main():
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=False)
        context = browser.new_context()
        page = context.new_page()
        
        # 1. 访问登录页面
        print("[1/5] 正在访问登录页面...")
        page.goto('https://pay.ldxp.cn/merchant/login')
        page.wait_for_load_state('networkidle')
        
        # 2. 输入账号密码
        print("[2/5] 输入账号密码...")
        page.locator('input[placeholder="请输入用户名"]').fill('yoyowu')
        page.locator('input[placeholder="请输入密码"]').fill('wubowen187')
        
        # 3. 等待用户手动输入验证码
        print("[3/5] 请在浏览器中手动输入验证码，然后点击'立即登录'按钮...")
        print("      登录完成后，请在终端按回车键继续...")
        input()  # 等待用户按回车
        
        # 4. 访问货源广场页面
        print("[4/5] 正在访问货源广场页面...")
        page.goto('https://pay.ldxp.cn/merchant/my_parent/source_square')
        page.wait_for_load_state('networkidle')
        time.sleep(2)
        
        # 截图查看货源广场页面
        page.screenshot(path='/tmp/opencode/ldxp_source_square.png', full_page=True)
        print("      货源广场页面截图已保存")
        
        # 5. 搜索"货源"
        print("[5/5] 搜索'货源'...")
        # 查找搜索框
        search_input = page.locator('input[placeholder*="搜索"]').first
        if search_input:
            search_input.fill('货源')
            # 按回车或点击搜索按钮
            search_input.press('Enter')
            time.sleep(3)
            
            # 截图查看搜索结果
            page.screenshot(path='/tmp/opencode/ldxp_search_result.png', full_page=True)
            print("      搜索结果截图已保存")
            
            # 分析搜索结果，查找 GPT 相关商品
            print("\n正在分析搜索结果，查找 GPT 相关商品...")
            
            # 获取所有商品链接
            items = page.locator('a[href*="/item/"]').all()
            gpt_items = []
            
            for item in items:
                try:
                    text = item.inner_text()
                    href = item.get_attribute('href')
                    if 'gpt' in text.lower() or 'gpt' in href.lower():
                        gpt_items.append({'text': text, 'href': href})
                except:
                    continue
            
            if gpt_items:
                print("\n找到以下 GPT 相关商品：")
                for i, item in enumerate(gpt_items):
                    print("{}. {} - {}".format(i+1, item['text'][:50], item['href']))
            else:
                print("\n未找到 GPT 相关商品，请查看截图 /tmp/opencode/ldxp_search_result.png")
        else:
            print("未找到搜索框，请查看截图手动操作")
        
        print("\n脚本执行完成！")
        print("请查看以下截图文件：")
        print("  - /tmp/opencode/ldxp_source_square.png (货源广场页面)")
        print("  - /tmp/opencode/ldxp_search_result.png (搜索结果页面)")
        
        # 保持浏览器打开，让用户查看
        print("\n按回车键关闭浏览器...")
        input()
        browser.close()

if __name__ == '__main__':
    main()
