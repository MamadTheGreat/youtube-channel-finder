 YouTube Channel Finder

A bilingual (English/Persian) browser app for discovering YouTube channels by topic and evaluating their recent publishing activity and audience engagement. It uses the YouTube Data API v3 directly from your browser. An optional Python command-line lead finder is also included.

## Web app setup

### Requirements

- Python 3 (only to serve the static page locally; no Python packages are needed for the web app)
- A Google Cloud project with **YouTube Data API v3** enabled
- An API key for that project

### Prepare your API key

In Google Cloud Console, create an API key and restrict it to YouTube Data API v3. For local use, add `http://localhost:8000/*` to the key's allowed HTTP referrers. Never commit your key or paste it into a source file. The app sends requests from your browser to Google; it does not save the raw key. The app's quota display is a local estimate and does not show usage from other devices, users, or applications.

### Run locally

Open PowerShell or a terminal in the project folder and start a static web server:

```powershell
python -m http.server 8000
```

Then open <http://localhost:8000/> in your browser, enter your API key, and provide one or more topic keywords (one per line or comma-separated). Choose how many channel results to retrieve per keyword, the content types to inspect, the lookback period, upload-count and subscriber filters, and the upload scan limit. Press **Search** to view results. Export the table as CSV when you are ready to review prospects.

The interface supports English and Persian; use the language button in the header. Persian is right-to-left and English is left-to-right.

## What the results mean

- Results are discovered as **channels** from each keyword search, then deduplicated and enriched with public channel and upload data.
- The activity window is configurable from 1 to 365 days (30 days by default). The minimum upload filter in “both” mode applies to the combined count of long-form videos and probable Shorts.
- Because the public API does not reliably expose aspect ratio, “probable Shorts” are estimated from duration (up to 180 seconds). Some short horizontal videos may be classified as Shorts.
- Average views and views-to-subscriber ratios are calculated separately for up to the latest five long-form videos and latest five probable Shorts available in the scanned uploads. Hidden or rounded subscriber counts can limit filtering and ratio precision.
- The scan limit (50, 100, or 250 recent uploads per channel) can cap the date-window counts. A capped scan may therefore produce incomplete activity counts.
- The quota indicator estimates usage in this browser for the current key. Check Google Cloud Console for the project's authoritative quota and usage.

## Optional Python CLI

The file `find_nutrition_youtube_channels.py` is a separate nutrition-focused CSV lead finder. It requires Python 3.10 or later and no third-party packages.

In PowerShell, set the API key for the current terminal and run:

```powershell
$env:YOUTUBE_API_KEY = "YOUR_API_KEY"
python .\find_nutrition_youtube_channels.py --region US --language en --out leads.csv
```

See the script's `--help` output for its available options. Keep the API key private and do not commit it.

## فارسی

این پروژه یک وب‌اپ دوزبانه‌ی فارسی و انگلیسی برای پیدا کردن کانال‌های یوتیوب بر اساس موضوع، بررسی فعالیت اخیر و سنجش تعامل مخاطب است. وب‌اپ از YouTube Data API v3 مستقیماً در مرورگر استفاده می‌کند. یک ابزار خط فرمان پایتون برای ساخت فهرست سرنخ‌ها نیز به‌صورت اختیاری همراه پروژه است.

### راه‌اندازی وب‌اپ

پیش‌نیازها: Python 3 برای اجرای سرور محلی، یک پروژه در Google Cloud که YouTube Data API v3 در آن فعال باشد، و یک کلید API.

در Google Cloud Console کلید API بسازید و آن را به YouTube Data API v3 محدود کنید. برای اجرای محلی، `http://localhost:8000/*` را به فهرست HTTP referrerهای مجاز اضافه کنید. کلید را در فایل‌های پروژه قرار ندهید و در GitHub منتشر نکنید. درخواست‌ها از مرورگر شما مستقیماً به Google ارسال می‌شوند و خود کلید خام در برنامه ذخیره نمی‌شود. نمایش سهمیه فقط تخمینی محلی است و مصرف دستگاه‌ها، کاربران یا برنامه‌های دیگر را نشان نمی‌دهد.

در PowerShell یا ترمینال، از پوشه‌ی پروژه سرور محلی را اجرا کنید:

```powershell
python -m http.server 8000
```

سپس نشانی <http://localhost:8000/> را در مرورگر باز کنید، کلید API و یک یا چند کلیدواژه را وارد کنید (هر عبارت در یک خط یا جداشده با ویرگول)، و تعداد نتایج هر عبارت، نوع محتوا، بازه‌ی بررسی، فیلتر تعداد آپلود و مخاطب، و سقف بررسی آپلودها را انتخاب کنید. با زدن دکمه‌ی جست‌وجو نتایج را ببینید و در صورت نیاز جدول را به CSV خروجی بگیرید.

با دکمه‌ی زبان در سربرگ می‌توانید بین فارسی و انگلیسی جابه‌جا شوید. رابط فارسی راست‌چین و رابط انگلیسی چپ‌چین است.

### تفسیر نتایج

- جست‌وجو، کانال‌ها را بر اساس کلیدواژه پیدا می‌کند؛ سپس کانال‌های تکراری حذف و اطلاعات عمومی کانال و آپلودها بررسی می‌شود.
- بازه‌ی فعالیت از ۱ تا ۳۶۵ روز قابل تنظیم است و مقدار پیش‌فرض آن ۳۰ روز است. در حالت «هر دو»، حداقل تعداد آپلود برابر مجموع ویدئوهای بلند و شورت‌های احتمالی است.
- API عمومی نسبت تصویر را به‌طور قابل اتکا ارائه نمی‌کند؛ بنابراین شورت‌های احتمالی با مدت حداکثر ۱۸۰ ثانیه تخمین زده می‌شوند. ممکن است بعضی ویدئوهای کوتاه افقی هم شورت شمرده شوند.
- میانگین بازدید و نسبت بازدید به مخاطب برای حداکثر پنج ویدئوی بلند اخیر و پنج شورت احتمالی اخیر جداگانه محاسبه می‌شود. مخفی یا گردشدن تعداد مخاطبان می‌تواند دقت فیلتر و نسبت‌ها را محدود کند.
- سقف بررسی (۵۰، ۱۰۰ یا ۲۵۰ آپلود اخیر هر کانال) ممکن است باعث ناقص‌ماندن شمارش بازه‌ی زمانی شود؛ در این حالت وضعیت سقف بررسی در نتایج مشخص می‌شود.
- نشانگر سهمیه، مصرف تخمینی در همین مرورگر و برای همین کلید را نشان می‌دهد. برای مشاهده‌ی مصرف و سهمیه‌ی قطعی پروژه، Google Cloud Console را بررسی کنید.

### ابزار خط فرمان پایتون (اختیاری)

فایل `find_nutrition_youtube_channels.py` ابزار جداگانه‌ای برای جست‌وجوی سرنخ‌های کانال‌های تغذیه و خروجی CSV است. به Python 3.10 یا بالاتر نیاز دارد و به پکیج جانبی نیاز ندارد. در PowerShell کلید را فقط برای نشست فعلی تنظیم و ابزار را اجرا کنید:

```powershell
$env:YOUTUBE_API_KEY = "YOUR_API_KEY"
python .\find_nutrition_youtube_channels.py --region US --language en --out leads.csv
```

برای دیدن گزینه‌های دیگر، `--help` را اجرا کنید. کلید API را محرمانه نگه دارید و در ریپازیتوری قرار ندهید.
