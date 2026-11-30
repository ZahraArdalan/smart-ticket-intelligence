# Smart Ticket Intelligence System

An AI-powered IT support ticket classification and priority prediction system built with Python and Machine Learning.

**Live Demo:** [Try the Application](https://smart-ticket-intelligence-7veufhr2d8pbjw2w4kxalz.streamlit.app/)

## Features

- Automatic IT ticket category classification
- Ticket priority prediction
- Suggested troubleshooting actions
- Interactive dashboard
- Ticket history
- Model performance visualization
- Light and dark themes

## Technologies

- Python
- Pandas
- Scikit-learn
- TF-IDF
- Linear Support Vector Machine (SVM)
- Streamlit
- Plotly

## Machine Learning Models

Two machine learning models are used in this project:

1. **Ticket Category Classification:** Predicts the most relevant category for an IT support ticket.
2. **Ticket Priority Prediction:** Predicts the priority level of a ticket.

## Project Structure

```text
smart-ticket-intelligence/
├── app/
│   └── streamlit_app.py
├── data/
│   └── train-00000-of-00001.parquet
├── models/
│   ├── ticket_category_model.joblib
│   └── ticket_priority_model.joblib
├── notebooks/
├── requirements.txt
├── .gitignore
└── README.md
```

## Installation

Clone the repository:

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
cd smart-ticket-intelligence
```

Create a virtual environment:

```bash
python -m venv .venv
```

Activate the virtual environment:

**Windows (PowerShell):**

```powershell
.venv\Scripts\activate
```

Install the required dependencies:

```bash
pip install -r requirements.txt
```

## Run the Application

Start the Streamlit application:

```bash
streamlit run app/streamlit_app.py
```

## Model Evaluation

The following results were obtained on the validation dataset:

| Model                   | Accuracy | Macro F1 |
| ----------------------- | -------: | -------: |
| Category Classification |      93% |      92% |
| Priority Prediction     |   68.45% |   68.51% |

**Note:** These metrics represent the performance of the models on the validation dataset.

## Dataset

This project uses the **IT Ticket Triage** dataset from Hugging Face.

[View Dataset on Hugging Face](https://huggingface.co/datasets/shreyabatra6/it-ticket-triage)

---

# سیستم هوشمند دسته‌بندی تیکت‌ها

یک سیستم هوشمند مبتنی بر هوش مصنوعی و یادگیری ماشین برای دسته‌بندی تیکت‌های پشتیبانی فناوری اطلاعات و پیش‌بینی سطح اولویت آن‌ها که با استفاده از Python توسعه داده شده است.

**دموی آنلاین:** [مشاهده و اجرای برنامه](https://smart-ticket-intelligence-7veufhr2d8pbjw2w4kxalz.streamlit.app/)

## قابلیت‌ها

- دسته‌بندی خودکار تیکت‌های پشتیبانی فناوری اطلاعات
- پیش‌بینی سطح اولویت تیکت‌ها
- ارائه پیشنهادهایی برای عیب‌یابی و رفع مشکلات
- داشبورد تعاملی
- ذخیره و نمایش تاریخچه تیکت‌ها
- نمایش بصری عملکرد مدل‌های یادگیری ماشین
- پشتیبانی از تم روشن و تاریک

## فناوری‌های استفاده‌شده

- Python
- Pandas
- Scikit-learn
- TF-IDF
- Linear Support Vector Machine (SVM)
- Streamlit
- Plotly

## مدل‌های یادگیری ماشین

در این پروژه از دو مدل یادگیری ماشین استفاده شده است:

1. **دسته‌بندی تیکت‌ها:** پیش‌بینی مرتبط‌ترین دسته برای هر تیکت پشتیبانی فناوری اطلاعات.
2. **پیش‌بینی اولویت تیکت‌ها:** پیش‌بینی سطح اولویت هر تیکت.

## ساختار پروژه

```text
smart-ticket-intelligence/
├── app/
│   └── streamlit_app.py
├── data/
│   └── train-00000-of-00001.parquet
├── models/
│   ├── ticket_category_model.joblib
│   └── ticket_priority_model.joblib
├── notebooks/
├── requirements.txt
├── .gitignore
└── README.md
```

## نصب و راه‌اندازی

ابتدا مخزن پروژه را از گیت‌هاب دریافت کنید:

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
cd smart-ticket-intelligence
```

یک محیط مجازی ایجاد کنید:

```bash
python -m venv .venv
```

محیط مجازی را فعال کنید:

**ویندوز (PowerShell):**

```powershell
.venv\Scripts\activate
```

سپس کتابخانه‌های موردنیاز را نصب کنید:

```bash
pip install -r requirements.txt
```

## اجرای برنامه

برای اجرای برنامه از دستور زیر استفاده کنید:

```bash
streamlit run app/streamlit_app.py
```

## ارزیابی مدل‌ها

نتایج به‌دست‌آمده روی مجموعه داده اعتبارسنجی به شرح زیر است:

| مدل               | دقت (Accuracy) | میانگین F1 (Macro F1) |
| ----------------- | -------------: | --------------------: |
| دسته‌بندی تیکت‌ها |            93% |                   92% |
| پیش‌بینی اولویت   |         68.45% |                68.51% |

**توضیح:** این معیارها نشان‌دهنده عملکرد مدل‌ها روی مجموعه داده اعتبارسنجی هستند.

## مجموعه داده

در این پروژه از مجموعه داده **IT Ticket Triage** موجود در Hugging Face استفاده شده است.

[مشاهده مجموعه داده در Hugging Face](https://huggingface.co/datasets/shreyabatra6/it-ticket-triage)
