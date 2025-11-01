from config import AMAZON_URL, REVIEW_PAGES


class AmazonReviews:
    
    def __init__(self, page):
        self.page = page
        
    def _convert_star_to_text(self, star_rating):
        star_map = {
            5: "five_star",
            4: "four_star", 
            3: "three_star",
            2: "two_star",
            1: "one_star",
            "all": None
        }
        return star_map.get(star_rating, None)
        
    def get_reviews(self, product_asin, star_rating=None):
        print(f"\n正在抓取产品 {product_asin} 的评论...")
        if star_rating == "all":
            print(f"筛选条件: 所有星级评论")
        elif star_rating:
            print(f"筛选条件: {star_rating}星评论")
            
        all_reviews = []
        star_text = self._convert_star_to_text(star_rating) if star_rating else None
        
        for page_num in range(1, REVIEW_PAGES + 1):
            if star_text is not None:
                current_page_url = f"{AMAZON_URL}/product-reviews/{product_asin}/?filterByStar={star_text}&pageNumber={page_num}"
            else:
                current_page_url = f"{AMAZON_URL}/product-reviews/{product_asin}/?pageNumber={page_num}"
            print(f"  正在抓取第 {page_num} 页...")
            self.page.goto(current_page_url, wait_until='domcontentloaded', timeout=90000)
            
            if not self._wait_for_reviews_load():
                print(f"  [WARN] 第 {page_num} 页加载超时，跳过")
                continue
            
            reviews = self._extract_reviews_from_page()
            all_reviews.extend(reviews)
            
            print(f"  ✓ 第 {page_num} 页: 获取 {len(reviews)} 条评论")
                
        print(f"✓ 总计获取 {len(all_reviews)} 条评论")
        return all_reviews
        
    def _wait_for_reviews_load(self):
        try:
            self.page.wait_for_selector("[data-hook='review']", timeout=150000)
            print(f"    ✓ 评论加载成功")
            return True
        except Exception:
            print(f"    [WARN] 评论加载超时")
            return False
    
    def _extract_reviews_from_page(self):
        reviews = []
        
        try:
            review_elements = self.page.query_selector_all("[data-hook='review']")
            
            for element in review_elements:
                try:
                    review = self._parse_review_element(element)
                    if review:
                        reviews.append(review)
                except Exception:
                    continue
                    
        except Exception as e:
            print(f"    ✗ 提取评论失败: {e}")
            
        return reviews
        
    def _parse_review_element(self, element):
        review = {}
        
        try:
            reviewer_selectors = [".a-profile-name", "span.a-profile-name", ".a-profile-content span"]
            reviewer_name = None
            for selector in reviewer_selectors:
                el = element.query_selector(selector)
                if el:
                    reviewer_name = el.inner_text().strip()
                    if reviewer_name:
                        break
            review["reviewer"] = reviewer_name if reviewer_name else "Anonymous"
        except Exception:
            review["reviewer"] = "Anonymous"
            
        try:
            rating_selectors = [".review-rating .a-icon-alt", "i.review-rating span", "[data-hook='review-star-rating'] .a-icon-alt"]
            rating_text = None
            for selector in rating_selectors:
                el = element.query_selector(selector)
                if el:
                    rating_text = el.get_attribute("textContent") or el.inner_text()
                    if rating_text:
                        break
            review["rating"] = rating_text.split()[0] if rating_text else "N/A"
        except Exception:
            review["rating"] = "N/A"
            
        try:
            title_selectors = [".review-title-content span", "[data-hook='review-title'] span", "a.review-title span"]
            title_text = ""
            for selector in title_selectors:
                el = element.query_selector(selector)
                if el:
                    title_text = el.inner_text().strip()
                    if title_text:
                        break
            review["title"] = title_text
        except Exception:
            review["title"] = ""
            
        try:
            date_selectors = ["span.review-date", "[data-hook='review-date']", ".a-color-secondary.review-date"]
            date_text = "N/A"
            for selector in date_selectors:
                el = element.query_selector(selector)
                if el:
                    date_text = el.inner_text().strip()
                    if date_text:
                        break
            review["date"] = date_text
        except Exception:
            review["date"] = "N/A"
            
        try:
            content_selectors = [".review-text-content span", "[data-hook='review-body'] span", ".reviewText span"]
            content_text = ""
            for selector in content_selectors:
                el = element.query_selector(selector)
                if el:
                    content_text = el.inner_text().strip()
                    if content_text:
                        break
            review["content"] = content_text
        except Exception:
            review["content"] = ""
            
        return review if review.get("content") else None
