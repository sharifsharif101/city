import logging
from datetime import datetime
from pathlib import Path
import pandas as pd

logger = logging.getLogger(__name__)

def export_to_excel(properties_data: list):
    """
    تصدير قائمة العقارات إلى ملف Excel.

    :param properties_data: قائمة من بيانات العقارات (كـ sqlite3.Row أو قواميس).
    """
    if not properties_data:
        logger.warning("⚠️  لا توجد بيانات لتصديرها إلى Excel.")
        return

    try:
        logger.info("🔄 جاري تحويل البيانات إلى DataFrame للبدء في التصدير...")
        df = pd.DataFrame(properties_data)

        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        filename = f"عقار_ستي_{timestamp}.xlsx"
        
        output_dir = Path('output')
        output_dir.mkdir(exist_ok=True)
        filepath = output_dir / filename

        df.to_excel(filepath, index=False, engine='openpyxl')
        logger.info(f"✓ تم تصدير البيانات بنجاح إلى ملف: {filepath}")

    except Exception as e:
        logger.error(f"✗ حدث خطأ أثناء تصدير البيانات إلى Excel: {e}", exc_info=True)