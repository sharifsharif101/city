"""
إعدادات المشروع
"""

# الموقع الأساسي
BASE_URL = "https://www.aqarcity.net"
MAIN_PAGE_URL = "https://www.aqarcity.net/"

# روابط الصفحات المراد استخراج البيانات منها
PAGES_TO_SCRAPE = [
    "https://www.aqarcity.net/",

]

# مسارات حفظ الملفات
COOKIES_FILE = "cookies.json"
DATABASE_FILE = "properties.db"

# معلومات تسجيل الدخول (اختياري - إذا كان الموقع يتطلب تسجيل دخول)
LOGIN_URL = "https://www.aqarcity.net/users/login/"
LOGIN_REQUIRED = False  # غير إلى True إذا كان تسجيل الدخول مطلوباً

# CSS Selectors
SELECTORS = {
    # البطاقات
    'card': 'div.job-listing',
    
    # معرّف فريد (من بيانات البطاقة في الصفحة الرئيسية)
    'property_id': 'span.fav-icon::attr(data-item-id)',
    
    # العنوان
    'title': 'h3.job-listing-title a::text',
    
    # الرابط
    'url': 'div.job-listing-company-logo a::attr(href)',
    
    # الصورة
    'image': 'div.job-listing-company-logo img::attr(src)',
    
    # نوع العقار
    'property_type': 'ul.prop_detail li.text-primary a::text',
    
    # المدينة
    'city': 'ul.prop_detail li.float-left__ a:nth-child(1)::text',
    
    # الحي
    'district': 'ul.prop_detail li.float-left__ a:nth-child(2)::text',
    
    # السعر
    'price': 'span.badge.badge-info::text',
}

# CSS Selectors لصفحة التفاصيل
DETAIL_SELECTORS = {
    # رقم الإعلان
    'ad_id': 'span:contains("رقم الإعلان") + h5::text',
    
    # المساحة
    'area': 'div.property_infos_card_item:contains("مساحة العقار") .property_infos_card_item_value:nth-child(2)::text',
    
    # عدد الغرف
    'rooms': 'div.property_infos_card_item:contains("عدد الغرف") .property_infos_card_item_value:nth-child(2)::text',
    
    # العمر
    'age': 'div.property_infos_card_item:contains("عمر العقار") .property_infos_card_item_value:nth-child(2)::text',
    
    # الغرض (بيع/إيجار)
    'purpose': 'div.property_infos_card_item:contains("غرض الإعلان") .property_infos_card_item_value:nth-child(2)::text',
    
    # الوصف
    'description': 'div.descriptionProperty::text',
    
    # رقم الهاتف
    'phone': 'a[href^="tel:"]::attr(href)',
    
    # اسم المعلن
    'advertiser_name': 'h2.button a::text',
    
    # تاريخ النشر
    'publish_date': 'span:contains("تاريخ النشر") + h5::text',
}

# إعدادات المتصفح
BROWSER_OPTIONS = {
    'headless': False,  # عرض المتصفح عند تسجيل الدخول
    'no-sandbox': True,
    'disable-dev-shm-usage': True,
}

# المدة الزمنية للانتظار (بالثواني)
WAIT_TIME = 10
TIMEOUT = 30

# حد أقصى لعدد الإعادات
MAX_RETRIES = 3
RETRY_DELAY = 2

# عدد المحاولات قبل تجاوز البطاقة
MAX_ATTEMPTS_PER_CARD = 2

print("✓ تم تحميل الإعدادات بنجاح")