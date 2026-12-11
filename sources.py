"""القائمة البيضاء للمصادر الموثوقة.

يمرَّر هذا الحقل إلى أداة البحث (allowed_domains) فيصبح شرط
"المصادر الموثوقة فقط" قيداً تقنياً فعلياً وليس مجرد طلب في البرومبت.
"""

SAUDI_OFFICIAL = [
    "spa.gov.sa",      # وكالة الأنباء السعودية
    "my.gov.sa",       # البوابة الوطنية الموحدة
    "moh.gov.sa",      # وزارة الصحة
    "moi.gov.sa",      # وزارة الداخلية
    "mc.gov.sa",       # وزارة الإعلام
    "hrsd.gov.sa",     # وزارة الموارد البشرية والتنمية الاجتماعية
    "moe.gov.sa",      # وزارة التعليم
    "sfda.gov.sa",     # هيئة الغذاء والدواء
    "stats.gov.sa",    # الهيئة العامة للإحصاء
    "sama.gov.sa",     # البنك المركزي السعودي
    "ncm.gov.sa",      # المركز الوطني للأرصاد
]

SAUDI_MEDIA = [
    "arabnews.com",
    "okaz.com.sa",
    "alriyadh.com",
    "aawsat.com",
    "alarabiya.net",
]

GULF_AGENCIES = [
    "wam.ae",          # الإمارات
    "kuna.net.kw",     # الكويت
    "qna.org.qa",      # قطر
    "bna.bh",          # البحرين
    "omannews.gov.om", # عُمان
]

ARAB_AGENCIES = [
    "petra.gov.jo",    # الأردن
    "mena.org.eg",     # مصر
]

INTERNATIONAL = [
    "reuters.com",
    "apnews.com",
    "bbc.com",
    "aljazeera.net",
    "france24.com",
    "who.int",
    "un.org",
]

FACT_CHECKERS = [
    "fatabyyano.net",  # فتبينوا
    "misbar.com",      # مسبار
]

ALLOWED_DOMAINS = (
    SAUDI_OFFICIAL + SAUDI_MEDIA + GULF_AGENCIES
    + ARAB_AGENCIES + INTERNATIONAL + FACT_CHECKERS
)
