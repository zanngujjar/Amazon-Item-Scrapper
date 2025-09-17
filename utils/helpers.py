"""
Utility Helper Functions for Amazon Web Scraper
"""

import re
import time
import random
import logging
import functools
from typing import List, Dict, Any, Optional, Callable
from urllib.parse import urlparse, urljoin
from datetime import datetime, timedelta
import pandas as pd


def setup_logging(level: str = "INFO", log_file: Optional[str] = None) -> logging.Logger:
    """Setup logging configuration"""
    logger = logging.getLogger("amazon_scraper")
    logger.setLevel(getattr(logging, level.upper()))

    # Clear any existing handlers
    logger.handlers.clear()

    # Create formatter
    formatter = logging.Formatter(
        '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )

    # Console handler
    console_handler = logging.StreamHandler()
    console_handler.setFormatter(formatter)
    logger.addHandler(console_handler)

    # File handler if specified
    if log_file:
        try:
            file_handler = logging.FileHandler(log_file)
            file_handler.setFormatter(formatter)
            logger.addHandler(file_handler)
        except Exception as e:
            logger.warning(f"Could not create file handler: {e}")

    return logger


def validate_amazon_url(url: str) -> bool:
    """Validate if URL is a valid Amazon product URL"""
    if not url:
        return False

    try:
        parsed = urlparse(url)

        # Check if it's an Amazon domain
        amazon_domains = [
            'amazon.com', 'amazon.co.uk', 'amazon.ca', 'amazon.de',
            'amazon.fr', 'amazon.it', 'amazon.es', 'amazon.in',
            'amazon.co.jp', 'amazon.com.au', 'amazon.com.br'
        ]

        is_amazon = any(domain in parsed.netloc.lower() for domain in amazon_domains)

        # Check if it's a product page
        is_product = '/dp/' in url or '/gp/product/' in url

        return is_amazon and is_product

    except Exception:
        return False


def extract_asin_from_url(url: str) -> Optional[str]:
    """Extract ASIN from Amazon URL"""
    asin_pattern = r'/dp/([A-Z0-9]{10})'
    match = re.search(asin_pattern, url)
    return match.group(1) if match else None


def clean_price_string(price_str: str) -> Optional[float]:
    """Clean and convert price string to float"""
    if not price_str or price_str.upper() == 'N/A':
        return None

    # Remove currency symbols and common formatting
    cleaned = re.sub(r'[^\d.,]', '', price_str)

    # Handle different decimal separators
    if ',' in cleaned and '.' in cleaned:
        # Format like "1,234.56"
        cleaned = cleaned.replace(',', '')
    elif cleaned.count(',') == 1 and cleaned.index(',') > len(cleaned) - 4:
        # Format like "1234,56" (European style)
        cleaned = cleaned.replace(',', '.')

    try:
        return float(cleaned)
    except ValueError:
        return None


def clean_text(text: str, max_length: int = 1000) -> str:
    """Clean and format text for display/storage"""
    if not text or text.upper() == 'N/A':
        return "N/A"

    # Remove extra whitespace and newlines
    cleaned = re.sub(r'\s+', ' ', text.strip())

    # Remove HTML entities
    html_entities = {
        '&amp;': '&',
        '&lt;': '<',
        '&gt;': '>',
        '&quot;': '"',
        '&#39;': "'",
        '&nbsp;': ' '
    }

    for entity, char in html_entities.items():
        cleaned = cleaned.replace(entity, char)

    # Truncate if too long
    if len(cleaned) > max_length:
        cleaned = cleaned[:max_length] + "..."

    return cleaned


def format_rating(rating_str: str) -> str:
    """Format rating string consistently"""
    if not rating_str or rating_str.upper() == 'N/A':
        return "N/A"

    # Extract numeric rating
    rating_match = re.search(r'(\d\.?\d?)', rating_str)
    if rating_match:
        rating = float(rating_match.group(1))
        return f"{rating:.1f}"

    return "N/A"


def format_review_count(review_str: str) -> str:
    """Format review count consistently"""
    if not review_str or review_str.upper() == 'N/A':
        return "0"

    # Extract numeric count
    count_match = re.search(r'([\d,]+)', review_str.replace(',', ''))
    if count_match:
        return count_match.group(1)

    return "0"


def retry_with_backoff(max_retries: int = 3, backoff_factor: float = 2.0):
    """Decorator for retrying functions with exponential backoff"""
    def decorator(func: Callable) -> Callable:
        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            last_exception = None

            for attempt in range(max_retries + 1):
                try:
                    return func(*args, **kwargs)
                except Exception as e:
                    last_exception = e

                    if attempt == max_retries:
                        break

                    wait_time = backoff_factor ** attempt + random.uniform(0, 1)
                    time.sleep(wait_time)

            # Re-raise the last exception if all retries failed
            raise last_exception

        return wrapper
    return decorator


def rate_limit(calls_per_second: float = 1.0):
    """Decorator for rate limiting function calls"""
    min_interval = 1.0 / calls_per_second
    last_called = [0.0]

    def decorator(func: Callable) -> Callable:
        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            elapsed = time.time() - last_called[0]
            left_to_wait = min_interval - elapsed

            if left_to_wait > 0:
                time.sleep(left_to_wait)

            ret = func(*args, **kwargs)
            last_called[0] = time.time()
            return ret

        return wrapper
    return decorator


def sanitize_filename(filename: str) -> str:
    """Sanitize filename for cross-platform compatibility"""
    # Remove or replace invalid characters
    invalid_chars = '<>:"/\\|?*'
    for char in invalid_chars:
        filename = filename.replace(char, '_')

    # Remove leading/trailing dots and spaces
    filename = filename.strip('. ')

    # Limit length
    if len(filename) > 200:
        name, ext = filename.rsplit('.', 1) if '.' in filename else (filename, '')
        filename = name[:200 - len(ext) - 1] + ('.' + ext if ext else '')

    return filename or 'unnamed'


def format_timestamp(dt: Optional[datetime] = None) -> str:
    """Format timestamp for display"""
    if dt is None:
        dt = datetime.now()
    return dt.strftime('%Y-%m-%d %H:%M:%S')


def parse_timestamp(timestamp_str: str) -> Optional[datetime]:
    """Parse timestamp string"""
    formats = [
        '%Y-%m-%d %H:%M:%S',
        '%Y-%m-%d %H:%M',
        '%Y-%m-%d',
        '%m/%d/%Y %H:%M:%S',
        '%m/%d/%Y'
    ]

    for fmt in formats:
        try:
            return datetime.strptime(timestamp_str, fmt)
        except ValueError:
            continue

    return None


def calculate_scraping_stats(data: pd.DataFrame) -> Dict[str, Any]:
    """Calculate statistics from scraped data"""
    if data.empty:
        return {
            'total_products': 0,
            'success_rate': 0,
            'avg_price': 0,
            'avg_rating': 0,
            'price_range': (0, 0),
            'rating_distribution': {},
            'top_brands': []
        }

    stats = {
        'total_products': len(data),
        'success_rate': 100.0  # Assume all successful if in DataFrame
    }

    # Price statistics
    if 'price' in data.columns:
        prices = data['price'].apply(clean_price_string).dropna()
        if not prices.empty:
            stats['avg_price'] = prices.mean()
            stats['price_range'] = (prices.min(), prices.max())
        else:
            stats['avg_price'] = 0
            stats['price_range'] = (0, 0)

    # Rating statistics
    if 'rating' in data.columns:
        ratings = data['rating'].apply(lambda x: clean_price_string(str(x))).dropna()
        if not ratings.empty:
            stats['avg_rating'] = ratings.mean()

            # Rating distribution
            rating_bins = [0, 1, 2, 3, 4, 5]
            rating_dist = pd.cut(ratings, bins=rating_bins, labels=['1', '2', '3', '4', '5'])
            stats['rating_distribution'] = rating_dist.value_counts().to_dict()
        else:
            stats['avg_rating'] = 0
            stats['rating_distribution'] = {}

    # Brand statistics
    if 'brand' in data.columns:
        brands = data['brand'][data['brand'] != 'N/A'].value_counts()
        stats['top_brands'] = brands.head(5).to_dict()
    else:
        stats['top_brands'] = {}

    return stats


def detect_product_type(title: str) -> str:
    """Detect product type from title"""
    if not title or title.upper() == 'N/A':
        return "Unknown"

    title_lower = title.lower()

    categories = {
        'Electronics': ['phone', 'laptop', 'tablet', 'camera', 'headphone', 'speaker', 'tv', 'monitor'],
        'Books': ['book', 'novel', 'textbook', 'ebook', 'paperback', 'hardcover'],
        'Clothing': ['shirt', 'pants', 'dress', 'jacket', 'shoes', 'boots', 'hat', 'clothing'],
        'Home & Kitchen': ['kitchen', 'cookware', 'furniture', 'decor', 'bedding', 'towel'],
        'Beauty': ['makeup', 'skincare', 'perfume', 'cosmetic', 'beauty', 'lotion'],
        'Sports': ['fitness', 'exercise', 'sports', 'outdoor', 'gym', 'athletic'],
        'Toys': ['toy', 'game', 'puzzle', 'doll', 'action figure', 'board game']
    }

    for category, keywords in categories.items():
        if any(keyword in title_lower for keyword in keywords):
            return category

    return "Other"


def generate_export_filename(table_name: str, format: str = 'xlsx', include_timestamp: bool = True) -> str:
    """Generate filename for export"""
    sanitized_name = sanitize_filename(table_name)

    if include_timestamp:
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        filename = f"{sanitized_name}_{timestamp}.{format}"
    else:
        filename = f"{sanitized_name}.{format}"

    return filename


def chunk_list(lst: List[Any], chunk_size: int) -> List[List[Any]]:
    """Split list into chunks of specified size"""
    for i in range(0, len(lst), chunk_size):
        yield lst[i:i + chunk_size]


def is_valid_email(email: str) -> bool:
    """Basic email validation"""
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return bool(re.match(pattern, email))


def truncate_string(text: str, max_length: int, suffix: str = "...") -> str:
    """Truncate string to maximum length with suffix"""
    if len(text) <= max_length:
        return text
    return text[:max_length - len(suffix)] + suffix


def safe_cast(value: Any, target_type: type, default: Any = None) -> Any:
    """Safely cast value to target type"""
    try:
        return target_type(value)
    except (ValueError, TypeError):
        return default


def remove_duplicates_preserve_order(lst: List[Any]) -> List[Any]:
    """Remove duplicates from list while preserving order"""
    seen = set()
    result = []
    for item in lst:
        if item not in seen:
            seen.add(item)
            result.append(item)
    return result