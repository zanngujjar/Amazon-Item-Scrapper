"""
Amazon Product Scraper Module
Handles scraping of Amazon product pages
"""

import requests
from bs4 import BeautifulSoup
import re
import time
import random
from urllib.parse import urljoin, urlparse
import pandas as pd
import logging
import json


class AmazonScraper:
    def __init__(self):
        self.session = requests.Session()
        self.setup_user_agents()
        self.setup_proxies()
        self.setup_headers()
        self.setup_logging()
        self.request_count = 0

    def setup_logging(self):
        """Setup logging for better error tracking"""
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler('scraper.log'),
                logging.StreamHandler()
            ]
        )
        self.logger = logging.getLogger(__name__)

    def setup_user_agents(self):
        """Setup rotating user agents"""
        self.user_agents = [
            # Chrome on Windows
            'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/119.0.0.0 Safari/537.36',
            'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/118.0.0.0 Safari/537.36',

            # Firefox on Windows
            'Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:120.0) Gecko/20100101 Firefox/120.0',
            'Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:119.0) Gecko/20100101 Firefox/119.0',

            # Edge on Windows
            'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36 Edg/120.0.0.0',

            # Chrome on Mac
            'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/119.0.0.0 Safari/537.36',

            # Safari on Mac
            'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.1 Safari/605.1.15',

            # Chrome on Linux
            'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
        ]

    def setup_proxies(self):
        """Setup proxy rotation system"""
        # You can add free proxies here or use proxy services
        # For now, we'll use no proxies but set up the infrastructure
        self.proxies = []
        self.current_proxy_index = 0

        # Example proxy format:
        # self.proxies = [
        #     {'http': 'http://proxy1:port', 'https': 'https://proxy1:port'},
        #     {'http': 'http://proxy2:port', 'https': 'https://proxy2:port'},
        # ]

    def get_random_user_agent(self):
        """Get a random user agent"""
        return random.choice(self.user_agents)

    def get_next_proxy(self):
        """Get next proxy in rotation"""
        if not self.proxies:
            return None

        proxy = self.proxies[self.current_proxy_index]
        self.current_proxy_index = (self.current_proxy_index + 1) % len(self.proxies)
        return proxy

    def get_random_headers(self):
        """Generate randomized headers for each request"""
        # Start with a random user agent
        user_agent = self.get_random_user_agent()

        # Generate random but realistic header values
        accept_languages = [
            'en-US,en;q=0.9',
            'en-US,en;q=0.8',
            'en-GB,en-US;q=0.9,en;q=0.8',
            'en-US,en;q=0.9,es;q=0.8',
            'en-CA,en;q=0.9,fr;q=0.8'
        ]

        encodings = [
            'gzip, deflate, br',
            'gzip, deflate',
            'gzip, deflate, br, zstd'
        ]

        cache_controls = [
            'max-age=0',
            'no-cache',
            'max-age=0, no-cache'
        ]

        headers = {
            'User-Agent': user_agent,
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,image/apng,*/*;q=0.8',
            'Accept-Language': random.choice(accept_languages),
            'Accept-Encoding': random.choice(encodings),
            'DNT': str(random.choice([0, 1])),
            'Connection': 'keep-alive',
            'Upgrade-Insecure-Requests': '1',
            'Sec-Fetch-Dest': 'document',
            'Sec-Fetch-Mode': 'navigate',
            'Sec-Fetch-Site': random.choice(['none', 'same-origin', 'cross-site']),
            'Sec-Fetch-User': '?1',
            'Cache-Control': random.choice(cache_controls),
            'Pragma': 'no-cache'
        }

        # Add some randomization to header order and optional headers
        if random.choice([True, False]):
            headers['sec-ch-ua'] = '"Chromium";v="120", "Not A Brand";v="99", "Google Chrome";v="120"'
            headers['sec-ch-ua-mobile'] = '?0'
            headers['sec-ch-ua-platform'] = f'"{random.choice(["Windows", "macOS", "Linux"])}"'

        return headers

    def setup_headers(self):
        """Setup initial headers"""
        # Set basic session headers - will be overridden per request
        self.session.headers.clear()

    def scrape_product_page(self, url):
        """Scrape a single Amazon product page with comprehensive error handling"""
        try:
            self.logger.info(f"Starting to scrape: {url}")

            # Increment request counter
            self.request_count += 1

            # Implement progressive delays based on request count
            base_delay = random.uniform(3, 8)  # Increased base delay
            if self.request_count > 10:
                base_delay *= 1.5  # 50% longer delays after 10 requests
            if self.request_count > 25:
                base_delay *= 2    # 2x longer delays after 25 requests

            # Add jitter to make timing unpredictable
            jitter = random.uniform(-0.5, 0.5)
            total_delay = max(2, base_delay + jitter)  # Minimum 2 seconds

            self.logger.info(f"Waiting {total_delay:.1f} seconds before request #{self.request_count}")
            time.sleep(total_delay)

            # Get fresh headers and proxy for each request
            headers = self.get_random_headers()
            proxy = self.get_next_proxy()

            # Make request with randomized settings
            response = self.session.get(
                url,
                timeout=random.uniform(15, 25),  # Randomize timeout
                headers=headers,
                proxies=proxy,
                allow_redirects=True
            )
            response.raise_for_status()

            self.logger.info(f"Successfully fetched page, status code: {response.status_code}")

            soup = BeautifulSoup(response.content, 'html.parser')

            # Check if we got blocked or redirected
            if self._is_blocked_page(soup):
                raise Exception("Access blocked or CAPTCHA detected")

            # Extract JSON data first
            print(f"\n=== EXTRACTING JSON DATA FOR: {url} ===")
            self.logger.info(f"Extracting JSON data from: {url}")
            json_data = self.extract_json_data(soup)

            # Extract product data with individual error handling
            product_data = {
                'url': url,
                'title': self._safe_extract('title', self.extract_title, soup),
                'price': self._safe_extract('price', self.extract_price, soup),
                'rating': self._safe_extract('rating', self.extract_rating, soup),
                'review_count': self._safe_extract('review_count', self.extract_review_count, soup),
                'availability': self._safe_extract('availability', self.extract_availability, soup),
                'brand': self._safe_extract('brand', self.extract_brand, soup),
                'description': self._safe_extract('description', self.extract_description, soup),
                'features': self._safe_extract('features', self.extract_features, soup),
                'image_url': self._safe_extract('image_url', self.extract_main_image, soup),
                'category': self._safe_extract('category', self.extract_category, soup),
                'asin': self._safe_extract('asin', self.extract_asin, url, soup),
                'scraped_at': pd.Timestamp.now().strftime('%Y-%m-%d %H:%M:%S'),
                'scraping_success': True,
                'json_data': json_data  # Include extracted JSON data
            }

            self.logger.info(f"Successfully scraped product: {product_data['title'][:50]}...")
            return product_data

        except requests.Timeout:
            self.logger.error(f"Timeout while fetching {url}")
            raise Exception(f"Request timeout for {url}")
        except requests.ConnectionError:
            self.logger.error(f"Connection error while fetching {url}")
            raise Exception(f"Connection error for {url}")
        except requests.HTTPError as e:
            self.logger.error(f"HTTP error {e.response.status_code} for {url}")
            raise Exception(f"HTTP {e.response.status_code} error for {url}")
        except requests.RequestException as e:
            self.logger.error(f"Request failed for {url}: {str(e)}")
            raise Exception(f"Request failed: {str(e)}")
        except Exception as e:
            self.logger.error(f"Scraping failed for {url}: {str(e)}")
            raise Exception(f"Scraping failed: {str(e)}")

    def _safe_extract(self, field_name, extract_func, *args):
        """Safely extract data with individual error handling"""
        try:
            result = extract_func(*args)
            if result != "N/A":
                self.logger.debug(f"Successfully extracted {field_name}: {str(result)[:50]}")
            return result
        except Exception as e:
            self.logger.warning(f"Failed to extract {field_name}: {str(e)}")
            return "N/A"

    def _is_blocked_page(self, soup):
        """Check if we've been blocked or hit a CAPTCHA"""
        blocked_indicators = [
            'captcha',
            'robot check',
            'security check',
            'blocked',
            'access denied'
        ]

        page_text = soup.get_text().lower()
        title_text = soup.title.get_text().lower() if soup.title else ""

        for indicator in blocked_indicators:
            if indicator in page_text or indicator in title_text:
                return True

        return False

    def extract_json_data(self, soup):
        """Extract JSON data from script tags on Amazon pages"""
        json_data = {}

        # Common script tag patterns that contain product data on product pages
        script_patterns = [
            # Main product data patterns
            r'P\.when\([\'"]A[\'"],\s*[\'"]jQuery[\'"].*?\)\.execute\(function\([^)]*\)\s*{\s*var\s+([a-zA-Z_$][a-zA-Z0-9_$]*)\s*=\s*({.+?});',
            r'P\.register\s*\(\s*[\'"]DetailPageStateModel[\'"],\s*({.+?})\)',
            r'P\.register\s*\(\s*[\'"]twister-js-initializer[\'"],\s*({.+?})\)',
            r'window\[\'twisterBootstrap\'\]\s*=\s*({.+?});',
            r'twisterBootstrap:\s*({.+?})',
            r'imagePopup:\s*({.+?})',
            r'var\s+imageData\s*=\s*({.+?});',
            r'window\.ue_ihb\s*=\s*({.+?});',
            r'var\s+pageState\s*=\s*({.+?});',
            r'window\.pageState\s*=\s*({.+?});',
            # Feature data patterns
            r'var\s+feature_div_data\s*=\s*({.+?});',
            r'jQuery\.parseJSON\s*\(\s*[\'"]({.+?})[\'"],?\s*\)',
            # Carousel data (for homepage)
            r'data-sgproduct\s*=\s*[\'"]({.+?})[\'"]'
        ]

        scripts = soup.find_all('script', string=True)

        for script in scripts:
            script_content = script.string
            if not script_content:
                continue

            # Print script content to console for debugging
            product_keywords = ['asin', 'productTitle', 'priceblock', 'DetailPageStateModel', 'twisterBootstrap', 'imagePopup', 'feature_div_data', 'averageStarRating']
            keywords_found = [kw for kw in product_keywords if kw in script_content]
            if keywords_found:
                print(f"\n=== POTENTIAL PRODUCT DATA SCRIPT ===")
                print(f"URL: {soup.find('link', {'rel': 'canonical'})['href'] if soup.find('link', {'rel': 'canonical'}) else 'Unknown'}")
                print(f"Script length: {len(script_content)} characters")
                print(f"Keywords found: {keywords_found}")
                print(f"First 1000 chars: {script_content[:1000]}")
                print("="*70)

                self.logger.info(f"Found potential product data script with keywords: {keywords_found}, length: {len(script_content)}")

            for pattern in script_patterns:
                matches = re.finditer(pattern, script_content, re.DOTALL | re.IGNORECASE)
                for match in matches:
                    try:
                        json_str = match.group(1) if len(match.groups()) == 1 else match.group(2)
                        # Clean up the JSON string
                        json_str = self._clean_json_string(json_str)
                        data = json.loads(json_str)

                        # Print found JSON data
                        print(f"\n=== FOUND JSON DATA ===")
                        print(f"URL: {soup.find('link', {'rel': 'canonical'})['href'] if soup.find('link', {'rel': 'canonical'}) else 'Unknown'}")
                        print(f"Pattern: {pattern}")
                        print(f"Data keys: {list(data.keys()) if isinstance(data, dict) else 'Not a dict'}")
                        print(f"JSON: {json.dumps(data, indent=2)[:1000]}...")
                        print("="*50)

                        self.logger.info(f"Extracted JSON data using pattern: {pattern}")
                        self.logger.info(f"JSON keys: {list(data.keys()) if isinstance(data, dict) else 'Not a dict'}")

                        json_data[f'pattern_{len(json_data)}'] = data

                    except (json.JSONDecodeError, IndexError) as e:
                        continue

        return json_data

    def _clean_json_string(self, json_str):
        """Clean and prepare JSON string for parsing"""
        # Remove trailing semicolons and commas
        json_str = json_str.rstrip(';,')

        # Handle common JavaScript to JSON issues
        json_str = re.sub(r'([{,]\s*)([a-zA-Z_$][a-zA-Z0-9_$]*)\s*:', r'\1"\2":', json_str)

        # Handle undefined values
        json_str = re.sub(r':\s*undefined\b', ': null', json_str)

        # Handle single quotes to double quotes
        json_str = re.sub(r"'([^'\\]*(?:\\.[^'\\]*)*)'", r'"\1"', json_str)

        return json_str

    def extract_title(self, soup):
        """Extract product title from titleSection div structure"""
        selectors = [
            '#titleSection #productTitle',
            '#titleSection h1 span.a-size-large.product-title-word-break',
            '#titleSection .product-title-word-break',
            '#titleSection #title span',
            '#productTitle',
            '.product-title-word-break'
        ]

        for selector in selectors:
            try:
                element = soup.select_one(selector)
                if element:
                    # Clean up the title text
                    title = element.get_text(strip=True)
                    # Remove extra whitespace and normalize
                    title = ' '.join(title.split())
                    if title and len(title) > 5:  # Minimum reasonable title length
                        return title
            except Exception as e:
                self.logger.debug(f"Error with title selector {selector}: {e}")
                continue

        return "N/A"

    def extract_price(self, soup):
        """Extract product price with improved middle section targeting"""
        # Price selectors targeting middle content areas
        price_selectors = [
            '.a-price-current .a-offscreen',
            '.a-price .a-offscreen',
            '#centerCol .a-price .a-offscreen',
            '#rightCol .a-price .a-offscreen',
            '.celwidget .a-price .a-offscreen',
            '#dp-container .a-price .a-offscreen',
            '#priceblock_ourprice',
            '#priceblock_dealprice',
            '#price_inside_buybox',
            '[data-automation-id="price"] .a-offscreen',
            '.a-price-whole',
            '.a-section .a-price .a-offscreen',
            '.a-price-symbol + .a-price-whole',
            '.a-price-current',
            '[id*="price"] .a-offscreen'
        ]

        for selector in price_selectors:
            try:
                element = soup.select_one(selector)
                if element:
                    price_text = element.get_text(strip=True)
                    # Extract numeric price with currency
                    price_match = re.search(r'[\$£€¥]?[\d,]+\.?\d*', price_text.replace(',', ''))
                    if price_match:
                        price = price_match.group()
                        if not price.startswith(('$', '£', '€', '¥')):
                            price = f"${price}"
                        return price
            except Exception as e:
                self.logger.debug(f"Error with price selector {selector}: {e}")
                continue

        return "N/A"

    def extract_rating(self, soup):
        """Extract product rating with improved middle section targeting"""
        rating_selectors = [
            '#centerCol [data-hook="average-star-rating"] .a-icon-alt',
            '#rightCol [data-hook="average-star-rating"] .a-icon-alt',
            '.celwidget [data-hook="average-star-rating"] .a-icon-alt',
            '#dp-container [data-hook="average-star-rating"] .a-icon-alt',
            '[data-hook="average-star-rating"] .a-icon-alt',
            '.a-star-rating .a-icon-alt',
            '[data-automation-id="rating"] .a-icon-alt',
            '#averageCustomerReviews .a-icon-alt',
            '.reviewCountTextLinkedHistogram .a-icon-alt',
            '.a-link-normal .a-icon-alt',
            '.a-icon-alt'
        ]

        # Also try to find rating in span elements (like in your example)
        rating_text_selectors = [
            '.a-size-base.a-color-base',
            '.a-declarative .a-size-base.a-color-base',
            '#averageCustomerReviews .a-size-base'
        ]

        # First try the icon-alt approach
        for selector in rating_selectors:
            try:
                element = soup.select_one(selector)
                if element:
                    rating_text = element.get_text(strip=True)
                    rating_match = re.search(r'(\d\.?\d?)', rating_text)
                    if rating_match and 'out of' in rating_text.lower():
                        return rating_match.group(1)
            except Exception as e:
                self.logger.debug(f"Error with rating selector {selector}: {e}")
                continue

        # Try text-based selectors for direct rating numbers
        for selector in rating_text_selectors:
            try:
                element = soup.select_one(selector)
                if element:
                    rating_text = element.get_text(strip=True)
                    # Look for rating pattern like "4.8"
                    if re.match(r'^\d\.?\d?$', rating_text):
                        rating_num = float(rating_text)
                        if 0 <= rating_num <= 5:  # Valid Amazon rating range
                            return rating_text
            except Exception as e:
                self.logger.debug(f"Error with rating text selector {selector}: {e}")
                continue

        return "N/A"

    def extract_review_count(self, soup):
        """Extract number of reviews with improved middle section targeting"""
        review_selectors = [
            '#centerCol #acrCustomerReviewText',
            '#rightCol #acrCustomerReviewText',
            '.celwidget #acrCustomerReviewText',
            '#dp-container #acrCustomerReviewText',
            '#acrCustomerReviewText',
            '[data-hook="total-review-count"]',
            '#centerCol [data-hook="total-review-count"]',
            '#rightCol [data-hook="total-review-count"]',
            '.a-link-normal span[data-hook="total-review-count"]',
            '.reviewCountTextLinkedHistogram .a-link-normal',
            '#averageCustomerReviews .a-link-normal',
            '.a-link-normal span'
        ]

        for selector in review_selectors:
            try:
                element = soup.select_one(selector)
                if element:
                    review_text = element.get_text(strip=True)
                    # Look for numbers followed by 'review' or 'rating'
                    review_match = re.search(r'([\d,]+)', review_text.replace(',', ''))
                    if review_match and ('review' in review_text.lower() or 'rating' in review_text.lower()):
                        # Return clean number without commas
                        return review_match.group(1).replace(',', '')
            except Exception as e:
                self.logger.debug(f"Error with review count selector {selector}: {e}")
                continue

        return "0"

    def extract_availability(self, soup):
        """Extract availability status with improved middle section targeting"""
        availability_selectors = [
            '#centerCol #availability span',
            '#rightCol #availability span',
            '.celwidget #availability span',
            '#dp-container #availability span',
            '#availability span',
            '#availability .a-size-medium',
            '.a-section .a-color-success',
            '.a-section .a-color-state',
            '#merchant-info',
            '.a-alert-content'
        ]

        for selector in availability_selectors:
            try:
                element = soup.select_one(selector)
                if element:
                    availability = element.get_text(strip=True)
                    # Clean up and normalize whitespace
                    availability = ' '.join(availability.split())
                    if availability and len(availability) < 200:  # Reasonable length
                        return availability
            except Exception as e:
                self.logger.debug(f"Error with availability selector {selector}: {e}")
                continue

        return "N/A"

    def extract_brand(self, soup):
        """Extract product brand"""
        brand_selectors = [
            '#bylineInfo',
            '.a-section .a-link-normal',
            '[data-hook="brand"]',
            '.brand'
        ]

        for selector in brand_selectors:
            element = soup.select_one(selector)
            if element:
                brand = element.get_text(strip=True)
                if brand and 'visit' not in brand.lower() and 'brand' not in brand.lower():
                    # Clean up common prefixes
                    brand = re.sub(r'^(Brand:|by|visit the|the)\s*', '', brand, flags=re.IGNORECASE)
                    if len(brand) < 50:  # Reasonable brand name length
                        return brand

        return "N/A"

    def extract_description(self, soup):
        """Extract product description"""
        description_selectors = [
            '#feature-bullets ul',
            '.a-section .a-unordered-list',
            '#productDescription',
            '.product-description'
        ]

        for selector in description_selectors:
            element = soup.select_one(selector)
            if element:
                # Get text from list items or paragraphs
                items = element.find_all(['li', 'p'])
                if items:
                    description_parts = []
                    for item in items[:5]:  # Limit to first 5 items
                        text = item.get_text(strip=True)
                        if text and len(text) > 10:  # Filter out very short items
                            description_parts.append(text)

                    if description_parts:
                        return ' | '.join(description_parts)
                else:
                    desc = element.get_text(strip=True)
                    if desc and len(desc) > 20:
                        return desc[:500]  # Limit description length

        return "N/A"

    def extract_features(self, soup):
        """Extract key product features"""
        feature_selectors = [
            '#feature-bullets li span',
            '.a-unordered-list .a-list-item',
            '.feature .a-list-item'
        ]

        features = []
        for selector in feature_selectors:
            elements = soup.select(selector)
            for element in elements[:3]:  # Limit to first 3 features
                feature_text = element.get_text(strip=True)
                if (feature_text and
                    len(feature_text) > 15 and
                    len(feature_text) < 200 and
                    feature_text not in features):
                    features.append(feature_text)

        return ' | '.join(features) if features else "N/A"

    def extract_main_image(self, soup):
        """Extract main product image URL"""
        image_selectors = [
            '#landingImage',
            '.a-dynamic-image',
            '#main-image',
            '.product-image img'
        ]

        for selector in image_selectors:
            element = soup.select_one(selector)
            if element:
                # Try different attributes for image URL
                for attr in ['src', 'data-src', 'data-old-hires']:
                    url = element.get(attr)
                    if url and url.startswith(('http', '//')):
                        return url

        return "N/A"

    def extract_category(self, soup):
        """Extract product category from breadcrumbs"""
        breadcrumb_selectors = [
            '#wayfinding-breadcrumbs_container a',
            '.a-breadcrumb a',
            '#nav-subnav a'
        ]

        categories = []
        for selector in breadcrumb_selectors:
            elements = soup.select(selector)
            for element in elements:
                category = element.get_text(strip=True)
                if category and category not in ['Home', '']:
                    categories.append(category)

        # Return the most specific category (usually the last one)
        return categories[-1] if categories else "N/A"

    def extract_asin(self, url, soup):
        """Extract ASIN (Amazon Standard Identification Number)"""
        # Try to extract from URL first
        asin_match = re.search(r'/dp/([A-Z0-9]{10})', url)
        if asin_match:
            return asin_match.group(1)

        # Try to extract from page
        asin_selectors = [
            '[data-asin]',
            '#ASIN',
            'input[name="ASIN"]'
        ]

        for selector in asin_selectors:
            element = soup.select_one(selector)
            if element:
                asin = element.get('data-asin') or element.get('value')
                if asin and len(asin) == 10:
                    return asin

        return "N/A"

    def scrape_multiple_products(self, urls, max_retries=2):
        """Scrape multiple product URLs with enhanced error handling"""
        results = []
        total = len(urls)
        failed_count = 0
        success_count = 0

        self.logger.info(f"Starting bulk scrape of {total} products")

        for i, url in enumerate(urls):
            retries = 0
            scraped = False

            while retries <= max_retries and not scraped:
                try:
                    self.logger.info(f"Scraping {i+1}/{total}: {url} (Attempt {retries+1})")
                    data = self.scrape_product_page(url)
                    results.append(data)
                    success_count += 1
                    scraped = True

                    # Progressive delays are now handled in scrape_product_page
                    # No additional delay needed here as individual requests handle timing

                except Exception as e:
                    retries += 1
                    error_msg = str(e)
                    self.logger.warning(f"Attempt {retries} failed for {url}: {error_msg}")

                    if retries <= max_retries:
                        # Wait longer before retry
                        retry_delay = random.uniform(5, 10) * retries
                        self.logger.info(f"Retrying after {retry_delay:.1f} seconds...")
                        time.sleep(retry_delay)
                    else:
                        # Final failure
                        failed_count += 1
                        self.logger.error(f"Final failure for {url} after {max_retries+1} attempts")

                        # Add detailed placeholder data for failed scrapes
                        failure_data = {
                            'url': url,
                            'title': 'FAILED TO SCRAPE',
                            'price': 'N/A',
                            'rating': 'N/A',
                            'review_count': '0',
                            'availability': 'N/A',
                            'brand': 'N/A',
                            'description': 'N/A',
                            'features': 'N/A',
                            'image_url': 'N/A',
                            'category': 'N/A',
                            'asin': 'N/A',
                            'error': error_msg,
                            'attempts': retries,
                            'scraping_success': False,
                            'scraped_at': pd.Timestamp.now().strftime('%Y-%m-%d %H:%M:%S')
                        }
                        results.append(failure_data)

        self.logger.info(f"Bulk scrape completed: {success_count}/{total} successful, {failed_count} failed")

        if failed_count > total * 0.5:  # More than 50% failed
            self.logger.warning(f"High failure rate detected ({failed_count}/{total}). Consider checking for blocks or rate limiting.")

        return results

    def is_valid_amazon_url(self, url):
        """Check if URL is a valid Amazon product URL"""
        try:
            parsed = urlparse(url)
            return (
                'amazon' in parsed.netloc.lower() and
                ('/dp/' in url or '/gp/product/' in url)
            )
        except:
            return False