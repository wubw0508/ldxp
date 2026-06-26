# -*- coding: utf-8 -*-
from playwright.sync_api import sync_playwright
import time

def is_item_valid(page, url):
    """检查商品是否状态正常且已上架"""
    try:
        page.goto(url, timeout=30000)
        page.wait_for_load_state('networkidle', timeout=30000)
        time.sleep(2)
        
        content = page.content()
        
        # 使用精确检查方法：检查是否有购买按钮和价格
        has_buy_button = False
        has_price = False
        
        # 检查购买按钮
        buy_button_selectors = [
            'button:has-text("立即购买")',
            'button:has-text("购买")',
            'button:has-text("加入购物车")'
        ]
        
        for selector in buy_button_selectors:
            try:
                element = page.locator(selector).first
                if element.is_visible():
                    has_buy_button = True
                    break
            except:
                pass
        
        # 检查价格
        price_patterns = [r'[¥￥]\s*(\d+\.?\d*)', r'(\d+\.?\d*)\s*元']
        for pattern in price_patterns:
            matches = re.findall(pattern, content)
            if matches:
                has_price = True
                break
        
        # 如果没有购买按钮或价格，返回False
        if not has_buy_button or not has_price:
            return False
        
        return True
    except:
        return False

def main():
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=False)
        context = browser.new_context()
        page = context.new_page()
        
        # 1. 访问登录页面（带重试）
        print("[步骤1] 正在访问登录页面...")
        max_retries = 3
        for attempt in range(max_retries):
            try:
                page.goto('https://pay.ldxp.cn/merchant/login', timeout=60000)
                page.wait_for_load_state('networkidle')
                break
            except Exception as e:
                if attempt < max_retries - 1:
                    print("       访问失败，正在重试... (尝试 {}/{})".format(attempt+1, max_retries))
                    time.sleep(5)
                else:
                    print("       访问失败，请检查网络连接")
                    raise e
        
        # 输入账号密码
        page.locator('input[placeholder="请输入用户名"]').fill('yoyowu')
        page.locator('input[placeholder="请输入密码"]').fill('wubowen187')
        
        # 截图验证码
        page.screenshot(path='/tmp/opencode/ldxp_captcha.png')
        print("[步骤2] 已自动输入账号密码")
        print("       验证码截图已保存到: /tmp/opencode/ldxp_captcha.png")
        print("       请查看截图，在浏览器中手动输入验证码")
        print("       然后手动点击'立即登录'按钮")
        print("       登录成功后，请在终端按回车键继续...")
        
        # 等待用户确认登录完成
        # 由于环境不支持交互式输入，改为等待较长时间让用户手动操作
        print("       等待 120 秒让用户完成登录操作...")
        time.sleep(120)
        
        # 检查登录状态
        print("       当前页面 URL: {}".format(page.url))
        
        # 如果还在登录页面，尝试访问货源广场
        if 'login' in page.url:
            print("[步骤3] 警告：可能未登录成功，尝试继续...")
        else:
            print("[步骤3] 登录成功！")
        
        # 2. 访问货源广场页面
        print("[步骤4] 正在访问货源广场页面...")
        page.goto('https://pay.ldxp.cn/merchant/my_parent/source_square')
        page.wait_for_load_state('networkidle')
        time.sleep(2)
        
        # 截图货源广场页面
        page.screenshot(path='/tmp/opencode/ldxp_source_square.png', full_page=True)
        print("       货源广场页面截图已保存")
        
        # 3. 搜索"货源"
        print("[步骤5] 搜索'货源'...")
        
        # 等待页面完全加载
        time.sleep(3)
        
        # 查找所有 input 元素
        all_inputs = page.locator('input').all()
        print("       找到 {} 个输入框：".format(len(all_inputs)))
        for i, inp in enumerate(all_inputs):
            try:
                placeholder = inp.get_attribute('placeholder') or ''
                input_type = inp.get_attribute('type') or ''
                print("         Input {}: type={}, placeholder={}".format(i, input_type, placeholder))
            except:
                pass
        
        # 查找搜索框（根据调试信息，placeholder 是"请输入商品名称"）
        search_input = page.locator('input[placeholder="请输入商品名称"]').first
        
        if search_input:
            print("       找到搜索框，正在输入关键词...")
            search_input.fill('货源')
            search_input.press('Enter')
            time.sleep(3)
            
            # 截图搜索结果
            page.screenshot(path='/tmp/opencode/ldxp_search_result.png', full_page=True)
            print("       搜索结果截图已保存")
            
            # 4. 分析搜索结果，查找 GPT 相关商品
            print("[步骤6] 分析搜索结果，查找 GPT 相关商品...")
            
            # 获取页面内容
            page_content = page.content()
            
            # 查找所有商品链接
            items = page.locator('a[href*="/item/"]').all()
            print("       找到 {} 个商品链接".format(len(items)))
            
            gpt_items = []
            for item in items:
                try:
                    text = item.inner_text()
                    href = item.get_attribute('href')
                    # 检查是否包含 GPT 相关关键词
                    if any(keyword in text.lower() for keyword in ['gpt', 'chatgpt', 'ai']):
                        # 检查商品状态是否正常且已上架
                        if not is_item_valid(page, href):
                            print("✗ 跳过（状态异常或未上架）: {}".format(text[:50]))
                            continue
                        
                        gpt_items.append({'text': text, 'href': href})
                except:
                    continue
            
            if gpt_items:
                print("\n找到以下 GPT 相关商品（状态正常且已上架）：")
                for i, item in enumerate(gpt_items):
                    print("{}. {}".format(i+1, item['text'][:80]))
                    print("   链接: {}".format(item['href']))
            else:
                print("\n未找到状态正常且已上架的 GPT 相关商品")
                print("请查看截图 /tmp/opencode/ldxp_search_result.png 手动查找")
        else:
            print("未找到搜索框，请查看截图手动操作")
        
        print("\n" + "="*50)
        print("脚本执行完成！")
        print("="*50)
        print("\n生成的截图文件：")
        print("  1. /tmp/opencode/ldxp_captcha.png (验证码)")
        print("  2. /tmp/opencode/ldxp_source_square.png (货源广场)")
        print("  3. /tmp/opencode/ldxp_search_result.png (搜索结果)")
        
        # 保持浏览器打开 10 秒让用户查看
        print("\n浏览器将在 10 秒后关闭...")
        time.sleep(10)
        browser.close()

if __name__ == '__main__':
    main()
