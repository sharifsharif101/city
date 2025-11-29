"""
التعامل مع المصادقة وحفظ الـ Cookies
"""

import json
import logging
import os
from pathlib import Path
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.options import Options
from config import COOKIES_FILE, LOGIN_URL, BROWSER_OPTIONS, WAIT_TIME

logger = logging.getLogger(__name__)

class AuthManager:
    def __init__(self):
        self.cookies_file = COOKIES_FILE
        self.driver = None
    
    def cookies_exist(self):
        """التحقق من وجود ملف الـ Cookies"""
        return os.path.exists(self.cookies_file)
    
    def load_cookies(self):
        """تحميل الـ Cookies من الملف"""
        try:
            with open(self.cookies_file, 'r', encoding='utf-8') as f:
                cookies = json.load(f)
            logger.info(f"✓ تم تحميل الـ Cookies من {self.cookies_file}")
            return cookies
        except Exception as e:
            logger.error(f"✗ خطأ في تحميل الـ Cookies: {e}")
            return None
    
    def save_cookies(self, cookies):
        """حفظ الـ Cookies في ملف"""
        try:
            with open(self.cookies_file, 'w', encoding='utf-8') as f:
                json.dump(cookies, f, ensure_ascii=False, indent=2)
            logger.info(f"✓ تم حفظ الـ Cookies في {self.cookies_file}")
            return True
        except Exception as e:
            logger.error(f"✗ خطأ في حفظ الـ Cookies: {e}")
            return False
    
    def manual_login(self, base_url):
        """تسجيل دخول يدوي عبر المتصفح"""
        logger.info("🔐 جاري فتح المتصفح لتسجيل الدخول اليدوي...")
        
        chrome_options = Options()
        
        # تكوين الخيارات
        if not BROWSER_OPTIONS.get('headless', False):
            # عرض المتصفح
            pass
        else:
            chrome_options.add_argument("--headless")
        
        if BROWSER_OPTIONS.get('no-sandbox'):
            chrome_options.add_argument("--no-sandbox")
        
        if BROWSER_OPTIONS.get('disable-dev-shm-usage'):
            chrome_options.add_argument("--disable-dev-shm-usage")
        
        try:
            self.driver = webdriver.Chrome(options=chrome_options)
            self.driver.get(base_url)
            
            logger.info("✓ تم فتح المتصفح")
            logger.info("📝 الرجاء تسجيل الدخول يدويًا في المتصفح...")
            logger.info("⏳ بعد التسجيل، اضغط على Enter في Terminal للمتابعة...")
            
            # انتظر المستخدم
            input("\n👉 اضغط Enter بعد تسجيل الدخول بنجاح...\n")
            
            # احصل على الـ Cookies
            cookies = self.driver.get_cookies()
            
            # تحويل الـ Cookies إلى صيغة قابلة للحفظ
            cookies_dict = {cookie['name']: cookie['value'] for cookie in cookies}
            
            # حفظ الـ Cookies
            if self.save_cookies(cookies_dict):
                logger.info("✓ تم حفظ الـ Cookies بنجاح")
                return cookies_dict
            else:
                logger.error("✗ فشل حفظ الـ Cookies")
                return None
        
        except Exception as e:
            logger.error(f"✗ خطأ في تسجيل الدخول: {e}")
            return None
        
        finally:
            if self.driver:
                self.driver.quit()
                logger.info("✓ تم إغلاق المتصفح")
    
    def get_cookies(self, base_url):
        """الحصول على الـ Cookies - من الملف أو من تسجيل دخول جديد"""
        if self.cookies_exist():
            logger.info("🔍 جاري البحث عن الـ Cookies المحفوظة...")
            cookies = self.load_cookies()
            if cookies:
                logger.info("✓ تم استخدام الـ Cookies المحفوظة")
                return cookies
        
        logger.info("❌ لم يتم العثور على Cookies محفوظة")
        return self.manual_login(base_url)
    
    def add_cookies_to_session(self, session, cookies):
        """إضافة الـ Cookies إلى جلسة requests"""
        try:
            if cookies:
                session.cookies.update(cookies)
                logger.info("✓ تم إضافة الـ Cookies إلى الجلسة")
                return True
            return False
        except Exception as e:
            logger.error(f"✗ خطأ في إضافة الـ Cookies: {e}")
            return False

# إنشاء instance من مدير المصادقة
auth_manager = AuthManager()