# Wedding Hall ERP — Master Implementation Plan
## پلان جامع سیستم مدیریت صالون‌های عروسی افغانستان
2026-12-02 | نسخه 1.0 | پلان پیشنهادی بعد از ممیزی، نه گزارش تطبیق

**Goal:** توسعه ERP تخصصی صالون‌ها، داینامیک، ماژولار و قابل تنظیم برای افغانستان.
**Architecture:** Custom Frappe App مستقل روی ERPNext و HRMS. استفاده گزینشی از Banquet بعد از ممیزی. تغییر هسته ممنوع.
**Tech stack:** Frappe, ERPNext, HRMS, Python, JavaScript, MariaDB, Redis, Docker؛ نسخه دقیق در فاز 00 تثبیت گردد.
**Spec:** نیازمندی‌های این سند، تحقیقات قبلی و نتیجه ممیزی فاز 00. نام‌های DocType و مسیرها پیشنهادی هستند، نه فایل‌های تأییدشده سورس نصب‌شده.

## اصول و محدودیت‌ها
- اول بررسی قابلیت موجود، سپس Keep / Extend / Replace / Missing؛ عدم بازنویسی حسابداری، خریداری، گدام، HR، احراز هویت یا permission استاندارد.
- مقایسه معماری: (A) Custom App مستقل با استفاده گزینشی از Banquet (پیشنهاد)، (B) فورک Banquet پس از audit کیفیت، (C) ERP مستقل از صفر (خارج از محدوده).
- شرکت کوچک با یک صالون و بدون آشپزخانه نیز کار کند؛ چند شعبه، چند سالن و منابع مشترک قابل مدیریت. Company شخصیت حسابداری است نه tenant امنیتی؛ برای SaaS مستقل جداسازی site بررسی و ترجیحاً استفاده شود.
- تنظیمات versioned: Company defaults → Branch → Hall → Event Type/Package → approved override. در هر سطح priority مشخص، conflict هم‌اولویت رد، تاریخ اعتبار، تمایز قواعد اجباری و اختیاری، override با مجوز و دلیل. تغییر master نباید قرارداد تاریخی را تغییر دهد.
- ظرفیت کل و هر بخش، نوبت، قوانین نرخ، بیعانه، تعداد تضمینی، کودک/بزرگسال، اضافه‌وقت، تخفیف، مالیات و لغو قابل پیکربندی. بدون نرخ یا مقررات تاریخی hardcoded.
- تاریخ استاندارد میلادی در storage، نمایش هجری شمسی/میلادی، Asia/Kabul، نوبت و buffer؛ فرمت محلی و RTL. AFN پیش‌فرض قابل تغییر؛ Decimal و precision ارزی ERPNext.
- مقام‌های مالی، گدام و HR از DocType استاندارد استفاده کنند؛ هیچ ledger موازی؛ Sales Order درآمد نیست؛ Payment Entry بیعانه را نگهداری می‌کند؛ invoice و reversal استاندارد.
- تغییر قرارداد یا دستور محفل تاییدشده فقط amendment/revision با snapshot. وضعیت رزرو، اجرا و مالی مستقل؛ وضعیت مالی از ERP مشتق شود.
- اعتبارسنجی سرور، تراکنش و idempotency؛ scope شرکت/شعبه در list/form/API/report/print و private attachment. اطلاعات شخصی حداقلی؛ ثبت نام تمام مهمانان لازم نیست.
- ماژول اختیاری: HR، آشپزخانه پیشرفته، گدام، تجهیزات، رزرو آنلاین. غیرفعال کردن به حذف سوابق منجر نشود.
- MVP: Frappe Desk، رابط اختصاصی بعداً؛ موبایل، SaaS، رزرو آنلاین، AI و POS رستورانت خارج از MVP.
- هیچ تغییر production، deploy یا push بدون اجازه. ابتدا test site و backup/restore. License MIT افزونه، GPL/AGPL وابستگی‌ها بررسی شود.

## نقشه معماری و مدل داده
نام کاری اپ wedding_hall در apps/wedding_hall/wedding_hall/؛ تنها بعد از ممیزی و تطبیق نام‌های موجود ایجاد شود. فایل‌های hooks.py، patches.txt، fixtures، translations، workspace، report، print format، DocType JSON/controller/tests و services/api مطابق نسخه واقعی Frappe. ماژول‌های venue, booking, sales, operations, kitchen, finance, reporting, localization. تغییرات GUI به fixture یا کد version-controlled تبدیل گردد.
موجودیت مرکزی Hall Event (یا معادل موجود)، Company, Branch, Customer, Event Type, Project؛ یک Event چند Allocation برای سالن/بخش/منابع دارد. مدل‌های اختصاصی پیشنهادی: Hall, Hall Section, Hall Resource, Time Slot, Hall Policy Version, Booking Allocation, Guest Plan, Menu Revision, Pricing Snapshot, Contract Revision, BEO Revision, Event Charge, Settlement. از معادل‌های موجود استفاده شود.
حسابداری: Customer/Lead/Opportunity, Quotation, Sales Order, Sales Invoice, Payment Entry, Account, Journal Entry, Project, Cost Center.
گدام: Item, UOM, Warehouse, Batch, Stock Entry, Material Request, Purchase Order, Purchase Receipt, Purchase Invoice, BOM/Work Order/Production Plan.
HR و دارایی‌ها: Employee, Shift Type/Assignment, Attendance, Payroll Entry, Asset.
مرجع واحد: Contract = توافق، BEO = دستور اجرا، Actual = واقعیت روز محفل، Settlement = محاسبه، Invoice = بدهی رسمی، Payment Entry = پرداخت.
API پیشنهادی: check_availability(request), create_hold(request,idempotency_key), confirm_booking(event,expected_version), calculate_quote(event,policy_version), finalize_guest_count(event,count,expected_version), publish_beo(event), finalize_settlement(event,expected_version,idempotency_key). قرارداد انواع داده‌ها و مسیر دقیق بعد از audit.
وضعیت Booking: Draft/Held/Confirmed/Expired/Cancelled؛ Execution: Planned/Preparing/Ready/In Progress/Completed/Cancelled؛ Finance: unpaid/partial/paid/credit/refund due، مشتق از اسناد ERP.

## روش اجرای هر Task
1. بررسی مدل/فایل موجود و وابستگی‌ها؛ نوشتن test شکست‌خورده با assertion مشخص.
2. اجرای تست و ثبت failure مورد انتظار.
3. پیاده‌سازی حداقل در custom app؛ تطبیق workflow, roles, migrations؛ سپس اجرای تست و regression.
4. بررسی UI و API با نقش صحیح و نامجاز، مستندات و commit محدود.
5. گزارش مستقل، عدم اعلام completed در صورت failure. فاز 00 صرفاً audit read-only. نام فایل‌ها و دستور bench run-tests واقعی در فاز 00 مشخص شود.

## P00 — ممیزی و تثبیت محیط | ضروری
- [x] 00.1 bench version، installed apps، git branches/commits، Docker/DB/Redis/worker/scheduler؛ pin سازگاری نسخه، migration روی test clone.
- [x] 00.2 inventory DocTypes/fields/child tables/controllers/API/hooks/fixtures/permissions/jobs/tests/licenses؛ بررسی Banquet برای overlap, finance, security.
- [x] 00.3 اجرای مسیر موجود رزرو تا قرارداد؛ ماتریس Keep/Extend/Replace/Missing برای همه نیازها؛ انتخاب استراتژی custom app/fork.
- [x] 00.4 baseline tests، backup و restore آزمایشی، گزارش مشکلات قبل از شروع؛ ADR و نقشه فایل‌های واقعی.
**پذیرش:** اجرای install/migrate و تست پایه در محیط جدا قابل تکرار؛ مدل‌های واقعی و شکاف‌ها مستند؛ هیچ داده production تغییر نکند.

**گزارش اجرای P00:** [P00-Audit-2026-12-02.md](P00-Audit-2026-12-02.md). این تیک‌ها به معنای پایان ممیزی‌اند؛ مسیر تجاری رزرو تا قرارداد و restore عملیاتی هنوز طبق یافته‌های گزارش آماده نیستند.

## P01 — زیربنا و قوانین | ضروری؛ P00
- [ ] 01.1 custom app/fixtures/workspace/naming؛ fresh install.
- [ ] 01.2 Company/Branch/Cost Center/Project/Warehouse mapping و scope؛ ارز و timezone.
- [ ] 01.3 Settings، feature flags، policy evaluator با precedence و version، template قابل copy.
- [ ] 01.4 Role matrix: Owner, Branch Manager, Reception, Sales, Cashier, Accountant, Event Manager, Chef, Storekeeper, Buyer, HR, Auditor.
- [ ] 01.5 audit log، private attachment، helper idempotency، workflow approvals؛ permission server-side.
**پذیرش:** دسترسی شعبه A به شعبه B در API/list/report ممنوع؛ policy هم‌اولویت متداخل رد؛ override ثبت شود؛ نصب مجدد موفق.

## P02 — صالون‌ها، بخش‌ها و منابع | ضروری؛ P01
- [ ] 02.1 Hall و Hall Section؛ ظرفیت کل/بخش، layout، مردانه/زنانه/عمومی/VIP داینامیک.
- [ ] 02.2 Resource مشترک/خصوصی، اتاق نکاح، تجهیزات، پارکینگ، آشپزخانه، capacity/exclusive.
- [ ] 02.3 Slot template: صبح/چاشت/شب/تمام روز/سفارشی؛ ساعات، blackout، تعطیلی، setup و cleanup.
- [ ] 02.4 CRUD و workspace، filter و capacity preview؛ غیرفعال کردن صالون دارای رزرو آینده با انتقال کنترل‌شده.
**پذیرش:** ظرفیت بیشتر از حد رد؛ منع رزرو blackout؛ رزروهای تاریخی حفظ شوند.

## P03 — مشتری و محفل | ضروری؛ P01-P02
- [ ] 03.1 Lead/Customer/Opportunity موجود، contact و payer جدا، duplicate detection، حفظ حریم.
- [ ] 03.2 Event Type، Hall Event، نام و شماره، درخواست اولیه، guest estimate، تاریخ، follow-up، owner.
- [ ] 03.3 فرم سریع پذیرش، فیلتر/جستجو، تاریخچه مشتری، تبدیل inquiry به event بدون تکرار.
**پذیرش:** inquiry درآمد/سند مالی ندارد؛ مشتری موجود دوباره ایجاد نشود؛ company/branch همیشه معتبر.

## P04 — موتور رزرو و تقویم | ضروری؛ P02-P03
- [ ] 04.1 Availability engine با بازه [start,end)، buffer، ظرفیت و چند resource.
- [ ] 04.2 Hold TTL و scheduler؛ atomic confirm با قفل رکورد پایدار resource/day و بررسی مجدد، ترتیب قفل ثابت و retry محدود؛ بدون gap race.
- [ ] 04.3 Draft/Held/Confirmed/Expired/Cancelled، extend، waitlist اختیاری، reschedule اتمی و cancellation.
- [ ] 04.4 Calendar day/week/month با فیلتر صالون/شعبه/وضعیت.
**پذیرش:** دو تراکنش همزمان فقط یک تایید برای منبع exclusive؛ ظرفیت اشتراکی درست؛ hold منقضی غیرمسدود؛ تغییر تاریخ ناموفق رزرو قبلی را حفظ کند.

## P05 — منوها، غذا، بسته‌ها و خدمات | ضروری؛ P03
- [ ] 05.1 Dish/Item link، category، واحد سرو per portion/table/tray، substitutions.
- [ ] 05.2 Menu Template/Revision، درجه‌های منو، سفارشی و group/portion، minimum و تاریخ اعتبار.
- [ ] 05.3 Service catalog بر پایه Item، fixed/person/table/hour/qty، inside/outside supplier، package و included/excluded add-ons.
- [ ] 05.4 snapshot انتخاب‌ها و قیمت‌های تاریخی؛ ingredient/allergy note دسترسی محدود.
**پذیرش:** تغییر منو روی قرارداد قبلی اثر نداشته باشد؛ Item mapping ناقص جلوی سند مالی را بگیرد؛ package دوبار محاسبه نشود.

## P06 — قیمت‌گذاری و پیش‌فاکتور | ضروری؛ P04-P05
- [ ] 06.1 Versioned rate cards با hall/date/slot/type/qty، priorities، فصلی و روز خاص.
- [ ] 06.2 Server quote calculator: per person/table/hour/slot/flat/hybrid، groups، minimum، rate/tax/discount/rounding، single inclusion.
- [ ] 06.3 Quotation و Item/Price List/UOM/Tax mapping، تایید override و تخفیف، تاریخ اعتبار.
- [ ] 06.4 preview تفکیک قیمت و print؛ regenerate در Draft، snapshot after confirmation.
**پذیرش:** 500×350+10000+5000-5000=185000 AFN قبل مالیات؛ 501 مهمان/10 با ceil=51 میز؛ قیمت جدید گذشته را عوض نکند.

## P07 — قرارداد، بیعانه و اقساط | ضروری؛ P04-P06
- [ ] 07.1 قرارداد template/version، terms، guarantee، cancellation/reschedule، PDF نسخه‌دار، امضای کاغذی و attachment خصوصی.
- [ ] 07.2 Quotation → Sales Order/Contract link؛ تایید رزرو با شرط پیش‌پرداخت قابل تنظیم، Payment Entry به order/customer.
- [ ] 07.3 اقساط، due dates، receipt، allocation و retry بدون duplicate؛ advance جدا از revenue.
- [ ] 07.4 amendments، cancellation fee/refund/credit/deposit transfer با approval و اسناد اصلاحی استاندارد.
**پذیرش:** 185000 توافق و 50000 بیعانه، باقی قراردادی 135000؛ پیش‌پرداخت درآمد نیست؛ refund و reconciliation صحیح.

## P08 — تعداد مهمانان | ضروری؛ P07
- [ ] 08.1 Guest Plan: estimated/contracted/guaranteed/preparation/actual/billable؛ گروه، بخش و تعداد میز.
- [ ] 08.2 deadline و lock، finalization و اصلاح بعد موعد با تایید و اطلاع به kitchen.
- [ ] 08.3 actual count بر اساس میز/وعده/شمارش دستی، actor/time، منع شمارش دوباره.
- [ ] 08.4 سیاست billing: actual/min guaranteed/fixed package/extra threshold، نرخ اضافی و گروه‌های مشتری.
**پذیرش:** guaranteed=500 actual=475 → billable=500 با سیاست minimum؛ actual=530 → 530 یا overage تعریف‌شده؛ preparation=550 به‌تنهایی charge نیست.

## P09 — دستور اجرایی BEO و وظایف | ضروری؛ P07-P08
- [ ] 09.1 BEO Revision از قرارداد، guest، menu، resources، setup/doors/service/cleanup، مسئول.
- [ ] 09.2 task templates/checklists، deadlines، مسئولیت و escalation.
- [ ] 09.3 تخصیص Employee/Asset/resources و capacity checks، بخش‌های جداگانه.
- [ ] 09.4 operations board امروز/فردا، BEO PDF برای هر بخش، ready gate و override مجاز.
**پذیرش:** publish و revision بدون تغییر نسخه قبلی؛ مشاهده محدود برحسب نقش؛ کمبود بحرانی مانع Ready تا تایید مجاز.

## P10 — اجرای محفل و خدمات واقعی | ضروری؛ P08-P09
- [ ] 10.1 start/complete و timeline واقعی با actor.
- [ ] 10.2 approved Additional Charge برای اضافه‌وقت، خدمات، خسارت، مهمان اضافی، price snapshot، consent/approval.
- [ ] 10.3 delivered services، وعده/میز اضافه، incident، شکایت، تجهیزات برگشتی/خراب.
- [ ] 10.4 close execution، checklist و unresolved incident؛ finance مستقل.
**پذیرش:** خدمات بدون تایید وارد بل نشوند؛ guest overage دو بار charge نشود؛ محفل ختم‌شده با باقی‌داری مجاز.

## P11 — تصفیه و اتصال حسابداری | ضروری؛ P07-P10
- [ ] 11.1 Settlement draft: contract snapshot + amendments + approved extras + billing policy - discount + tax، reconciliation.
- [ ] 11.2 Sales Invoice و advance allocation/Payment Entry، project/cost center، customer debt/credit.
- [ ] 11.3 approval و lock، credit note/refund/amend، rollback و idempotent retry.
- [ ] 11.4 صندوق و opening/closing/reconciliation با استاندارد ERP یا extension محدود؛ receipt، overdue.
- [ ] 11.5 Event P&L اولیه، ثبت مصارف دستی با Project؛ direct cost، allocated overhead اختیاری؛ درآمد/وصولی جدا.
**پذیرش:** 530×350+10000+5000-5000=195500 قبل مالیات؛ 50000 advance → 145500 باقی؛ retry فقط یک invoice؛ ledger و report reconcile؛ overpayment credit/refund.

## P12 — دستور تهیه غذا و آشپزخانه | تکمیلی؛ P05/P08/P09/P11
- [ ] 12.1 Recipe version/BOM، yield، per person/table، waste allowance و UOM، substitutes approved.
- [ ] 12.2 محاسبه planned materials با preparation count، group و rounding؛ مجموع محافل همزمان.
- [ ] 12.3 Kitchen Order: queued/preparing/ready/serving/completed، batch/station/chef، timing.
- [ ] 12.4 استفاده از Production Plan/Work Order/BOM یا Material Request/Stock Entry؛ یک مدل accounting انتخاب شود.
**پذیرش:** 1.5kg برنج برای 10 نفر، 500 نفر → 75kg؛ replan delta در تغییر تعداد؛ recipe version locked.

## P13 — گدام و خریداری | تکمیلی؛ P12
- [ ] 13.1 گدام خشک، سردخانه، آشپزخانه، پاک‌کاری؛ Batch/expiry، FEFO، UOM conversion.
- [ ] 13.2 reserve مواد از استاندارد سازگار نسخه یا reservation غیرledger؛ available=actual-active reservations، جلوگیری race.
- [ ] 13.3 shortage → Material Request → Purchase Order → Purchase Receipt → Purchase Invoice؛ تجمیع خرید چند محفل.
- [ ] 13.4 issue/transfer/consume/return/waste با Stock Entry یا Manufacturing؛ sign-off و variance؛ transfer دوبار هزینه نشود.
- [ ] 13.5 stock count/reconciliation، expiry quarantine، alerts و valuation.
**پذیرش:** نیاز 75kg و موجودی آزاد60 → shortage15؛ دو event موجودی مشترک را دوبار reserve نکنند؛ فقط مواد مصرف‌شده هزینه event.

## P14 — کارمندان، دارایی و حفظ‌الصحه | تکمیلی؛ P09/P13
- [ ] 14.1 HRMS Employee/Shift/Attendance، نقش هر محفل، کارمند موقت و برنامه شیفت.
- [ ] 14.2 wage rule monthly/daily/per event/hour، overtime، payroll mapping، no double cost.
- [ ] 14.3 Asset/Item reusable، allocation، issue/return، damage/loss، maintenance و blackout.
- [ ] 14.4 کارت صحت/expiry، checklist نظافت، برق، جنراتور، سوخت و مصرف.
**پذیرش:** کارمند/دارایی exclusive همزمان دو محفل نگیرد؛ معاش یک بار ثبت شود؛ تجهیزات خراب قابل تخصیص نباشد.

## P15 — داشبورد و گزارشات | پایه MVP + پیشرفته؛ P11/P13/P14
- [ ] 15.1 Manager Workspace: امروز/آینده، occupancy، approval، وصولی و بدهی، cancellation.
- [ ] 15.2 Sales/Reception/Kitchen/Store/Event/HR boards، conversion و pending tasks.
- [ ] 15.3 Event P&L: revenue realized، direct costs، gross margin، optional allocated overhead/net، budget vs actual.
- [ ] 15.4 report company/branch/hall/event/date/type، drill-down، CSV/PDF با permission، pagination و index tuning.
**پذیرش:** dashboard با ledger برابر، پذیرش سود را نبیند، شمسی/میلادی یک بازه، cancellation/advance درآمد غلط نشود.

## P16 — بومی‌سازی افغانستان | ضروری به‌صورت پیوسته از P01
- [ ] 16.1 دری، پشتو، انگلیسی، RTL و translation طبق نسخه؛ فونت مجاز.
- [ ] 16.2 Jalali input/display، نام ماه‌های افغانستان، leap/round-trip، Asia/Kabul، شنبه-جمعه قابل تنظیم.
- [ ] 16.3 AFN، UOM محلی (سیر با ضریب قابل تنظیم)، currency precision و exchange rate.
- [ ] 16.4 قرارداد/پیش‌فاکتور/BEO در A4، receipt A5/حرارتی؛ header، signature، شماره/نسخه و language.
- [ ] 16.5 local compliance registry: hours, fee limits, hygiene و source/effective date/approval؛ عدم تعمیم ملی بدون تایید.
**پذیرش:** شمسی/میلادی round-trip در مرز سال؛ PDF دری/پشتو خوانا؛ قرارداد تاریخی نرخ و داده خود را حفظ کند.

## P17 — امنیت، تست و استقرار | ضروری؛ همه MVP
- [ ] 17.1 API/list/report/print permission bypass، cross-branch/company، attachments، unauthorized approval، CSRF/secret/rate controls.
- [ ] 17.2 concurrent booking/stock، retry و duplicate invoice، failed job recovery، latency/load و rollback.
- [ ] 17.3 custom image/production Compose pinned، HTTPS، worker/scheduler health، monitoring و backup/restore؛ LAN مستقل از اینترنت، offline واقعی جدا.
- [ ] 17.4 migration روی test copy، dry run/rollback، outage/recovery، changelog؛ بدون deploy/push نامجاز.
**پذیرش:** fresh install/upgrade/restore همراه attachment، retry بدون duplicate، traceability کامل؛ commit/push/deploy مطابق مجوز.

## P18 — پایلوت و توسعه بعدی | ضروری + آینده
- [ ] 18.1 setup wizard، company/hall/menu/rules/accounts/roles؛ seed test، import Excel با validation.
- [ ] 18.2 UAT صالون کوچک rental-only و صالون چند سالن catering؛ نمونه فرم/منو/قرارداد واقعی و تایید حسابدار؛ آموزش نقش‌ها.
- [ ] 18.3 Go/No-Go، رفع موارد بحرانی/بالا و regression، تایید مالک.
- [ ] 18.4 فقط بعد از MVP: portal، رزرو آنلاین، reminder opt-in، API موبایل React Native، offline sync با conflict policy، SaaS site isolation و analytics.
**پذیرش:** سه محفل end-to-end، بدون شکاف بحرانی امنیتی/مالی/رزرو؛ ledger reconcile و restore پاس.

## نقشه انتشار
- R0: P00-P02: ممیزی، زیربنا و منابع.
- R1: P03-P08: مشتری، رزرو، منو، قیمت، قرارداد، بیعانه و تعداد.
- R2 MVP: P09-P11 + P15 پایه + P16 ضروری + P17 + P18 پایلوت. چرخه مراجعه تا تصفیه؛ هزینه مواد دستی مرتبط با Project.
- R3: P12-P14 + گزارش پیشرفته P15 و سخت‌سازی؛ مدیریت خودکار آشپزخانه، گدام و مفاد.
- R4: P18.4 امکانات جدید.
P16 و تست‌ها از آغاز پیوسته اجرا شوند، نه فقط در انتها.

## سناریوهای E2E اجباری
1. صالون کوچک بدون آشپزخانه: کرایه ثابت از رزرو تا تصفیه.
2. صالون بزرگ: مردانه/زنانه، 500 تضمینی، 530 واقعی، نرخ350، کرایه10000، خدمات5000، تخفیف5000 و بیعانه50000؛ total195500/outstanding145500 پیش از tax.
3. دو نوبت، buffer و resource shared؛ simultaneous confirm فقط یک تایید؛ hold expiry.
4. تغییر تاریخ ناموفق، حفظ رزرو اولیه، لغو و refund/credit با اسناد اصلاحی.
5. تغییر rate/menu/policy آینده پس از قرارداد؛ snapshot تاریخی بدون تغییر.
6. خرید نسیه و مصرف75kg، برگشت و ضایعات؛ no duplicate stock ledger.
7. محفل ختم شده دارای بدهی؛ پرداخت قسمی بعدی، overpayment credit.
8. نقش‌های شعب جدا، cashier, chef, manager؛ API/report/print نامجاز رد.
9. تاریخ شمسی/میلادی مرز سال و عبور از نیمه‌شب، زبان‌های RTL.
10. migration/backup/restore/retry و قطع اتصال.

## Definition of Done
- [ ] ممیزی مدل واقعی و عدم تکرار هسته؛ معیارهای پذیرش پاس.
- [ ] test-first، regression، UI و API، permission، همزمانی، edge cases؛ مشکلات قبلی جدا.
- [ ] fixtures/migrations/print reproducible، rollback و privacy؛ no secrets.
- [ ] گزارش فایل‌ها و DocTypeها، test commands و counts، تغییرات، ریسک، blockers و فاز بعدی؛ commit محدود.
- [ ] بدون ادعای تکمیل فاز وقتی شرط پذیرش پاس نشده؛ بدون deployment نامجاز.

## دستور مشترک به عامل توسعه
ابتدا P00 و مستندات واقعی پروژه را بخوان. برای هر Task کوچک مسیر فایل واقعی، interfaces و failing test را تعیین کن. قابلیت آماده ERPNext/Frappe/HRMS/Banquet را استفاده کن، custom app مستقل و استاندارد workflow/permission را حفظ کن. تست-first، migration test، idempotency، policy snapshot و audit را اجرا کن. تغییر محدود، گزارش دقیق و commit مجاز ارائه بده؛ اگر criteria پاس نشد فاز را تکمیل‌شده اعلام نکن. هیچ push/deploy یا تغییر داده تولید بدون مجوز. تغییر معماری مهم را قبل از اقدام مشخص کن.

## منابع رسمی
- https://github.com/aliraxa29/banquet_management_system
- https://github.com/frappe/erpnext
- https://github.com/frappe/frappe
- https://github.com/frappe/hrms
- https://github.com/frappe/frappe_docker
- https://docs.frappe.io/framework/user/en/basics/apps
- https://docs.frappe.io/framework/user/en/python-api/hooks
- https://docs.frappe.io/framework/user/en/api/database
- https://docs.frappe.io/framework/user/en/basics/users-and-permissions
- https://docs.frappe.io/framework/v15/user/en/guides/app-development/how-to-create-custom-fields-during-app-installation
- https://docs.frappe.io/framework/user/en/desk/printing
- https://docs.frappe.io/erpnext/advance-payment-entry
- https://docs.frappe.io/erpnext/payment-entry
- https://docs.frappe.io/erpnext/sales-invoice
- https://docs.frappe.io/erpnext/project-profitability
- https://docs.frappe.io/erpnext/production-plan
- https://docs.frappe.io/erpnext/stock-entry

محدودیت پس از P00: محیط نصب و سورس محلی ممیزی شد؛ صحت تنظیمات حسابداری و مقررات محلی و مسیر تجاری کامل باید در فازهای بعد و پایلوت تایید شود.
