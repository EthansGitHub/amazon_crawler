import json
from playwright.sync_api import sync_playwright

import os
from auth import AmazonAuth
from search import AmazonSearch
from reviews import AmazonReviews
from config import COOKIES_FILE, AUTO_HEADLESS


class AmazonCrawler:
    
    def __init__(self, headless=None):
        self.playwright = None
        self.browser = None
        self.context = None
        self.page = None
        
        if headless is None and AUTO_HEADLESS:
            self.headless = os.path.exists(COOKIES_FILE)
            if self.headless:
                print("✓ 检测到 cookies.json，使用后台模式运行")
            else:
                print("ℹ️  未检测到 cookies.json，将打开浏览器进行登录")
        else:
            self.headless = headless if headless is not None else False
            
        self._init_browser()
        self.auth = AmazonAuth(self.page)
        self.search = AmazonSearch(self.page)
        self.reviews = AmazonReviews(self.page)
        
    def _init_browser(self):
        print("正在初始化浏览器...")
        
        self.playwright = sync_playwright().start()
        
        self.browser = self.playwright.chromium.launch(
            headless=self.headless,
            args=[
                '--disable-blink-features=AutomationControlled',
                '--no-sandbox',
            ]
        )
        
        context_options = {
            'locale': 'en-US',
            'user_agent': (
                'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) '
                'AppleWebKit/537.36 (KHTML, like Gecko) '
                'Chrome/131.0.0.0 Safari/537.36'
            )
        }
        
        if os.path.exists(COOKIES_FILE):
            context_options['storage_state'] = COOKIES_FILE
            
        self.context = self.browser.new_context(**context_options)
        
        self.page = self.context.new_page()
        
        self.page.set_default_timeout(25000)
        self.page.set_default_navigation_timeout(90000)
        
        print("✓ 浏览器初始化完成")
        return self.page
        
    def login(self):
        print("\n" + "="*60)
        print("步骤 1: 登录亚马逊")
        print("="*60)
        
        if self.auth.load_cookies():
            return True
            
        if self.headless:
            print("\n✗ Cookies已失效，需要重新登录")
            print("正在重启浏览器...")
            self.close()
            self.headless = False
            self._init_browser()
            self.auth = AmazonAuth(self.page)
            self.search = AmazonSearch(self.page)
            self.reviews = AmazonReviews(self.page)
            
        print("\n需要手动登录...")
        login_success = self.auth.manual_login()
        
        if login_success:
            print("\n✓ 登录成功，正在切换到后台模式...")
            self.close()
            self.headless = True
            self._init_browser()
            self.auth = AmazonAuth(self.page)
            self.search = AmazonSearch(self.page)
            self.reviews = AmazonReviews(self.page)
            print("✓ 已切换到后台模式，浏览器已关闭")
            
        return login_success
        
    def search_and_crawl(self, keyword, star_rating=None):
        print("\n" + "="*60)
        print("步骤 2: 搜索产品")
        print("="*60)
        
        products = self.search.search_products(keyword)
        
        if not products:
            print("✗ 未找到任何产品")
            return
            
        print("\n" + "="*60)
        print("步骤 3: 抓取评论")
        print("="*60)
        
        all_data = []
        
        for i, product in enumerate(products, 1):
            print(f"\n[{i}/{len(products)}] {product['title'][:60]}...")
            print(f"链接: {product['link']}")
            
            reviews = self.reviews.get_reviews(
                product['asin'],
                star_rating=star_rating
            )
            
            all_data.append({
                "product": product,
                "reviews": reviews
            })
            
        self._save_results(keyword, star_rating, all_data)
        
    def _save_results(self, keyword, star_rating, data):
        filename = f"reviews_{keyword.replace(' ', '_')}"
        if star_rating and star_rating != "all":
            star_text = self.reviews._convert_star_to_text(star_rating)
            if star_text is not None:
                filename += f"_{star_text}"
        filename += ".json"
        
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
            
        print("\n" + "="*60)
        print(f"✓ 结果已保存到: {filename}")
        print("="*60)
        
        total_reviews = sum(len(item['reviews']) for item in data)
        print(f"\n统计信息:")
        print(f"  产品数量: {len(data)}")
        print(f"  总评论数: {total_reviews}")
        
    def close(self):
        if self.page:
            self.page.close()
        if self.context:
            self.context.close()
        if self.browser:
            self.browser.close()
        if self.playwright:
            self.playwright.stop()
        print("\n✓ 浏览器已关闭")


def main():
    print("="*60)
    print("亚马逊评论爬虫")
    print("="*60)
    
    crawler = None
    
    try:
        crawler = AmazonCrawler(headless=None)
        
        if not crawler.login():
            print("✗ 登录失败，程序退出")
            return
            
        keyword = input("\n请输入搜索关键词: ").strip()
        if not keyword:
            keyword = "laptop"
            print(f"使用默认关键词: {keyword}")
            
        print("\n是否按星级筛选？")
        print("  1 - 1星")
        print("  2 - 2星")
        print("  3 - 3星")
        print("  4 - 4星")
        print("  5 - 5星")
        print("all - 不筛选（所有评论）")
        
        star_choice = input("请选择 (1-5, all): ").strip()
        star_rating = None
        
        if star_choice == 'all':
            star_rating = star_choice
        elif star_choice in ['1', '2', '3', '4', '5']:
            star_rating = int(star_choice)
            
        crawler.search_and_crawl(keyword, star_rating)
        
        print("\n" + "="*60)
        print("✓ 爬取完成！")
        print("="*60)
        
    except KeyboardInterrupt:
        print("\n\n用户中断程序")
        
    except Exception as e:
        print(f"\n✗ 发生错误: {e}")
        import traceback
        traceback.print_exc()
        
    finally:
        if crawler:
            crawler.close()


if __name__ == "__main__":
    main()

