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
    "mof.gov.sa",      # وزارة المالية
    "moj.gov.sa",      # وزارة العدل
    "mcit.gov.sa",     # وزارة الاتصالات وتقنية المعلومات
    "haj.gov.sa",      # وزارة الحج والعمرة
    "zatca.gov.sa",    # هيئة الزكاة والضريبة والجمارك
    "gosi.gov.sa",     # المؤسسة العامة للتأمينات الاجتماعية
    "gaca.gov.sa",     # الهيئة العامة للطيران المدني
    "cst.gov.sa",      # هيئة الاتصالات والفضاء والتقنية
    "vision2030.gov.sa",  # رؤية 2030
]

SAUDI_MEDIA = [
    "arabnews.com",
    "okaz.com.sa",
    "alriyadh.com",
    "aawsat.com",
    "alarabiya.net",
    "alekhbariya.net",     # الإخبارية السعودية
    "alyaum.com",          # اليوم
    "al-madina.com",       # المدينة
    "alwatan.com.sa",      # الوطن
    "sabq.org",            # سبق
    "aleqt.com",           # الاقتصادية
    "argaam.com",          # أرقام
    "saudigazette.com.sa", # Saudi Gazette
]

GULF_AGENCIES = [
    "wam.ae",          # الإمارات
    "kuna.net.kw",     # الكويت
    "qna.org.qa",      # قطر
    "bna.bh",          # البحرين
    "omannews.gov.om", # عُمان
]

GULF_MEDIA = [
    "alkhaleej.ae",          # الخليج (الإمارات)
    "alittihad.ae",          # الاتحاد (الإمارات)
    "thenationalnews.com",   # The National
    "gulfnews.com",          # Gulf News
    "khaleejtimes.com",      # Khaleej Times
    "alqabas.com",           # القبس (الكويت)
    "aljarida.com",          # الجريدة (الكويت)
    "thepeninsulaqatar.com", # The Peninsula (قطر)
    "raya.com",              # الراية (قطر)
    "omanobserver.om",       # Oman Observer
    "timesofoman.com",       # Times of Oman
    "alayam.com",            # الأيام (البحرين)
    "albiladpress.com",      # البلاد (البحرين)
]

ARAB_AGENCIES = [
    "petra.gov.jo",    # الأردن
    "mena.org.eg",     # مصر
]

ARAB_MEDIA = [
    "ahram.org.eg",          # الأهرام
    "almasryalyoum.com",     # المصري اليوم
    "alghad.com",            # الغد (الأردن)
    "jordantimes.com",       # Jordan Times
    "skynewsarabia.com",     # سكاي نيوز عربية
    "independentarabia.com", # إندبندنت عربية
]

INTERNATIONAL = [
    "aljazeera.net",
    "france24.com",
    "who.int",
    "un.org",
    "dw.com",          # DW
    "aa.com.tr",       # وكالة الأناضول
    "theguardian.com",
    "cnn.com",
    "imf.org",         # صندوق النقد الدولي
    "worldbank.org",   # البنك الدولي
]

FACT_CHECKERS = [
    "fatabyyano.net",     # فتبينوا
    "misbar.com",         # مسبار
    "factcheck.afp.com",  # AFP Fact Check
    "snopes.com",         # Snopes
]

ALLOWED_DOMAINS = (
    SAUDI_OFFICIAL + SAUDI_MEDIA + GULF_AGENCIES + GULF_MEDIA
    + ARAB_AGENCIES + ARAB_MEDIA + INTERNATIONAL + FACT_CHECKERS
)
