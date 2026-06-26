# -*- coding: utf-8 -*-
from playwright.sync_api import sync_playwright
import time

def main():
    print("=" * 60)
    print("链动小铺 GPT 商品搜索脚本 (Headless 模式)")
    print("=" * 60)
    
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        context = browser.new_context()
        page = context.new_page()
        
        # 1. 打开登录页面
        print("\n[步骤1] 打开登录页面...")
        page.goto('https://pay.ldxp.cn/merchant/login', timeout=60000)
        page.wait_for_load_state('networkidle', timeout=60000)
        time.sleep(3)  # 额外等待
        
        # 尝试多种选择器
        print("查找输入框...")
        try:
            # 方法1: 使用 xpath
            username_input = page.locator('//input[@placeholder="请输入用户名"]').first
            password_input = page.locator('//input[@placeholder="请输入密码"]').first
            
            if username_input and username_input.is_visible():
                username_input.fill('yoyowu')
                print("已输入用户名")
            
            if password_input and password_input.is_visible():
                password_input.fill('wubowen187')
                print("已输入密码")
        except Exception as e:
            print("输入账号密码时出错: {}".format(str(e)))
        
        # 尝试点击登录按钮
        print("尝试点击'立即登录'按钮...")
        try:
            # 方法1: 使用 xpath
            login_btn = page.locator('//button[contains(text(), "立即登录")]').first
            if login_btn and login_btn.is_visible():
                login_btn.click()
                print("方法1: 点击成功")
            else:
                print("方法1: 按钮不可见")
                
                # 方法2: 使用 JavaScript
                page.evaluate('''
                    const buttons = document.querySelectorAll('button');
                    for (let btn of buttons) {
                        if (btn.textContent.includes('立即登录')) {
                            btn.click();
                            break;
                        }
                    }
                ''')
                print("方法2: 使用 JavaScript 点击")
        except Exception as e:
            print("点击按钮时出错: {}".format(str(e)))
        
        # 检查登录状态
        current_url = page.url
        print("当前 URL: {}".format(current_url))
        
        if 'login' in current_url:
            print("登录失败（可能需要验证码），请手动登录后重新运行脚本")
            browser.close()
            return
        
        # 2. 访问货源广场页面
        print("\n[步骤2] 访问货源广场页面...")
        page.goto('https://pay.ldxp.cn/merchant/my_parent/source_square')
        page.wait_for_load_state('networkidle')
        time.sleep(3)
        
        # 3. 搜索"GPT"
        print("\n[步骤3] 搜索'GPT'...")
        search_input = page.locator('input[placeholder="请输入商品名称"]').first
        if search_input and search_input.is_visible():
            search_input.fill('GPT')
            search_input.press('Enter')
            time.sleep(3)
            print("搜索完成")
        else:
            print("未找到搜索框")
        
        # 4. 获取搜索结果
        print("\n[步骤4] 获取搜索结果...")
        
        # 获取所有商品卡片
        items = page.locator('a[href*="/item/"]').all()
        print("找到 {} 个商品链接".format(len(items)))
        
        # 输出所有商品信息
        print("\n商品列表：")
        print("-" * 60)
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
        print("\n搜索结果截图已保存到: /tmp/opencode/ldxp_gpt_search.png")
        
        print("\n" + "=" * 60)
        print("脚本执行完成！")
        print("=" * 60)
        
        browser.close()

if __name__ == '__main__':
    main()
