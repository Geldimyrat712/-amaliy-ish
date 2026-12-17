"""Demo ma'lumotlar: kategoriyalar va taomlar (toza Python, Django'ga bog'liq emas)."""

RICE = [(238, 199, 96), (232, 124, 40), (122, 68, 36), (250, 236, 186)]
SOUP = [(226, 150, 60), (196, 98, 40), (110, 160, 70), (240, 210, 130)]
MEAT = [(150, 80, 40), (186, 108, 56), (110, 56, 30), (222, 160, 90)]
DOUGH = [(244, 226, 190), (226, 190, 130), (200, 90, 60), (240, 240, 230)]
GREEN = [(94, 170, 84), (220, 70, 60), (250, 220, 90), (240, 240, 235)]
SWEET = [(214, 150, 70), (240, 200, 110), (250, 235, 190), (150, 90, 50)]

CATEGORIES = [
    # slug, name, icon, description, order
    ("milliy", "Milliy taomlar", "🍚", "An'anaviy o'zbek taomlari", 1),
    ("shorvalar", "Sho'rvalar", "🍲", "Issiq va to'yimli birinchi taomlar", 2),
    ("kabob", "Kabob va grill", "🍢", "Mangalda pishirilgan go'shtlar", 3),
    ("salatlar", "Salatlar", "🥗", "Yangi sabzavotli salatlar", 4),
    ("ichimliklar", "Ichimliklar", "🥤", "Choy, sharbat va salqin ichimliklar", 5),
    ("shirinliklar", "Shirinliklar", "🍰", "Choy yoniga shirin taomlar", 6),
]

LIQ_TEA_GREEN = [(190, 200, 90)]
LIQ_TEA_BLACK = [(140, 60, 20)]
LIQ_LEMON = [(250, 224, 90)]
LIQ_AYRAN = [(246, 244, 234)]
LIQ_COMPOTE = [(190, 50, 70)]
LIQ_JUICE = [(250, 150, 40)]

DISHES = [
    # category, name, description, price, kind, colors, featured, prep_time
    ("milliy", "Samarqand oshi", "Guruch, sariq sabzi, mol go'shti va nohat bilan qozonda pishirilgan an'anaviy palov.", 45000, "rice", RICE, True, 25),
    ("milliy", "Manti", "Qo'y go'shti va piyozli xamir taomi, bug'da pishiriladi. 5 dona.", 38000, "plate", DOUGH, True, 30),
    ("milliy", "Lag'mon", "Qo'lda cho'zilgan lag'mon, mol go'shti va yangi sabzavotlar bilan.", 36000, "bowl", SOUP, True, 20),
    ("milliy", "Dimlama", "Go'sht va sabzavotlar o'z sharbatida sekin dimlanadi.", 52000, "plate", MEAT, False, 40),
    ("milliy", "Somsa (4 dona)", "Tandirda pishirilgan qatlamali somsa, go'shtli.", 28000, "plate", DOUGH, True, 15),
    ("milliy", "Qovurma lag'mon", "Qovurilgan lag'mon, go'sht va bolgar qalampiri bilan.", 40000, "plate", MEAT, False, 20),
    ("shorvalar", "Mastava", "Guruchli, go'shtli va sabzavotli quyuq sho'rva.", 30000, "bowl", SOUP, False, 20),
    ("shorvalar", "Mol go'shtli sho'rva", "Kartoshka, sabzi va ko'katlar bilan an'anaviy sho'rva.", 34000, "bowl", SOUP, False, 25),
    ("shorvalar", "Chuchvara", "Mayda chuchvaralar issiq sho'rvada, qatiq bilan.", 32000, "bowl", DOUGH, True, 20),
    ("shorvalar", "Moshxo'rda", "Mosh va guruchli yengil sho'rva, qatiq bilan.", 29000, "bowl", GREEN, False, 20),
    ("kabob", "Shashlik (mol go'shti)", "Ko'mirda pishirilgan yumshoq mol go'shti, piyoz bilan. 2 sixda.", 36000, "skewer", MEAT, True, 20),
    ("kabob", "Lyulya kabob", "Qiyma go'shtdan, ziravorlar bilan mangalda pishirilgan.", 22000, "skewer", MEAT, False, 20),
    ("kabob", "Tovuq kabob", "Marinadlangan tovuq go'shti, yengil va mazali.", 20000, "skewer", MEAT, False, 18),
    ("kabob", "Jigar kabob", "Yangi jigar va dumba yog'i bilan mangalda.", 24000, "skewer", MEAT, False, 18),
    ("kabob", "Tandir go'sht", "Tandirda 4 soat pishirilgan qo'zi go'shti.", 78000, "plate", MEAT, True, 35),
    ("salatlar", "Achichuk", "Pomidor, piyoz va achchiq qalampirdan yengil salat.", 15000, "plate", GREEN, False, 8),
    ("salatlar", "Sezar salati", "Tovuq go'shti, parmezan, kruton va maxsus sous bilan.", 42000, "plate", GREEN, False, 10),
    ("salatlar", "Toshkent salati", "Qizil turp, mol go'shti va sabzavotlardan.", 38000, "plate", GREEN, False, 10),
    ("salatlar", "Yunon salati", "Bodring, pomidor, zaytun va brinza.", 35000, "plate", GREEN, False, 8),
    ("ichimliklar", "Ko'k choy", "Choynakda damlangan xushbo'y ko'k choy.", 8000, "glass", LIQ_TEA_GREEN, False, 5),
    ("ichimliklar", "Qora choy", "Limon bilan taklif etiladigan qora choy.", 8000, "glass", LIQ_TEA_BLACK, False, 5),
    ("ichimliklar", "Uy limonadi", "Yangi limon, yalpiz va muz bilan.", 18000, "glass", LIQ_LEMON, True, 5),
    ("ichimliklar", "Ayron", "Salqin, tabiiy qatiqdan tayyorlangan ichimlik.", 12000, "glass", LIQ_AYRAN, False, 3),
    ("ichimliklar", "Mevali kompot", "Quritilgan mevalardan tayyorlangan an'anaviy kompot.", 12000, "glass", LIQ_COMPOTE, False, 3),
    ("ichimliklar", "Apelsin sharbati", "Yangi siqilgan apelsin sharbati.", 22000, "glass", LIQ_JUICE, False, 5),
    ("shirinliklar", "Chak-chak", "Asal bilan bog'langan xamirli an'anaviy shirinlik.", 25000, "plate", SWEET, False, 5),
    ("shirinliklar", "Napoleon", "Qatlamli xamir va nozik krem.", 28000, "dessert", SWEET, True, 5),
    ("shirinliklar", "Medovik", "Asalli keks, smetana kremi bilan.", 28000, "dessert", SWEET, False, 5),
    ("shirinliklar", "Paxlava", "Yong'oq va asalli qatlamli shirinlik.", 30000, "dessert", SWEET, False, 5),
]

DEMO_CUSTOMERS = [
    ("aziz", "Aziz", "Karimov", "aziz@example.com", "+998 90 111 22 33", "Chilonzor tumani, 9-kvartal, 15-uy"),
    ("malika", "Malika", "Yusupova", "malika@example.com", "+998 91 222 33 44", "Yunusobod tumani, 4-mavze, 22-uy"),
    ("jasur", "Jasur", "Rahmonov", "jasur@example.com", "+998 93 333 44 55", "Mirzo Ulug'bek tumani, Buyuk Ipak Yo'li 40"),
    ("nilufar", "Nilufar", "Saidova", "nilufar@example.com", "+998 94 444 55 66", "Shayxontohur tumani, Navoiy ko'chasi 12"),
    ("bobur", "Bobur", "Aliyev", "bobur@example.com", "+998 97 555 66 77", "Sergeli tumani, Yangi Sergeli 7-uy"),
]

DEMO_COMMENTS = [
    "Juda mazali, tavsiya qilaman!",
    "Xizmat tez, taom issiq yetib keldi.",
    "Porsiyasi katta, narxiga arziydi.",
    "Palovning ta'mi o'ziga xos, ustozlar qo'li sezilib turibdi.",
    "Yaxshi, lekin biroz sho'rroq bo'libdi.",
    "Oilaviy ziyofat uchun ajoyib tanlov.",
    "Albatta yana buyurtma beraman.",
    "Zo'r! Bolalarimga ham juda yoqdi.",
]
