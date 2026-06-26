# -*- coding: utf-8 -*-
from playwright.sync_api import sync_playwright
import time
import re

def get_item_price(page, url):
    """获取商品价格"""
    try:
        page.goto(url, timeout=30000)
        page.wait_for_load_state('networkidle', timeout=30000)
        time.sleep(2)
        
        # 获取页面内容
        content = page.content()
        
        # 尝试多种方式获取价格
        price_patterns = [
            r'[¥￥]\s*(\d+\.?\d*)',
            r'价格[：:]\s*(\d+\.?\d*)',
            r'(\d+\.?\d*)\s*元'
        ]
        
        for pattern in price_patterns:
            matches = re.findall(pattern, content)
            if matches:
                return float(matches[0])
        
        # 从页面文本中查找
        all_text = page.locator('body').inner_text()
        for line in all_text.split('\n'):
            if '¥' in line or '￥' in line:
                price_match = re.search(r'[¥￥]\s*(\d+\.?\d*)', line)
                if price_match:
                    return float(price_match.group(1))
        
        return None
    except Exception as e:
        return None

def main():
    print("=" * 60)
    print("链动小铺 GPT 商品价格分析脚本 (智能版)")
    print("=" * 60)
    
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=False)
        context = browser.new_context()
        page = context.new_page()
        
        # 1. 打开登录页面
        print("\n[步骤1] 打开登录页面...")
        page.goto('https://pay.ldxp.cn/merchant/login')
        page.wait_for_load_state('networkidle')
        time.sleep(3)
        
        # 自动输入账号密码
        page.locator('input[placeholder="请输入用户名"]').fill('yoyowu')
        page.locator('input[placeholder="请输入密码"]').fill('wubowen187')
        
        print("✓ 已自动输入账号和密码")
        print("")
        print("=" * 60)
        print("请在浏览器中输入验证码")
        print("输入完成后，脚本将自动点击'立即登录'按钮")
        print("=" * 60)
        
        # 实时检测验证码输入状态
        print("\n等待验证码输入...")
        captcha_input = page.locator('input[placeholder="输入验证码"]').first
        
        # 等待验证码输入完成（最多等待 5 分钟）
        max_wait = 300
        start_time = time.time()
        captcha_filled = False
        
        while time.time() - start_time < max_wait:
            try:
                # 检查验证码输入框是否有值
                captcha_value = captcha_input.input_value()
                if captcha_value and len(captcha_value) >= 4:  # 验证码通常是 4 位
                    captcha_filled = True
                    print("✓ 检测到验证码已输入: {}".format(captcha_value))
                    break
            except:
                pass
            time.sleep(0.5)  # 每 0.5 秒检查一次
        
        if not captcha_filled:
            print("✗ 等待验证码超时")
            browser.close()
            return
        
        # 自动点击"立即登录"按钮
        print("\n正在点击'立即登录'按钮...")
        try:
            login_btn = page.locator('button:has-text("立即登录")').first
            if login_btn and login_btn.is_visible():
                login_btn.click()
                print("✓ 已点击登录按钮")
                time.sleep(5)
            else:
                print("✗ 未找到登录按钮")
        except Exception as e:
            print("✗ 点击按钮失败: {}".format(str(e)))
        
        # 检查登录状态
        current_url = page.url
        print("\n当前 URL: {}".format(current_url))
        
        if 'login' in current_url:
            print("✗ 登录失败（验证码可能不正确）")
            print("请手动完成登录，然后脚本将继续...")
            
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
            print("✓ 搜索完成")
        
        # 4. 获取商品链接
        print("\n[步骤4] 获取商品链接...")
        items = page.locator('a[href*="/item/"]').all()
        print("找到 {} 个商品链接".format(len(items)))
        
        # 5. 获取每个商品的价格
        print("\n[步骤5] 获取商品价格...")
        print("-" * 60)
        
        item_list = []
        for i, item in enumerate(items[:10]):  # 只分析前 10 个商品
            try:
                text = item.inner_text().strip()
                href = item.get_attribute('href')
                
                # 获取价格
                price = get_item_price(page, href)
                
                item_info = {
                    'index': i+1,
                    'name': text[:60],
                    'url': href,
                    'price': price
                }
                item_list.append(item_info)
                
                if price:
                    print("{}. ¥{:.2f} - {}".format(i+1, price, text[:50]))
                else:
                    print("{}. 价格未找到 - {}".format(i+1, text[:50]))
                
            except Exception as e:
                print("{}. 获取失败 - {}".format(i+1, str(e)[:30]))
                continue
        
        # 6. 找到最便宜的商品
        print("\n" + "=" * 60)
        print("最便宜的 GPT 商品")
        print("=" * 60)
        
        # 过滤有价格的商品
        priced_items = [item for item in item_list if item['price'] is not None]
        
        if priced_items:
            # 按价格排序
            priced_items.sort(key=lambda x: x['price'])
            
            cheapest = priced_items[0]
            print("\n★ 最便宜的商品：")
            print("  名称: {}".format(cheapest['name']))
            print("  价格: ¥{:.2f}".format(cheapest['price']))
            print("  链接: {}".format(cheapest['url']))
            
            print("\n所有商品价格排序：")
            for i, item in enumerate(priced_items):
                print("{}. ¥{:.2f} - {}".format(i+1, item['price'], item['name'][:50]))
        else:
            print("未找到有效的商品价格信息")
        
        # 截图
        page.screenshot(path='/tmp/opencode/ldxp_result.png', full_page=True)
        print("\n结果截图已保存")
        
        print("\n" + "=" * 60)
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
