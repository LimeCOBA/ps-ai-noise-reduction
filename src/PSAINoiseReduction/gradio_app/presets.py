NOISE_TYPES = [
    ("auto", "Авто"),
    ("film_grain", "Зернистость плёнки"),
    ("digital_camera", "Шум цифровой камеры"),
    ("analog_tv", "Аналоговое ТВ"),
]

QUALITY_LEVELS = [
    ("fast", "Быстро"),
    ("balanced", "Баланс"),
    ("high", "Качество"),
]

PRESETS = {
    "Стандарт": ("auto", "balanced", 0.5),
    "Быстрый предпросмотр": ("auto", "fast", 0.4),
    "Ночная съёмка (шум камеры)": ("digital_camera", "high", 0.7),
    "Плёночное зерно": ("film_grain", "balanced", 0.6),
    "Аналоговое ТВ": ("analog_tv", "balanced", 0.8),
}
