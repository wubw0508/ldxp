# -*- coding: utf-8 -*-
from playwright.sync_api import sync_playwright
import time
import re
import pytesseract
from PIL import Image
import io

def recognize_captcha(page):
    """识别验证码"""
    try:
        # 截图验证码区域
        captcha_element = page.locator('input[placeholder="输入验证码"]').first
        
        # 获取验证码图片
        # 先找到验证码图片元素
        captcha_img = page.locator('img').first
        if captcha_img:
            # 截图验证码图片
            captcha_bytes = captcha_img.screenshot()
            img = Image.open(io.BytesIO(captcha_bytes))
            
            # 使用 OCR 识别
            captcha_text = pytesseract.image_to_string(img, config='--psm 7 -c tessedit_char_whitelist=0123456789abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ')
            captcha_text = captcha_text.strip()
            
            print("识别到验证码: {}".format(captcha_text))
            return captcha_text
        else:
            print("未找到验证码图片")
            return None
    except Exception as e:
        print("识别验证码失败: {}".format(str(e)))
        return None

def main():
    print("=" * 60)
    print("链动小铺 GPT 商品筛选脚本 (OCR 自动识别验证码)")
    print("条件：价格 < 30元 且 有质保")
    print("=" * 60)
    
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        context = browser.new_context(
            user_agent='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
        )
        page = context.new_page()
        
        # 1. 登录
        print("\n[步骤1] 登录...")
        page.goto('https://pay.ldxp.cn/merchant/login')
        page.wait_for_load_state('networkidle')
        time.sleep(5)
        
        # 输入账号密码
        page.locator('input[placeholder="请输入用户名"]').fill('yoyowu')
        page.locator('input[placeholder="请输入密码"]').fill('wubowen187')
        
        # 识别并输入验证码
        captcha = recognize_captcha(page)
        if captcha:
            page.locator('input[placeholder="输入验证码"]').fill(captcha)
        
        # 点击登录按钮
        print("点击登录按钮...")
        page.locator('button:has-text("立即登录")').click()
        time.sleep(5)
        
        # 检查登录状态
        current_url = page.url
        print("当前 URL: {}".format(current_url))
        
        if 'login' in current_url:
            print("✗ 登录失败")
            browser.close()
            return
        
        print("✓ 登录成功！")
        
        # 2. 访问货源广场
        print("\n[步骤2] 访问货源广场...")
        page.goto('https://pay.ldxp.cn/merchant/my_parent/source_square')
        page.wait_for_load_state('networkidle')
        time.sleep(3)
        
        # 3. 搜索"GPT"
        print("\n[步骤3] 搜索'GPT'...")
        search_input = page.locator('input[placeholder="请输入商品名称"]')
        search_input.fill('GPT')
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
                time.sleep(1)
                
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
        
        browser.close()

if __name__ == '__main__':
    main()
