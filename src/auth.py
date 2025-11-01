import os
import time
from config import AMAZON_URL, COOKIES_FILE


class AmazonAuth:
    
    def __init__(self, page):
        self.page = page
        
    def save_cookies(self):
        os.makedirs(os.path.dirname(COOKIES_FILE) if os.path.dirname(COOKIES_FILE) else '.', exist_ok=True)
        self.page.context.storage_state(path=COOKIES_FILE)
        print(f"✓ 登录状态已保存到 {COOKIES_FILE}")
        
    def load_cookies(self):
        if not os.path.exists(COOKIES_FILE):
            return False
            
        try:
            print("正在访问Amazon...")
            self.page.goto(AMAZON_URL, timeout=60000)
            time.sleep(2)
            
            if self.is_logged_in():
                print("✓ 使用已保存的登录状态成功")
                return True
            else:
                print("✗ 登录状态已失效或无效")
                return False
                
        except Exception as e:
            print(f"✗ 加载登录状态失败: {e}")
            return False
            
    def is_logged_in(self):
        try:
            self.page.wait_for_load_state("load", timeout=15000)
            time.sleep(2)
            
            user_name = self.page.query_selector("#nav-link-accountList-nav-line-1")
            if user_name:
                text = user_name.inner_text().strip()
                if text.lower().startswith("hello") and not "sign in" in text.lower():
                    return True
            
            account_list = self.page.query_selector("#nav-link-accountList")
            if account_list:
                text = account_list.inner_text().lower()
                
                if "hello, sign in" in text:
                    return False
                    
                if "hello" in text and "sign in" not in text:
                    return True
            
            returns_orders = self.page.query_selector("#nav-orders")
            if returns_orders:
                text = returns_orders.inner_text().lower()
                if "returns" in text or "orders" in text:
                    return True
            
            cookies = self.page.context.cookies()
            has_session = any(c['name'] in ['at-main', 'sess-at-main', 'x-main'] for c in cookies)
            if has_session:
                return True
            
            return False
            
        except Exception as e:
            print(f"⚠️  检查登录状态时出错: {e}")
            import traceback
            traceback.print_exc()
            return False
            
    def manual_login(self):
        print("\n" + "="*50)
        print("请手动完成登录")
        print("="*50)
        
        print("正在访问 Amazon 主页...")
        max_retries = 3
        for attempt in range(max_retries):
            try:
                self.page.goto(AMAZON_URL, wait_until='domcontentloaded', timeout=30000)
                time.sleep(2)
                
                page_content = self.page.content().lower()
                if "not a functioning page" in page_content or "something went wrong" in page_content:
                    if attempt < max_retries - 1:
                        print(f"页面加载异常，重试 ({attempt + 1}/{max_retries})...")
                        time.sleep(3)
                        continue
                    else:
                        print("\n⚠️  警告: 页面加载异常")
                        print("建议: 手动在浏览器中刷新页面")
                
                print("✓ 主页加载完成")
                break
            except Exception as e:
                if attempt < max_retries - 1:
                    print(f"访问失败，重试 ({attempt + 1}/{max_retries}): {e}")
                    time.sleep(3)
                else:
                    print(f"✗ 无法访问主页: {e}")
                    print("建议: 请检查网络连接")
        
        print("\n请在浏览器中完成以下步骤：")
        print("1. 点击右上角 'Sign in' 或 'Hello, Sign in' 按钮")
        print("2. 输入您的亚马逊账号和密码")
        print("3. 完成任何验证步骤（如验证码）")
        print("4. 登录成功后，不要关闭浏览器，在此处输入 'done' 并按回车")
        print("\n提示: 如果页面显示错误，请手动刷新浏览器（Cmd+R 或 F5）\n")
        
        while True:
            user_input = input("输入 'done' 继续 (或 'quit' 退出): ").strip().lower()
            if user_input == 'done':
                break
            elif user_input == 'quit':
                return False
                
        time.sleep(2)
        
        if self.is_logged_in():
            print("✓ 登录成功！")
            self.save_cookies()
            return True
        else:
            print("✗ 登录失败，请重试")
            return False
