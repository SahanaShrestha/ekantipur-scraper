import json
from playwright.sync_api import sync_playwright

def scrape_entertainment_news(page):
    print("Navigating to Entertainment section...")
    page.goto("https://ekantipur.com/entertainment", wait_until="networkidle")
    
    # Scroll to load content
    page.evaluate("window.scrollTo(0, 500)")
    page.wait_for_timeout(2000)
    
    news_list = []
    
    # From DevTools we know articles are in .category-inner-wrapper
    articles = page.query_selector_all(".category-inner-wrapper")
    print(f"Found {len(articles)} articles")
    
    for article in articles[:5]:
        # Title is inside h2 > a
        title = None
        title_el = article.query_selector("h2 a")
        if title_el:
            title = title_el.text_content().strip()
        
        # Image is in class="category-image"
        image_url = None
        img_el = article.query_selector(".category-image img")
        if img_el:
            image_url = img_el.get_attribute("src") or img_el.get_attribute("data-src")
        
        # Author is in class="author-name"
        author = None
        author_el = article.query_selector(".author-name")
        if author_el:
            author = author_el.text_content().strip()
        
        # Category
        category = "मनोरञ्जन"
        
        if title:
            news_list.append({
                "title": title,
                "image_url": image_url,
                "category": category,
                "author": author if author else None
            })
            print(f"✓ {title[:60]}")
    
    return news_list

def scrape_cartoon(page):
    print("\nLooking for Cartoon of the Day...")
    page.goto("https://ekantipur.com", wait_until="networkidle")
    page.wait_for_timeout(3000)
    
    cartoon = {
        "title": None,
        "image_url": None,
        "author": None
    }
    
    # Get first slide from cartoon slider
    slide = page.query_selector(".cartoon-slider .swiper-slide")
    
    if slide:
        print("✓ Found cartoon slide!")
        
        # Image is inside figure > a > img (use data-src for lazy loaded image)
        img = slide.query_selector("figure a img")
        if img:
            # Use data-src because image is lazy loaded
            src = img.get_attribute("data-src") or img.get_attribute("src")
            if src:
                cartoon["image_url"] = src
                print(f"✓ Image found!")
            
            # Title comes from alt attribute of the image
            alt = img.get_attribute("alt")
            if alt:
                cartoon["title"] = alt.strip()
                print(f"✓ Title: {alt.strip()}")
            
            # Author is inside the alt text - extract name before "को"
            # alt = "कान्तिपुर दैनिकमा आज प्रकाशित अविनको कार्टुन"
            if alt and "को" in alt:
                words = alt.split()
                for word in words:
                    if word.endswith("को"):
                        cartoon["author"] = word[:-2]  # Remove "को" suffix
                        print(f"✓ Author: {cartoon['author']}")
                        break
    
    return cartoon

def main():
    with sync_playwright() as p:
        print("🚀 Starting scraper...")
        browser = p.chromium.launch(headless=False)
        page = browser.new_page()
        
        # Task 1 - Entertainment News
        entertainment_news = scrape_entertainment_news(page)
        
        # Task 2 - Cartoon of the Day
        cartoon = scrape_cartoon(page)
        
        # Final output
        output = {
            "entertainment_news": entertainment_news,
            "cartoon_of_the_day": cartoon
        }
        
        # Save JSON with Nepali text support
        with open("output.json", "w", encoding="utf-8") as f:
            json.dump(output, f, ensure_ascii=False, indent=2)
        
        print("\n✅ Done! Saved to output.json")
        print(f"   Articles found: {len(entertainment_news)}")
        print(f"   Cartoon title: {cartoon['title']}")
        print(f"   Cartoon image: {cartoon['image_url']}")
        print(f"   Cartoon author: {cartoon['author']}")
        
        browser.close()

if __name__ == "__main__":
    main()