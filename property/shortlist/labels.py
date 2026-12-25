"""Fictional property text for a three-script retrieval test."""
LANGUAGES = ("en", "fa", "ar")
SUBJECTS = ("roof", "kitchen", "listing")
SCRIPTS = ("ascii", "arabic", "persian")
SETS = dict(zip(SCRIPTS, ("0123456789", "٠١٢٣٤٥٦٧٨٩", "۰۱۲۳۴۵۶۷۸۹")))
IDS = range(100, 1000)
PATTERNS = {
    "en": ("Property {} · Roof photo", "Property {} · Kitchen photo", "Listing {}"),
    "fa": ("ملک {} · عکس پشت‌بام", "ملک {} · عکس آشپزخانه", "آگهی {}"),
    "ar": ("العقار {} · صورة السطح", "العقار {} · صورة المطبخ", "الإعلان {}"),
}


def digits(n, script):
    if type(n) is not int or n not in IDS or script not in SCRIPTS:
        raise ValueError("Unknown property or digit set")
    return str(n).translate(str.maketrans(SETS["ascii"], SETS[script]))


def label(lang, subject, script, n):
    return PATTERNS[lang][SUBJECTS.index(subject)].format(digits(n, script))


def texts(lang):
    return [label(lang, t, s, n) for t in SUBJECTS for s in SCRIPTS for n in IDS]
