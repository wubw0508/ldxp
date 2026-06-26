# -*- coding: utf-8 -*-
from playwright.sync_api import sync_playwright
import time

def main():
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=False)
        context = browser.new_context()
        page = context.new_page()
        
        # 1. 访问登录页面
        print("=" * 50)
        print("步骤1: 访问登录页面")
        print("=" * 50)
        page.goto('https://pay.ldxp.cn/merchant/login')
        page.wait_for_load_state('networkidle')
        
        # 自动输入账号密码
        page.locator('input[placeholder="请输入用户名"]').fill('yoyowu')
        page.locator('input[placeholder="请输入密码"]').fill('wubowen187')
        print("已自动输入账号和密码")
        print("请在浏览器中手动输入验证码...")
        
        # 等待用户输入验证码
        print("等待 30 秒让用户输入验证码...")
        time.sleep(30)
        
        # 自动点击"立即登录"按钮
        print("正在点击'立即登录'按钮...")
        login_button = page.locator('button:has-text("立即登录")').first
        if login_button and login_button.is_visible():
            login_button.click()
            print("已点击登录按钮")
            time.sleep(5)
        else:
            print("未找到'立即登录'按钮，请手动点击")
        
        # 等待登录成功（检测 URL 变化）
        print("\n等待登录中...")
        max_wait = 120  # 最多等待 2 分钟
        start_time = time.time()
        logged_in = False
        
        while time.time() - start_time < max_wait:
            current_url = page.url
            if 'login' not in current_url:
                logged_in = True
                break
            time.sleep(2)
        
        if not logged_in:
            print("登录超时，请重新运行脚本")
            browser.close()
            return
        
        print("\n" + "=" * 50)
        print("步骤2: 登录成功！")
        print("当前页面: {}".format(page.url))
        print("=" * 50)
        
        # 2. 访问货源广场页面
        print("\n" + "=" * 50)
        print("步骤3: 访问货源广场页面")
        print("=" * 50)
        page.goto('https://pay.ldxp.cn/merchant/my_parent/source_square')
        page.wait_for_load_state('networkidle')
        time.sleep(3)
        
        # 截图货源广场页面
        page.screenshot(path='/tmp/opencode/ldxp_source_square.png', full_page=True)
        print("货源广场页面截图已保存")
        
        # 3. 搜索"货源"
        print("\n" + "=" * 50)
        print("步骤4: 搜索'货源'")
        print("=" * 50)
        
        # 查找搜索框
        search_input = page.locator('input[placeholder="请输入商品名称"]').first
        if search_input and search_input.is_visible():
            search_input.fill('货源')
            search_input.press('Enter')
            time.sleep(3)
            
            # 截图搜索结果
            page.screenshot(path='/tmp/opencode/ldxp_search_result.png', full_page=True)
            print("搜索结果截图已保存")
            
            # 4. 分析搜索结果，查找 GPT 相关商品
            print("\n" + "=" * 50)
            print("步骤5: 分析搜索结果，查找 GPT 相关商品")
            print("=" * 50)
            
            # 获取所有商品卡片
            items = page.locator('a[href*="/item/"]').all()
            print("找到 {} 个商品链接".format(len(items)))
            
            gpt_items = []
            for item in items:
                try:
                    text = item.inner_text()
                    href = item.get_attribute('href')
                    # 检查是否包含 GPT 相关关键词
                    if any(keyword in text.lower() for keyword in ['gpt', 'chatgpt', 'ai', 'openai']):
                        gpt_items.append({'text': text, 'href': href})
                except:
                    continue
            
            if gpt_items:
                print("\n找到以下 GPT 相关商品：")
                for i, item in enumerate(gpt_items):
                    print("{}. {}".format(i+1, item['text'][:100]))
                    print("   链接: {}".format(item['href']))
            else:
                print("\n未找到明确的 GPT 相关商品")
                print("请查看截图手动查找")
        else:
            print("未找到搜索框")
        
        # 5. 访问示例链接
        print("\n" + "=" * 50)
        print("步骤6: 访问示例链接")
        print("=" * 50)
        print("访问: https://pay.ldxp.cn/item/jrqe9q")
        page.goto('https://pay.ldxp.cn/item/jrqe9q')
        page.wait_for_load_state('networkidle')
        time.sleep(2)
        
        # 截图商品详情页
        page.screenshot(path='/tmp/opencode/ldxp_item_detail.png', full_page=True)
        print("商品详情页截图已保存")
        
        print("\n" + "=" * 50)
        print("脚本执行完成！")
        print("=" * 50)
        print("\n生成的截图文件：")
        print("  1. /tmp/opencode/ldxp_captcha.png (验证码)")
        print("  2. /tmp/opencode/ldxp_source_square.png (货源广场)")
        print("  3. /tmp/opencode/ldxp_search_result.png (搜索结果)")
        print("  4. /tmp/opencode/ldxp_item_detail.png (商品详情)")
        
        # 保持浏览器打开
        print("\n浏览器将保持打开，按 Ctrl+C 关闭...")
        try:
            while True:
                time.sleep(1)
        except KeyboardInterrupt:
            browser.close()

if __name__ == '__main__':
    main()
