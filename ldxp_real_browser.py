# -*- coding: utf-8 -*-
from playwright.sync_api import sync_playwright
import time
import re
import random

def human_like_delay():
    """模拟人类操作延迟"""
    time.sleep(random.uniform(0.5, 1.5))

def main():
    print("=" * 60)
    print("链动小铺 GPT 商品筛选脚本 (真实浏览器模式)")
    print("条件：价格 < 30元 且 有质保")
    print("=" * 60)
    
    with sync_playwright() as p:
        # 使用更真实的浏览器配置
        browser = p.chromium.launch(
            headless=False,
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
        
        # 移除自动化标记
        page = context.new_page()
        page.add_init_script("""
            Object.defineProperty(navigator, 'webdriver', {get: () => undefined});
            Object.defineProperty(navigator, 'plugins', {get: () => [1, 2, 3, 4, 5]});
            Object.defineProperty(navigator, 'languages', {get: () => ['zh-CN', 'zh', 'en']});
        """)
        
        # 1. 打开登录页面
        print("\n[步骤1] 打开登录页面...")
        page.goto('https://pay.ldxp.cn/merchant/login')
        page.wait_for_load_state('networkidle')
        time.sleep(3)
        
        # 模拟人类输入
        print("正在输入账号密码...")
        
        # 点击用户名输入框
        username_input = page.locator('input[placeholder="请输入用户名"]')
        username_input.click()
        human_like_delay()
        
        # 逐字输入用户名
        for char in 'yoyowu':
            username_input.press(char)
            time.sleep(random.uniform(0.05, 0.15))
        
        human_like_delay()
        
        # 点击密码输入框
        password_input = page.locator('input[placeholder="请输入密码"]')
        password_input.click()
        human_like_delay()
        
        # 逐字输入密码
        for char in 'wubowen187':
            password_input.press(char)
            time.sleep(random.uniform(0.05, 0.15))
        
        human_like_delay()
        
        print("✓ 已输入账号密码")
        
        # 点击登录按钮
        print("正在点击登录按钮...")
        login_btn = page.locator('button:has-text("立即登录")')
        login_btn.click()
        
        # 等待页面跳转
        time.sleep(8)
        
        # 检查登录状态
        current_url = page.url
        print("当前 URL: {}".format(current_url))
        
        if 'login' in current_url:
            print("✗ 登录失败")
            print("请手动在浏览器中完成登录...")
            
            # 等待手动登录
            max_wait = 300
            start_time = time.time()
            while time.time() - start_time < max_wait:
                if 'login' not in page.url:
                    print("✓ 登录成功！")
                    break
                time.sleep(2)
            else:
                print("✗ 登录超时")
                browser.close()
                return
        else:
            print("✓ 登录成功！")
        
        # 2. 访问货源广场
        print("\n[步骤2] 访问货源广场...")
        page.goto('https://pay.ldxp.cn/merchant/my_parent/source_square')
        page.wait_for_load_state('networkidle')
        time.sleep(3)
        
        # 3. 搜索"GPT"
        print("\n[步骤3] 搜索'GPT'...")
        search_input = page.locator('input[placeholder="请输入商品名称"]')
        search_input.click()
        human_like_delay()
        
        for char in 'GPT':
            search_input.press(char)
            time.sleep(random.uniform(0.05, 0.15))
        
        search_input.press('Enter')
        time.sleep(3)
        
        # 4. 获取所有商品
        print("\n[步骤4] 获取商品...")
        items = page.locator('a[href*="/item/"]').all()
        print("找到 {} 个商品".format(len(items)))
        
        # 5. 筛选符合条件的商品
        print("\n[步骤5] 筛选商品...")
        print("条件：价格 < 30元 且 有质保")
        print("-" * 60)
        
        qualified_items = []
        
        for i, item in enumerate(items):
            try:
                text = item.inner_text().strip()
                href = item.get_attribute('href')
                
                # 检查是否有质保
                warranty_keywords = ['质保', '保修', '保障', '售后']
                has_warranty = any(keyword in text for keyword in warranty_keywords)
                
                if not has_warranty:
                    continue
                
                # 获取价格
                page.goto(href, timeout=30000)
                page.wait_for_load_state('networkidle', timeout=30000)
                time.sleep(2)
                
                content = page.content()
                price_patterns = [r'[¥￥]\s*(\d+\.?\d*)', r'(\d+\.?\d*)\s*元']
                
                price = None
                for pattern in price_patterns:
                    matches = re.findall(pattern, content)
                    if matches:
                        price = float(matches[0])
                        break
                
                if price is not None and price < 30:
                    qualified_items.append({
                        'name': text[:80],
                        'url': href,
                        'price': price
                    })
                    print("✓ ¥{:.2f} - {}".format(price, text[:60]))
                    print("  链接: {}".format(href))
                
            except Exception as e:
                continue
        
        # 6. 输出结果
        print("\n" + "=" * 60)
        print("筛选结果")
        print("=" * 60)
        
        if qualified_items:
            qualified_items.sort(key=lambda x: x['price'])
            
            print("\n找到 {} 个符合条件的商品：\n".format(len(qualified_items)))
            
            for i, item in enumerate(qualified_items):
                print("{}. {}".format(i+1, item['name']))
                print("   价格: ¥{:.2f}".format(item['price']))
                print("   链接: {}".format(item['url']))
                print()
        else:
            print("\n未找到符合条件的商品")
        
        print("=" * 60)
        print("脚本执行完成！")
        print("=" * 60)
        
        # 保持浏览器打开
        print("\n浏览器将保持打开，按 Ctrl+C 关闭...")
        try:
            while True:
                time.sleep(1)
        except KeyboardInterrupt:
            browser.close()

if __name__ == '__main__':
    main()
