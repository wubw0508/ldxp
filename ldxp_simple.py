# -*- coding: utf-8 -*-
from playwright.sync_api import sync_playwright
import time

def main():
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=False)
        context = browser.new_context()
        page = context.new_page()
        
        # 1. 打开登录页面
        print("=" * 60)
        print("步骤1: 打开登录页面")
        print("=" * 60)
        page.goto('https://pay.ldxp.cn/merchant/login')
        page.wait_for_load_state('networkidle')
        
        # 自动输入账号密码
        page.locator('input[placeholder="请输入用户名"]').fill('yoyowu')
        page.locator('input[placeholder="请输入密码"]').fill('wubowen187')
        print("已自动输入账号和密码")
        print("")
        print("请在浏览器中手动完成以下操作：")
        print("  1. 输入验证码")
        print("  2. 点击'立即登录'按钮")
        print("  3. 等待登录成功")
        print("")
        
        # 每隔 2 秒检查一次 URL，最多等待 5 分钟
        print("等待登录中...")
        max_wait = 300
        start_time = time.time()
        
        while time.time() - start_time < max_wait:
            current_url = page.url
            print("当前 URL: {}".format(current_url))
            if 'login' not in current_url:
                print("检测到页面跳转，登录成功！")
                break
            time.sleep(2)
        else:
            print("登录超时，请重新运行脚本")
            browser.close()
            return
        
        # 2. 访问货源广场页面
        print("")
        print("=" * 60)
        print("步骤2: 访问货源广场页面")
        print("=" * 60)
        page.goto('https://pay.ldxp.cn/merchant/my_parent/source_square')
        page.wait_for_load_state('networkidle')
        time.sleep(3)
        
        # 3. 搜索"GPT"
        print("")
        print("=" * 60)
        print("步骤3: 搜索'GPT'")
        print("=" * 60)
        
        # 查找搜索框
        search_input = page.locator('input[placeholder="请输入商品名称"]').first
        if search_input and search_input.is_visible():
            search_input.fill('GPT')
            search_input.press('Enter')
            time.sleep(3)
            print("搜索完成")
        else:
            print("未找到搜索框，请手动搜索 GPT")
        
        # 4. 获取搜索结果
        print("")
        print("=" * 60)
        print("步骤4: 获取搜索结果")
        print("=" * 60)
        
        # 获取所有商品卡片
        items = page.locator('a[href*="/item/"]').all()
        print("找到 {} 个商品链接".format(len(items)))
        
        # 输出所有商品信息
        print("")
        print("商品列表：")
        for i, item in enumerate(items[:20]):  # 只显示前 20 个
            try:
                text = item.inner_text().strip()
                href = item.get_attribute('href')
                print("{}. {}".format(i+1, text[:80]))
                print("   链接: {}".format(href))
            except:
                continue
        
        # 截图搜索结果
        page.screenshot(path='/tmp/opencode/ldxp_gpt_search.png', full_page=True)
        print("")
        print("搜索结果截图已保存到: /tmp/opencode/ldxp_gpt_search.png")
        
        print("")
        print("=" * 60)
        print("脚本执行完成！")
        print("=" * 60)
        
        # 保持浏览器打开
        print("\n浏览器将保持打开，您可以继续操作")
        print("按 Ctrl+C 关闭脚本...")
        try:
            while True:
                time.sleep(1)
        except KeyboardInterrupt:
            browser.close()

if __name__ == '__main__':
    main()
