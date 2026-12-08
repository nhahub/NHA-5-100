# RepairIQ — ابدأ من هنا

**Junior Data Analysis · DEPI Round 5**
**قائد الفريق:** Mohamed Elsayed Ibrahim Eltelp

دي النسخة المجمعة من مشروع تحليل إصلاح الإلكترونيات. جهّزنا البيانات في Python وبنينا داشبورد Power BI من خمس صفحات، وعرض المناقشة من ٢٥ سلايد. الـNotebook بتربط بينهم بعينة بيانات وحسابات ورسوم من نفس المصدر.

## الملفات اللي تفتحها

| لو عايز | افتح |
| --- | --- |
| تبدأ من الداشبورد | [RepairIQ.pbip](powerbi/RepairIQ.pbip). افتحه من Power BI Desktop على ويندوز واضغط **Home → Refresh**. |
| تشوف البيانات والتحليل ببايثون | [RepairIQ-Data-Analysis.ipynb](notebooks/RepairIQ-Data-Analysis.ipynb). فيه النتائج والجداول والرسوم محفوظة. |
| تعرض قدام اللجنة | [PowerPoint](submission/presentation/RepairIQ-Presentation.pptx) أو [PDF](submission/presentation/RepairIQ-Presentation.pdf). العرض ٢٥ سلايد، خمس لكل متحدث. |
| تبعت نص الشرح للفريق | [Speaker Notes بالعربي](submission/presentation/Speaker-Notes-AR.pdf). |
| تسلّم الإنفوجرافيك | [PNG](submission/infographic/RepairIQ-Infographic.png) أو [PDF](submission/infographic/RepairIQ-Infographic.pdf). |
| تسلّم شرح التنفيذ والمقترح | [التوثيق](submission/documentation/RepairIQ-Project-Documentation.pdf) و[الـProposal](submission/documentation/RepairIQ-Project-Proposal.pdf). نسخ Word في نفس المجلد. |
| تراجع السورس والبيانات | [كود Python](scripts/)، [البيانات الأصلية والمنظّفة](data/)، [جداول الأدلة](analysis/)، و[مراجع الموديل](docs/). |

خلّي ترتيب المجلدات زي ما هو بعد فك الضغط. ملف PBIP بيعتمد على المجلدات اللي جنبه، والـNotebook بتقرأ ملف CSV من `data/clean`.

## تشغيل الـNotebook

تقدر تشوف الرسوم والنتائج المحفوظة من رابط الـNotebook. علشان تعيد الحساب، افتح Terminal داخل فولدر المشروع على ويندوز وشغّل:

```powershell
py -m pip install -r notebooks/requirements.txt
py -m jupyterlab notebooks/RepairIQ-Data-Analysis.ipynb
```

اختار **Run All**. النوت بوك بتعرض عينة البيانات وجودتها، نتائج الإصلاح، مقارنة نفس الشهور في 2025 و2026، الماركات داخل فئة واحدة، حواجز قطع الغيار، والعمر حسب الفئة العمرية.

## قبل التسليم الرسمي

- بعد الـRefresh ومع الفلاتر فاضية، راجع الأرقام في **Executive Overview**: **416,282** محاولة، **226,733** إصلاح ناجح، و**54.5%** نجاح.
- لو مطلوب الملف المستقل `RepairIQ.pbix`، اعمله من Power BI Desktop على جهازك باستخدام **File → Save as**، وافتحه تاني للتأكد إن البيانات داخله. حطّه في `powerbi/` مع ملفات المشروع. [خطوات الحفظ](submission/SAVE-PBIX-AR.md)
- فريق DEPI يسلّم على ريبو الشركة المحدد في الدعوة. [Project_DEPI](https://github.com/vhmedagiza/Project_DEPI) هو الريبو اللي اتنشرت عليه ملفات المراجعة. راجع وصول المُقيّم لريبو التسليم.
- تجربة قطع الغيار مقترحة. في المناقشة اعرض النتائج اللي ظهرت في السجلات، وبعدها اشرح إزاي هنقيس التجربة لو اتنفذت.

[فهرس التسليم الكامل وتقسيم الفريق](submission/README.md)
