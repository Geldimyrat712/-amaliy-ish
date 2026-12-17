# 🍽️ Zarrin Dasturxon — Restoran buyurtmalarini boshqarish tizimi

Django 5 asosida yaratilgan to'liq veb-loyiha (universitet topshirig'i uchun).
Mijozlar menyudan taom tanlab onlayn buyurtma beradi, restoran xodimlari esa
buyurtmalar, statistika va hisobotlarni boshqaruv panelida kuzatib boradi.

**Dizayn:** yashil · oq · oltin ranglar, mobil va kompyuterga moslashuvchan (Bootstrap 5), animatsiyali tugmalar.

---

## 1. Texnologiyalar
Python 3.12 / 3.13 · Django 5.1+ · SQLite · HTML5 · CSS3 · JavaScript · Bootstrap 5 · Chart.js · Django Admin · Pillow

> Bootstrap, Google Fonts va Chart.js CDN orqali yuklanadi — shuning uchun sahifalarni ko'rishda **internet** kerak.

## 2. Tez ishga tushirish (Windows)
1. ZIP faylni oching (masalan, `C:\Projects\restaurant_project`).
2. **Python 3.12 yoki 3.13** o'rnatilgan bo'lsin (o'rnatishda *Add python.exe to PATH* belgilansin).
3. `install.bat` ni ikki marta bosing — virtual muhit, kutubxonalar, baza va demo ma'lumotlar tayyorlanadi.
4. `run.bat` ni bosing — brauzerda <http://127.0.0.1:8000/> ochiladi.

### Kirish ma'lumotlari (demo)
| Rol | Login | Parol |
|-----|-------|-------|
| Administrator | `admin` | `admin12345` |
| Mijoz | `aziz`, `malika`, `jasur`, `nilufar`, `bobur` | `demo12345` |

- Sayt: <http://127.0.0.1:8000/>
- Boshqaruv paneli (dashboard): <http://127.0.0.1:8000/dashboard/>
- Django admin: <http://127.0.0.1:8000/admin/>

## 3. PyCharm'da ishga tushirish
1. **File → Open** orqali `restaurant_project` papkasini oching.
2. **File → Settings → Project → Python Interpreter → Add Interpreter → Add Local Interpreter → Virtualenv Environment → New** (Python 3.12/3.13) — OK.
3. PyCharm pastda *requirements.txt* o'rnatishni taklif qiladi — **Install requirements** ni bosing (yoki Terminal: `pip install -r requirements.txt`).
4. PyCharm Terminal'da ketma-ket bajaring:
   ```
   python manage.py makemigrations accounts menu orders reviews
   python manage.py migrate
   python manage.py seed_demo
   python manage.py runserver
   ```
5. Brauzerda <http://127.0.0.1:8000/> ni oching.
   (Yoki **Run → Edit Configurations → + → Django Server** yarating va *Run* tugmasini bosing.)

## 4. Boshqa kompyuterda (Linux / macOS)
```bash
unzip Restaurant_Order_Management_System.zip && cd restaurant_project
./install.sh        # yoki qo'lda: python3 -m venv venv && source venv/bin/activate && pip install -r requirements.txt ...
./run.sh
```
Qo'lda o'rnatish (barcha tizimlar uchun):
```bash
python -m venv venv
# Windows: venv\Scripts\activate     Linux/macOS: source venv/bin/activate
pip install -r requirements.txt
python manage.py makemigrations accounts menu orders reviews
python manage.py migrate
python manage.py seed_demo          # demo ma'lumotlar (qayta tozalash: seed_demo --reset)
python manage.py runserver
```

## 5. Imkoniyatlar
**Mijoz tomoni:** bosh sahifa · menyu · kategoriyalar · qidiruv va saralash · narxlar · savat (AJAX bilan qo'shish va sonini o'zgartirish) ·
buyurtma berish (telefon, manzil, izoh, to'lov usuli) · buyurtmalar tarixi · buyurtma holatini kuzatish (avtomatik yangilanadi) ·
buyurtmani bekor qilish · ro'yxatdan o'tish / login / logout · profil · taomga baho va izoh · onlayn yordamchi (💬).

**Buyurtma holatlari:** Yangi → Qabul qilindi → Tayyorlanmoqda → Tayyor → Yetkazib berildi (yoki Bekor qilindi).
Mijoz buyurtmani faqat *Yangi* yoki *Qabul qilindi* holatida bekor qila oladi.

**Admin / xodim tomoni:**
- *Django Admin* (`/admin/`): taom qo'shish/tahrirlash/o'chirish, kategoriyalar, buyurtmalar (holatni ro'yxatning o'zida o'zgartirish va ommaviy amallar), mijozlar, to'lovlar, izohlar.
- *Dashboard* (`/dashboard/`): bugungi buyurtmalar, bugungi va umumiy daromad, yangi buyurtmalar, faol mijozlar, eng mashhur taomlar, grafiklar (kunlik tushum, holatlar, kategoriyalar), buyurtmalarni boshqarish, mijozlar ro'yxati, davr bo'yicha hisobot va CSV eksport.

**Avtomatik hisob-kitoblar:** buyurtma raqami (`RB-YYMMDD-XXXX`) va umumiy summa avtomatik hisoblanadi;
buyurtma «Yetkazib berildi» bo'lsa to'lov «To'langan», «Bekor qilindi» bo'lsa «Qaytarilgan/Bekor qilingan» bo'ladi.
Daromad bekor qilinmagan buyurtmalar bo'yicha hisoblanadi.

**Tekshiruvlar:** telefon raqami formati, manzil uzunligi, parol murakkabligi, takroriy email, baho 1–5, miqdor ≥ 1 — xatolar formada ko'rsatiladi.

## 6. Ma'lumotlar bazasi (ER)
```
User (accounts) 1───* Order 1───* OrderItem *───1 Dish *───1 Category
                       │ 1                        │ 1
                       1 Payment                  * Review *───1 User
```
Modellar: `User`, `Category`, `Dish`, `Order`, `OrderItem`, `Payment`, `Review`.

## 7. Loyiha tuzilishi
```
restaurant_project/
├── manage.py · requirements.txt · README.md · install.bat · run.bat
├── config/      settings.py, urls.py, wsgi.py, asgi.py, forms.py
├── accounts/    User modeli, ro'yxatdan o'tish, login/logout, profil
├── menu/        Category, Dish, bosh sahifa, menyu, onlayn yordamchi, seed_demo
├── orders/      Order, OrderItem, Payment, savat, buyurtmalar
├── dashboard/   statistika, grafiklar, hisobotlar
├── reviews/     Review (baho va izohlar)
├── templates/   HTML shablonlar
├── static/      css/ js/ images/
└── media/       taom rasmlari (demo rasmlar tayyor holda)
```

## 8. Muammolar va yechimlar
| Muammo | Yechim |
|--------|--------|
| `python` topilmadi | Python'ni qayta o'rnating va *Add to PATH* ni belgilang |
| Grafiklar/dizayn ko'rinmayapti | Internetga ulanishni tekshiring (CDN) |
| `no such table` xatosi | `python manage.py makemigrations accounts menu orders reviews` va `python manage.py migrate` |
| Bazani noldan boshlash | `db.sqlite3` ni o'chiring va `install.bat` ni qayta ishga tushiring |
| Port band (8000) | `python manage.py runserver 8080` |

## 9. Real taom rasmlari
Demo rasmlar dastur tomonidan chizilgan. Haqiqiy suratlarni *Admin → Taomlar → Rasm* orqali yuklash mumkin
(fayllar `media/dishes/` ga saqlanadi).
