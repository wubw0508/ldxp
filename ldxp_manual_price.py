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
        # 方法1: 查找价格相关元素
        price_elements = page.locator('[class*="price"], [class*="Price"], [id*="price"], [id*="Price"]').all()
        for elem in price_elements:
            try:
                text = elem.inner_text().strip()
                if '¥' in text or '￥' in text or '.' in text:
                    # 提取数字
                    price_match = re.search(r'[¥￥]?\s*(\d+\.?\d*)', text)
                    if price_match:
                        return float(price_match.group(1))
            except:
                pass
        
        # 方法2: 使用正则表达式从页面内容中提取价格
        price_patterns = [
            r'[¥￥]\s*(\d+\.?\d*)',
            r'价格[：:]\s*(\d+\.?\d*)',
            r'(\d+\.?\d*)\s*元',
            r'(\d+\.?\d*)\s*[¥￥]'
        ]
        
        for pattern in price_patterns:
            matches = re.findall(pattern, content)
            if matches:
                # 返回第一个匹配的价格
                return float(matches[0])
        
        # 方法3: 查找包含数字的文本
        all_text = page.locator('body').inner_text()
        lines = all_text.split('\n')
        for line in lines:
            if '¥' in line or '￥' in line:
                price_match = re.search(r'[¥￥]\s*(\d+\.?\d*)', line)
                if price_match:
                    return float(price_match.group(1))
        
        return None
    except Exception as e:
        print("获取价格失败: {}".format(str(e)))
        return None

def main():
    print("=" * 60)
    print("链动小铺 GPT 商品价格分析脚本 (手动登录版)")
    print("=" * 60)
    
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=False)
        context = browser.new_context(
            user_agent='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            viewport={'width': 1920, 'height': 1080}
        )
        page = context.new_page()
        
        # 1. 打开登录页面
        print("\n[步骤1] 打开登录页面...")
        try:
            page.goto('https://pay.ldxp.cn/merchant/login', timeout=60000)
            page.wait_for_load_state('networkidle', timeout=60000)
            time.sleep(5)
        except Exception as e:
            print("打开页面失败: {}".format(str(e)))
            browser.close()
            return
        
        # 输入账号密码
        page.locator('input[placeholder="请输入用户名"]').fill('yoyowu')
        page.locator('input[placeholder="请输入密码"]').fill('wubowen187')
        
        print("已自动输入账号和密码")
        print("")
        print("请在浏览器中手动完成以下操作：")
        print("  1. 输入验证码")
        print("  2. 点击'立即登录'按钮")
        print("  3. 等待登录成功")
        print("")
        print("等待登录中...")
        
        # 等待登录成功（检测 URL 变化，最多等待 5 分钟）
        max_wait = 300
        start_time = time.time()
        
        while time.time() - start_time < max_wait:
            current_url = page.url
            if 'login' not in current_url:
                print("登录成功！当前 URL: {}".format(current_url))
                break
            time.sleep(2)
        else:
            print("登录超时，请重新运行脚本")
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
                
                print("{}. {}".format(i+1, text[:60]))
                print("   链接: {}".format(href))
                
                # 获取价格
                price = get_item_price(page, href)
                if price:
                    print("   价格: ¥{:.2f}".format(price))
                    item_list.append({
                        'index': i+1,
                        'name': text[:60],
                        'url': href,
                        'price': price
                    })
                else:
                    print("   价格: 未找到")
                
                print()
            except Exception as e:
                print("   获取商品信息失败: {}".format(str(e)))
                continue
        
        # 6. 找到最便宜的商品
        print("\n" + "=" * 60)
        print("[步骤6] 最便宜的 GPT 商品")
        print("=" * 60)
        
        if item_list:
            # 按价格排序
            item_list.sort(key=lambda x: x['price'])
            
            cheapest = item_list[0]
            print("最便宜的商品：")
            print("  名称: {}".format(cheapest['name']))
            print("  价格: ¥{:.2f}".format(cheapest['price']))
            print("  链接: {}".format(cheapest['url']))
            
            print("\n所有商品价格排序：")
            for i, item in enumerate(item_list):
                print("{}. ¥{:.2f} - {}".format(i+1, item['price'], item['name'][:50]))
        else:
            print("未找到有效的商品价格信息")
        
        print("\n" + "=" * 60)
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
