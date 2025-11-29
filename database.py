"""
التعامل مع قاعدة بيانات SQLite
"""

import sqlite3
import logging
from datetime import datetime
from config import DATABASE_FILE

logger = logging.getLogger(__name__)

class Database:
    def __init__(self, db_file=DATABASE_FILE):
        self.db_file = db_file
        self.conn = None
        self.create_tables()
    
    def connect(self):
        """الاتصال بقاعدة البيانات"""
        try:
            self.conn = sqlite3.connect(self.db_file)
            self.conn.row_factory = sqlite3.Row
            logger.info(f"✓ تم الاتصال بقاعدة البيانات: {self.db_file}")
            return self.conn
        except sqlite3.Error as e:
            logger.error(f"✗ خطأ في الاتصال بقاعدة البيانات: {e}")
            return None
    
    def create_tables(self):
        """إنشاء الجداول إذا لم تكن موجودة"""
        if self.conn is None:
            self.connect()
        
        cursor = self.conn.cursor()
        
        # جدول العقارات
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS properties (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                property_id INTEGER UNIQUE NOT NULL,
                title TEXT NOT NULL,
                property_type TEXT,
                city TEXT,
                district TEXT,
                price TEXT,
                area TEXT,
                rooms TEXT,
                age TEXT,
                purpose TEXT,
                description TEXT,
                image_url TEXT,
                property_url TEXT UNIQUE,
                advertiser_name TEXT,
                phone TEXT,
                publish_date TEXT,
                source_page TEXT,
                scraped_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # جدول السجلات
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS scrape_logs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                page_url TEXT,
                total_cards INTEGER,
                successful INTEGER,
                failed INTEGER,
                skipped INTEGER,
                scraped_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        self.conn.commit()
        logger.info("✓ تم إنشاء الجداول بنجاح")
    
    def property_exists(self, property_id):
        """التحقق من وجود العقار في قاعدة البيانات"""
        if self.conn is None:
            self.connect()
        
        cursor = self.conn.cursor()
        cursor.execute('SELECT id FROM properties WHERE property_id = ?', (property_id,))
        result = cursor.fetchone()
        return result is not None
    
    def insert_property(self, data):
        """إدراج عقار جديد في قاعدة البيانات"""
        if self.conn is None:
            self.connect()
        
        try:
            cursor = self.conn.cursor()
            cursor.execute('''
                INSERT INTO properties (
                    property_id, title, property_type, city, district, price,
                    area, rooms, age, purpose, description, image_url,
                    property_url, advertiser_name, phone, publish_date, source_page
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (
                data.get('property_id'),
                data.get('title'),
                data.get('property_type'),
                data.get('city'),
                data.get('district'),
                data.get('price'),
                data.get('area'),
                data.get('rooms'),
                data.get('age'),
                data.get('purpose'),
                data.get('description'),
                data.get('image_url'),
                data.get('property_url'),
                data.get('advertiser_name'),
                data.get('phone'),
                data.get('publish_date'),
                data.get('source_page')
            ))
            self.conn.commit()
            logger.info(f"✓ تم حفظ العقار: {data.get('title')}")
            return True
        except sqlite3.IntegrityError as e:
            logger.warning(f"⚠ العقار موجود بالفعل: {data.get('property_id')}")
            return False
        except Exception as e:
            logger.error(f"✗ خطأ في حفظ العقار: {e}")
            return False
    
    def update_property(self, property_id, data):
        """تحديث بيانات عقار موجود"""
        if self.conn is None:
            self.connect()
        
        try:
            cursor = self.conn.cursor()
            updates = []
            values = []
            
            for key, value in data.items():
                updates.append(f"{key} = ?")
                values.append(value)
            
            values.append(property_id)
            
            query = f"UPDATE properties SET {', '.join(updates)}, updated_at = CURRENT_TIMESTAMP WHERE property_id = ?"
            cursor.execute(query, values)
            self.conn.commit()
            logger.info(f"✓ تم تحديث العقار: {property_id}")
            return True
        except Exception as e:
            logger.error(f"✗ خطأ في تحديث العقار: {e}")
            return False
    
    def get_all_properties(self):
        """الحصول على جميع العقارات"""
        try:
            if self.conn is None:
                self.connect()
            
            cursor = self.conn.cursor()
            cursor.execute('SELECT * FROM properties')
            rows = cursor.fetchall()
            columns = [description[0] for description in cursor.description]
            return [dict(zip(columns, row)) for row in rows]
        except Exception as e:
            logger.error(f"✗ فشل في جلب جميع العقارات: {e}", exc_info=True)
            return []
    
    def get_property_count(self):
        """الحصول على عدد العقارات المخزنة"""
        if self.conn is None:
            self.connect()
        
        cursor = self.conn.cursor()
        cursor.execute('SELECT COUNT(*) FROM properties')
        return cursor.fetchone()[0]
    
    def log_scrape(self, page_url, total, successful, failed, skipped):
        """تسجيل عملية الـ Scraping"""
        if self.conn is None:
            self.connect()
        
        try:
            cursor = self.conn.cursor()
            cursor.execute('''
                INSERT INTO scrape_logs (page_url, total_cards, successful, failed, skipped)
                VALUES (?, ?, ?, ?, ?)
            ''', (page_url, total, successful, failed, skipped))
            self.conn.commit()
            logger.info(f"✓ تم تسجيل النتائج للصفحة: {page_url}")
        except Exception as e:
            logger.error(f"✗ خطأ في تسجيل النتائج: {e}")
    
    def close(self):
        """إغلاق الاتصال بقاعدة البيانات"""
        if self.conn:
            self.conn.close()
            logger.info("✓ تم إغلاق قاعدة البيانات")

# إنشاء instance من قاعدة البيانات
db = Database()