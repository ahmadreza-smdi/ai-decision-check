"""Texts for a fixed follow-up to the property ID study."""
IDS = range(100, 1000)
LANGUAGES = ('en', 'fa', 'ar')
ORDER = ('roof', 'kitchen', 'balcony', 'bathroom', 'listing')
LABELS = {
    'en': ('Property {} · Roof photo', 'Property {} · Kitchen photo',
           'Property {} · Balcony photo', 'Property {} · Bathroom photo', 'Listing {}'),
    'fa': ('ملک {} · عکس پشت‌بام', 'ملک {} · عکس آشپزخانه',
           'ملک {} · عکس بالکن', 'ملک {} · عکس حمام', 'آگهی {}'),
    'ar': ('العقار {} · صورة السطح', 'العقار {} · صورة المطبخ',
           'العقار {} · صورة الشرفة', 'العقار {} · صورة الحمام', 'الإعلان {}'),
}

def texts(language):
    return [label.format(n) for label in LABELS[language] for n in IDS]
