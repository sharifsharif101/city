"""
محرك الـ Scraping الرئيسي
"""

import logging
import time
from typing import List, Dict, Optional
import requests
from bs4 import BeautifulSoup
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.options import Options
import re

from config import (
    BASE_URL, SELECTORS, DETAIL_SELECTORS, 
    WAIT_TIME, TIMEOUT, MAX_RETRIES, RETRY_DELAY, 
    BROWSER_OPTIONS
)
from database import db
from auth import auth_manager

logger = logging.getLogger(__name__)

class PropertyScraper:
    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        })
        self.driver = None
    
    def initialize_driver(self):
        """تهيئة متصفح Selenium"""
        try:
            chrome_options = Options()
            chrome_options.add_argument("--start-maximized")
            
            if BROWSER_OPTIONS.get('headless', True):
                chrome_options.add_argument("--headless")
            
            if BROWSER_OPTIONS.get('no-sandbox'):
                chrome_options.add_argument("--no-sandbox")
            
            if BROWSER_OPTIONS.get('disable-dev-shm-usage'):
                chrome_options.add_argument("--disable-dev-shm-usage")
            
            self.driver = webdriver.Chrome(options=chrome_options)
            logger.info("✓ تم تهيئة المتصفح")
            return True
        except Exception as e:
            logger.error(f"✗ خطأ في تهيئة المتصفح: {e}")
            return False
    
    def add_cookies_to_driver(self, cookies):
        """إضافة الـ Cookies إلى المتصفح"""
        try:
            for name, value in cookies.items():
                self.driver.add_cookie({'name': name, 'value': value})
            logger.info("✓ تم إضافة الـ Cookies إلى المتصفح")
            return True
        except Exception as e:
            logger.warning(f"⚠ لم يتمكن من إضافة جميع الـ Cookies: {e}")
            return False
    
    def fetch_page(self, url: str, use_selenium: bool = False) -> Optional[str]:
        """جلب محتوى الصفحة"""
        for attempt in range(MAX_RETRIES):
            try:
                if use_selenium and self.driver:
                    self.driver.get(url)
                    WebDriverWait(self.driver, WAIT_TIME).until(
                        EC.presence_of_all_elements_located((By.CLASS_NAME, "job-listing"))
                    )
                    return self.driver.page_source
                else:
                    response = self.session.get(url, timeout=TIMEOUT)
                    response.raise_for_status()
                    return response.text
            except Exception as e:
                logger.warning(f"⚠ محاولة {attempt + 1}/{MAX_RETRIES} فشلت: {e}")
                if attempt < MAX_RETRIES - 1:
                    time.sleep(RETRY_DELAY)
        
        logger.error(f"✗ فشل جلب الصفحة: {url}")
        return None
    
    def extract_cards(self, html: str) -> List:
        """استخراج البطاقات من الصفحة"""
        try:
            soup = BeautifulSoup(html, 'html.parser')
            cards = soup.select(SELECTORS['card'])
            logger.info(f"✓ تم العثور على {len(cards)} بطاقة")
            return cards
        except Exception as e:
            logger.error(f"✗ خطأ في استخراج البطاقات: {e}")
            return []
    
    def extract_card_data(self, card, page_url: str) -> Optional[Dict]:
        """استخراج البيانات من بطاقة واحدة"""
        try:
            data = {}
            
            # استخراج المعرف الفريد
            property_id_elem = card.select_one('span.fav-icon')
            if property_id_elem:
                data['property_id'] = property_id_elem.get('data-item-id')
            else:
                logger.warning("⚠ لم يتم العثور على معرف العقار")
                return None
            
            # العنوان
            title_elem = card.select_one('h3.job-listing-title a')
            data['title'] = title_elem.get_text(strip=True) if title_elem else "N/A"
            
            # الرابط
            link_elem = card.select_one('div.job-listing-company-logo a')
            data['property_url'] = link_elem.get('href') if link_elem else "N/A"
            
            # الصورة
            img_elem = card.select_one('div.job-listing-company-logo img')
            data['image_url'] = img_elem.get('src') if img_elem else "N/A"
            
            # نوع العقار
            type_elem = card.select_one('ul.prop_detail li.text-primary a')
            data['property_type'] = type_elem.get_text(strip=True) if type_elem else "N/A"
            
            # المدينة والحي
            location_elems = card.select('ul.prop_detail li.float-left__ a')
            if len(location_elems) >= 2:
                data['city'] = location_elems[0].get_text(strip=True)
                data['district'] = location_elems[1].get_text(strip=True).replace('،', '')
            else:
                data['city'] = "N/A"
                data['district'] = "N/A"
            
            # السعر
            price_elem = card.select_one('span.badge.badge-info')
            if price_elem:
                price_text = price_elem.get_text(strip=True)
                # تنظيف النص من الرموز الإضافية
                data['price'] = price_text
            else:
                data['price'] = "N/A"
            
            # مصدر الصفحة
            data['source_page'] = page_url
            
            return data
        
        except Exception as e:
            logger.error(f"✗ خطأ في استخراج بيانات البطاقة: {e}")
            return None
    
    def extract_detail_data(self, property_url: str) -> Optional[Dict]:
        """استخراج البيانات التفصيلية من صفحة العقار"""
        try:
            # استخدام Selenium لجلب الصفحة والتفاعل معها
            html = self.fetch_page(property_url, use_selenium=True)
            if not html:
                return None
            
            soup = BeautifulSoup(html, 'html.parser')
            detail_data = {}
            
            # --- استخراج رقم الهاتف (الطريقة الجديدة) ---
            phone = "N/A"
            try:
                # 1. البحث عن زر "اتصال" والضغط عليه
                call_button = self.driver.find_element(By.CSS_SELECTOR, 'a.btnAdsCall')
                call_button.click()
                logger.info("✓ تم الضغط على زر 'اتصال' لإظهار الرقم.")
                
                # 2. الانتظار حتى يظهر الرقم
                time.sleep(1) # انتظر ثانية واحدة
                
                # 3. استخراج الرقم من العنصر الذي يظهر
                phone_element = self.driver.find_element(By.CSS_SELECTOR, 'ul.phoneAdsView a[href^="tel:"]')
                phone_href = phone_element.get_attribute('href')
                if phone_href:
                    phone = phone_href.replace('tel:', '').strip()
                    logger.info(f"✓ تم استخراج رقم الهاتف بنجاح: {phone}")

            except Exception as click_error:
                logger.warning(f"⚠ لم يتم العثور على زر 'اتصال' أو حدث خطأ أثناء الضغط: {click_error}")
                # كخطة بديلة، نحاول قراءة الرقم من `data-last`
                call_button_soup = soup.select_one('a.btnAdsCall')
                if call_button_soup and call_button_soup.has_attr('data-last'):
                    phone = call_button_soup['data-last'].replace('tel:', '').strip()
                    logger.info(f"✓ تم استخراج رقم الهاتف من 'data-last': {phone}")

            detail_data['phone'] = phone
            
            # اسم المعلن
            advertiser_elem = soup.select_one('h2.button a')
            detail_data['advertiser_name'] = advertiser_elem.get_text(strip=True) if advertiser_elem else "N/A"
            
            return detail_data
        
        except Exception as e:
            logger.error(f"✗ خطأ في استخراج البيانات التفصيلية: {e}")
            return None
    
    def scrape_page(self, page_url: str, session_properties: list) -> Dict:
        """استخراج البيانات من صفحة كاملة"""
        logger.info(f"\n{'='*50}")
        logger.info(f"جاري معالجة الصفحة: {page_url}")
        logger.info(f"{'='*50}")
        
        html = self.fetch_page(page_url)
        if not html:
            return {'total': 0, 'successful': 0, 'failed': 0, 'skipped': 0}
        
        cards = self.extract_cards(html)
        results = {'total': len(cards), 'successful': 0, 'failed': 0, 'skipped': 0}
        
        for idx, card in enumerate(cards, 1):
            logger.info(f"\n📍 معالجة البطاقة {idx}/{len(cards)}")
            
            # استخراج البيانات الأساسية
            card_data = self.extract_card_data(card, page_url)
            if not card_data:
                results['failed'] += 1
                continue
            
            # التحقق من وجود العقار
            if db.property_exists(card_data['property_id']):
                logger.info(f"⏭️  تخطي - العقار موجود بالفعل: {card_data['property_id']}")
                results['skipped'] += 1
                continue
            
            # استخراج البيانات التفصيلية
            detail_data = self.extract_detail_data(card_data['property_url'])
            if detail_data:
                card_data.update(detail_data)
            
            # حفظ في قاعدة البيانات
            if db.insert_property(card_data):
                results['successful'] += 1
                session_properties.append(card_data) # إضافة العقار الجديد إلى قائمة الجلسة
                logger.info(f"✓ تم حفظ: {card_data['title']}")
                logger.info(f"  🏠 النوع: {card_data.get('property_type', 'N/A')}")
                logger.info(f"  📍 الموقع: {card_data.get('city', 'N/A')} - {card_data.get('district', 'N/A')}")
                logger.info(f"  💰 السعر: {card_data.get('price', 'N/A')}")
            else:
                results['failed'] += 1
            
            # انتظر قليلاً بين الطلبات
            time.sleep(1)
        
        # تسجيل النتائج
        db.log_scrape(page_url, results['total'], results['successful'], results['failed'], results['skipped'])
        
        return results
    
    def close(self):
        """إغلاق الاتصالات"""
        if self.driver:
            self.driver.quit()
        logger.info("✓ تم إغلاق المتصفح")

# إنشاء instance من المسحوب
scraper = PropertyScraper()