"""
برنامج استخراج البيانات من موقع عقار ستي
البرنامج الرئيسي
"""

import logging
import sys
from datetime import datetime
from pathlib import Path

from config import BASE_URL, PAGES_TO_SCRAPE, LOGIN_REQUIRED
from auth import auth_manager
from database import db
from exporter import export_to_excel
from scraper_engine import scraper

# تكوين السجلات
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('scraper.log', encoding='utf-8'),
        logging.StreamHandler(sys.stdout)
    ]
)
logger = logging.getLogger(__name__)

def print_header():
    """طباعة رأس البرنامج"""
    print("\n" + "="*60)
    print("🏠 برنامج استخراج بيانات العقارات من عقار ستي")
    print("="*60)
    print(f"⏰ وقت البدء: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("="*60 + "\n")

def print_footer(total_results):
    """طباعة ملخص النتائج"""
    print("\n" + "="*60)
    print("📊 ملخص النتائج:")
    print("="*60)
    
    total_successful = sum(r['successful'] for r in total_results)
    total_failed = sum(r['failed'] for r in total_results)
    total_skipped = sum(r['skipped'] for r in total_results)
    total_cards = sum(r['total'] for r in total_results)
    
    print(f"✓ إجمالي البطاقات المعالجة: {total_cards}")
    print(f"✓ تم حفظها بنجاح: {total_successful}")
    print(f"✗ فشلت: {total_failed}")
    print(f"⏭️  تم تخطيها (موجودة): {total_skipped}")
    print(f"\n📦 إجمالي العقارات في قاعدة البيانات: {db.get_property_count()}")
    print("="*60)
    print(f"⏰ وقت الانتهاء: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("="*60 + "\n")

def main():
    """البرنامج الرئيسي"""
    try:
        print_header()
        
        # الخطوة 1: التحقق من الـ Cookies والمصادقة
        logger.info("🔐 جاري التحقق من المصادقة...")
        cookies = auth_manager.get_cookies(BASE_URL)
        
        if not cookies:
            logger.error("✗ لم يتمكن من الحصول على الـ Cookies")
            return False
        
        # الخطوة 2: تهيئة المسحوب
        logger.info("\n🚀 جاري تهيئة محرك الـ Scraping...")
        if not scraper.initialize_driver():
            logger.error("✗ فشل تهيئة المتصفح")
            return False
        
        # إضافة الـ Cookies إلى المتصفح (اختياري - في حالة الحاجة لتسجيل دخول)
        if LOGIN_REQUIRED and cookies:
            scraper.add_cookies_to_driver(cookies)
        
        # الخطوة 3: البدء في استخراج البيانات
        logger.info("\n📥 جاري استخراج البيانات من الصفحات...")
        total_results = []
        session_properties = [] # قائمة لتخزين عقارات الجلسة الحالية فقط
        
        for page_url in PAGES_TO_SCRAPE:
            results = scraper.scrape_page(page_url, session_properties)
            total_results.append(results)
        
        # الخطوة 4: طباعة النتائج
        print_footer(total_results)
        
        # الخطوة 5: تصدير البيانات إلى Excel
        logger.info("\n📄 جاري تجهيز البيانات الجديدة للتصدير إلى Excel...")
        if session_properties:
            export_to_excel(session_properties)
        else:
            logger.warning("⚠️ لم يتم العثور على عقارات جديدة في هذه الجلسة للتصدير.")
            
        logger.info("✓ انتهى البرنامج بنجاح!")
        return True
    
    except KeyboardInterrupt:
        logger.warning("\n⚠️  تم إيقاف البرنامج من قبل المستخدم")
        return False
    
    except Exception as e:
        logger.error(f"✗ حدث خطأ غير متوقع: {e}", exc_info=True)
        return False
    
    finally:
        # تنظيف الموارد
        logger.info("\n🧹 جاري تنظيف الموارد...")
        scraper.close()
        db.close()

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)