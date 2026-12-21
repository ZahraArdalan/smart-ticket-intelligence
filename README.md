# Smart Ticket Intelligence System

An AI-powered IT support ticket management system that combines Machine Learning, FastAPI, PostgreSQL, and LLM-powered agents to automate ticket classification, priority prediction, and IT support workflows.



## Features

- Automatic IT ticket category classification.
- Ticket priority prediction (Low, Medium, High, Critical).
- AI-assisted ticket creation and management.
- Suggested troubleshooting actions.
- Secure user registration and login using JWT authentication.
- Password hashing with Argon2.
- Role-based access control for administrators and regular users.
- Ticket ownership, status tracking, and history.
- Interactive admin dashboard.
- AI Agent powered by LangGraph and Cloudflare Workers AI.
- Retrieval-Augmented Generation (RAG) for IT knowledge retrieval.
- Telegram notifications for newly created tickets.
- Model performance visualization.
- Light and dark themes.

## Technologies

| Component | Technologies |
|---|---|
| Programming Language | Python |
| Frontend | Streamlit |
| Backend API | FastAPI |
| Database | PostgreSQL |
| ORM | SQLAlchemy |
| Database Migrations | Alembic |
| Authentication | JWT, Argon2 |
| Machine Learning | Scikit-learn |
| Text Representation | TF-IDF |
| Classification Algorithm | Linear Support Vector Machine (SVM) |
| AI Agent | LangGraph, LangChain |
| LLM Integration | Cloudflare Workers AI |
| Vector Database | ChromaDB |
| Embeddings | Sentence Transformers |
| Data Processing | Pandas, NumPy |
| Visualization | Plotly |

## Machine Learning Models

Two machine learning models are used in this project:

1. **Ticket Category Classification:** Predicts the most relevant category for an IT support ticket.
2. **Ticket Priority Prediction:** Predicts the priority level of a ticket.

The trained models are stored in the `models/` directory.

### Model Evaluation

The following results were obtained on the validation dataset:

| Model | Accuracy | Macro F1 |
|---|---:|---:|
| Category Classification | 93% | 92% |
| Priority Prediction | 68.45% | 68.51% |

**Note:** These metrics represent the performance of the models on the validation dataset.

## Project Structure

```text
smart-ticket-intelligence/
│
├── app/
│   └── streamlit_app.py
│
├── backend/
│   ├── knowledge_base/
│   ├── agent_service.py
│   ├── ai_service.py
│   ├── auth.py
│   ├── auth_routes.py
│   ├── database.py
│   ├── database_tools.py
│   ├── dependencies.py
│   ├── main.py
│   ├── models.py
│   ├── notification_service.py
│   ├── rag_service.py
│   ├── schemas.py
│   └── security.py
│
├── data/
├── migrations/
│   └── versions/
├── models/
│   ├── ticket_category_model.joblib
│   └── ticket_priority_model.joblib
│
├── notebooks/
├── src/
├── .streamlit/
│   └── config.toml
│
├── create_admin.py
├── alembic.ini
├── requirements.txt
├── requirements-backend.txt
├── .env.example
├── .gitignore
└── README.md
```

## Installation and Setup

### 1. Prerequisites

Install the following:

- Python 3.11 or a compatible version supported by the project dependencies.
- PostgreSQL.
- Git.

### 2. Clone the Repository

```bash
git clone https://github.com/ZahraArdalan/smart-ticket-intelligence.git
cd smart-ticket-intelligence
```

### 3. Create a Virtual Environment

```bash
python -m venv .venv
```

Activate it on Windows PowerShell:

```powershell
.venv\Scripts\Activate.ps1
```

### 4. Install Dependencies

Install both frontend and backend dependencies:

```bash
python -m pip install --upgrade pip
pip install -r requirements.txt
pip install -r requirements-backend.txt
```

### 5. Configure PostgreSQL

Create a PostgreSQL database:

```sql
CREATE DATABASE smart_ticket_db;
```

You can use pgAdmin or the PostgreSQL command line to create the database.

### 6. Configure Environment Variables

Create your local `.env` file:

```powershell
Copy-Item .env.example .env
```

Open `.env` and configure your own database credentials and application settings:

```env
DB_USER=postgres
DB_PASSWORD=your_postgresql_password
DB_HOST=localhost
DB_PORT=5432
DB_NAME=smart_ticket_db

JWT_SECRET_KEY=your_secure_random_secret
JWT_ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30

API_BASE_URL=http://127.0.0.1:8000
```

Generate a secure JWT secret for your installation.

**Important:** Never upload your actual `.env` file or API credentials to GitHub.

### 7. Run Database Migrations

Create the required database tables:

```bash
alembic upgrade head
```

### 8. Create the Administrator Account

Run:

```bash
python create_admin.py
```

Enter the administrator email and password when prompted.

Regular users can register through the application. Administrator accounts are created separately.

## Running the Application

The backend and frontend must run in separate terminals.

### Terminal 1: Start the Backend

```bash
uvicorn backend.main:app --reload
```

Backend API:

http://127.0.0.1:8000

Interactive API documentation:

http://127.0.0.1:8000/docs

Health check:

http://127.0.0.1:8000/health

### Terminal 2: Start the Frontend

```bash
streamlit run app/streamlit_app.py
```

Open the local URL displayed in the terminal to use the application.

## AI Agent Configuration

The AI Agent uses LangGraph, LangChain, and Cloudflare Workers AI.

Add your Cloudflare credentials to `.env`:

```env
CLOUDFLARE_ACCOUNT_ID=your_cloudflare_account_id
CLOUDFLARE_API_TOKEN=your_cloudflare_api_token
```

Valid Cloudflare credentials are required for Agent functionality.

## RAG Knowledge Base

The project includes a Retrieval-Augmented Generation (RAG) component for retrieving relevant IT troubleshooting information.

Technologies:

- ChromaDB for vector storage.
- Sentence Transformers for text embeddings.
- LangChain for retrieval integration.

The embedding model may be downloaded automatically during its first initialization. An internet connection and additional disk space are required.

The generated vector store is located at:

```text
backend/knowledge_base/vector_store/
```

This generated directory is excluded from Git.

## Telegram Notifications

Telegram notifications can be configured by adding the following values to `.env`:

```env
TELEGRAM_BOT_TOKEN=your_bot_token
TELEGRAM_CHAT_ID=your_chat_id
TELEGRAM_PROXY=
```

A proxy can be configured if required by your network.

## Dataset

This project uses the **IT Ticket Triage** dataset from Hugging Face.

[View Dataset on Hugging Face](https://huggingface.co/datasets/shreyabatra6/it-ticket-triage)

## Security

- Passwords are hashed using Argon2.
- JWT is used for authentication.
- Role-based access control protects administrator operations.
- Database credentials and API keys must be configured locally.
- The `.env` file is excluded from version control.

## License

This project is available for educational and portfolio purposes. An explicit open-source license should be added if reuse and redistribution are intended.

---

# سیستم هوشمند مدیریت و دسته‌بندی تیکت‌ها

یک سیستم هوشمند مدیریت تیکت‌های پشتیبانی فناوری اطلاعات است که با ترکیب یادگیری ماشین، FastAPI، پایگاه داده PostgreSQL و عامل‌های هوش مصنوعی مبتنی بر مدل‌های زبانی، فرآیند دسته‌بندی تیکت‌ها، پیش‌بینی سطح اولویت و مدیریت درخواست‌های پشتیبانی را خودکار می‌کند.



## قابلیت‌ها

- دسته‌بندی خودکار تیکت‌های پشتیبانی فناوری اطلاعات.
- پیش‌بینی سطح اولویت تیکت‌ها در چهار سطح کم، متوسط، زیاد و بحرانی.
- ایجاد و مدیریت تیکت با کمک هوش مصنوعی.
- ارائه پیشنهادهای عیب‌یابی و رفع مشکلات.
- ثبت‌نام و ورود امن کاربران با استفاده از JWT.
- هش‌کردن رمزهای عبور با الگوریتم Argon2.
- مدیریت دسترسی مبتنی بر نقش برای مدیر سیستم و کاربران عادی.
- مدیریت مالکیت تیکت‌ها، وضعیت و تاریخچه آن‌ها.
- داشبورد تعاملی مدیر سیستم.
- عامل هوش مصنوعی مبتنی بر LangGraph و Cloudflare Workers AI.
- استفاده از معماری تولید تقویت‌شده با بازیابی (RAG) برای جست‌وجو در دانش فنی.
- ارسال اعلان تلگرامی هنگام ایجاد تیکت جدید.
- نمایش بصری عملکرد مدل‌های یادگیری ماشین.
- پشتیبانی از تم روشن و تاریک.

## فناوری‌های استفاده‌شده

| بخش | فناوری‌ها |
|---|---|
| زبان برنامه‌نویسی | Python |
| رابط کاربری | Streamlit |
| بک‌اند و API | FastAPI |
| پایگاه داده | PostgreSQL |
| ORM | SQLAlchemy |
| مدیریت تغییرات دیتابیس | Alembic |
| احراز هویت | JWT و Argon2 |
| یادگیری ماشین | Scikit-learn |
| نمایش متون | TF-IDF |
| الگوریتم دسته‌بندی | Linear Support Vector Machine (SVM) |
| عامل هوش مصنوعی | LangGraph و LangChain |
| اتصال به مدل زبانی | Cloudflare Workers AI |
| پایگاه داده برداری | ChromaDB |
| مدل‌های تعبیه‌سازی متن | Sentence Transformers |
| پردازش داده | Pandas و NumPy |
| مصورسازی | Plotly |

## مدل‌های یادگیری ماشین

در این پروژه از دو مدل یادگیری ماشین استفاده شده است:

1. **دسته‌بندی تیکت‌ها:** مدل، موضوع و توضیحات هر تیکت را بررسی می‌کند و مرتبط‌ترین دسته را پیش‌بینی می‌کند.
2. **پیش‌بینی اولویت تیکت‌ها:** مدل با توجه به محتوای تیکت، سطح اولویت آن را تخمین می‌زند.

مدل‌های آموزش‌دیده در پوشه `models/` ذخیره شده‌اند.

### ارزیابی مدل‌ها

نتایج به‌دست‌آمده روی مجموعه داده اعتبارسنجی:

| مدل | دقت (Accuracy) | میانگین F1 (Macro F1) |
|---|---:|---:|
| دسته‌بندی تیکت‌ها | 93% | 92% |
| پیش‌بینی اولویت | 68.45% | 68.51% |

**توضیح:** این معیارها نشان‌دهنده عملکرد مدل‌ها روی مجموعه داده اعتبارسنجی هستند.

## ساختار پروژه

پروژه از دو بخش اصلی تشکیل شده است:

- **Frontend:** رابط کاربری و داشبورد که با Streamlit توسعه داده شده است.
- **Backend:** سرویس پردازش درخواست‌ها، احراز هویت، مدیریت تیکت‌ها، پیش‌بینی هوشمند و ارتباط با دیتابیس که با FastAPI پیاده‌سازی شده است.

پوشه `migrations/` برای مدیریت تغییرات ساختار دیتابیس، پوشه `models/` برای نگهداری مدل‌های آموزش‌دیده و پوشه `backend/knowledge_base/` برای اجزای مربوط به پایگاه دانش استفاده می‌شود.

## نصب و راه‌اندازی

### ۱. پیش‌نیازها

برای اجرای پروژه به موارد زیر نیاز دارید:

- Python نسخه 3.11 یا نسخه سازگار با وابستگی‌های پروژه.
- PostgreSQL.
- Git.

### ۲. دریافت پروژه از GitHub

```bash
git clone https://github.com/ZahraArdalan/smart-ticket-intelligence.git
cd smart-ticket-intelligence
```

### ۳. ایجاد محیط مجازی

```bash
python -m venv .venv
```

فعال‌سازی محیط مجازی در ویندوز و PowerShell:

```powershell
.venv\Scripts\Activate.ps1
```

### ۴. نصب کتابخانه‌ها

برای نصب وابستگی‌های رابط کاربری و بک‌اند:

```bash
python -m pip install --upgrade pip
pip install -r requirements.txt
pip install -r requirements-backend.txt
```

### ۵. تنظیم PostgreSQL

ابتدا یک دیتابیس با نام زیر ایجاد کنید:

```sql
CREATE DATABASE smart_ticket_db;
```

برای این کار می‌توانید از pgAdmin یا محیط خط فرمان PostgreSQL استفاده کنید.

### ۶. تنظیم متغیرهای محیطی

از فایل نمونه، فایل تنظیمات شخصی خود را ایجاد کنید:

```powershell
Copy-Item .env.example .env
```

سپس فایل `.env` را باز کرده و اطلاعات دیتابیس و تنظیمات برنامه را وارد کنید:

```env
DB_USER=postgres
DB_PASSWORD=your_postgresql_password
DB_HOST=localhost
DB_PORT=5432
DB_NAME=smart_ticket_db

JWT_SECRET_KEY=your_secure_random_secret
JWT_ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30

API_BASE_URL=http://127.0.0.1:8000
```

برای هر نصب باید یک کلید محرمانه و امن برای JWT تولید شود.

**نکته امنیتی:** فایل واقعی `.env` و کلیدهای API نباید در GitHub منتشر شوند.

### ۷. اجرای Migrationهای دیتابیس

برای ایجاد جدول‌های موردنیاز:

```bash
alembic upgrade head
```

### ۸. ساخت حساب مدیر سیستم

دستور زیر را اجرا کنید:

```bash
python create_admin.py
```

سپس ایمیل و رمز عبور مدیر سیستم را وارد کنید.

کاربران عادی از طریق فرم ثبت‌نام برنامه حساب کاربری ایجاد می‌کنند و حساب مدیر به‌صورت جداگانه ساخته می‌شود.

## اجرای برنامه

برای اجرای پروژه باید بک‌اند و فرانت‌اند را در دو ترمینال جداگانه اجرا کنید.

**ترمینال اول: اجرای Backend**

```bash
uvicorn backend.main:app --reload
```

آدرس API:

http://127.0.0.1:8000

مستندات تعاملی API:

http://127.0.0.1:8000/docs

بررسی وضعیت سرویس:

http://127.0.0.1:8000/health

**ترمینال دوم: اجرای Frontend**

```bash
streamlit run app/streamlit_app.py
```

پس از اجرا، آدرس محلی نمایش‌داده‌شده در ترمینال را در مرورگر باز کنید.

## تنظیمات عامل هوش مصنوعی (AI Agent)

عامل هوش مصنوعی پروژه با استفاده از LangGraph، LangChain و سرویس Cloudflare Workers AI پیاده‌سازی شده است.

برای فعال‌سازی این قابلیت، اطلاعات Cloudflare را در فایل `.env` وارد کنید:

```env
CLOUDFLARE_ACCOUNT_ID=your_cloudflare_account_id
CLOUDFLARE_API_TOKEN=your_cloudflare_api_token
```

برای استفاده از قابلیت Agent، داشتن اطلاعات معتبر Cloudflare ضروری است.

## پایگاه دانش و معماری RAG

در این پروژه از معماری Retrieval-Augmented Generation یا RAG استفاده شده است تا عامل هوش مصنوعی بتواند اطلاعات مرتبط با مشکلات و راهکارهای پشتیبانی فناوری اطلاعات را از پایگاه دانش بازیابی کند.

فناوری‌های اصلی این بخش:

- **ChromaDB:** ذخیره‌سازی و جست‌وجوی برداری اطلاعات.
- **Sentence Transformers:** تولید بردارهای عددی (Embedding) از متن.
- **LangChain:** مدیریت فرآیند بازیابی اطلاعات.

مدل تعبیه‌سازی متن ممکن است در اولین اجرا به‌صورت خودکار دانلود شود؛ بنابراین اتصال اینترنت و فضای ذخیره‌سازی کافی موردنیاز است.

## اعلان‌های تلگرام

برای فعال‌سازی اعلان‌های تلگرامی، اطلاعات ربات را در فایل `.env` وارد کنید:

```env
TELEGRAM_BOT_TOKEN=your_bot_token
TELEGRAM_CHAT_ID=your_chat_id
TELEGRAM_PROXY=
```

در صورت نیاز به پراکسی، می‌توانید مقدار مربوط به آن را نیز تنظیم کنید.

## مجموعه داده

در این پروژه از مجموعه داده **IT Ticket Triage** موجود در Hugging Face استفاده شده است.

[مشاهده مجموعه داده در Hugging Face](https://huggingface.co/datasets/shreyabatra6/it-ticket-triage)

## امنیت

- رمزهای عبور با الگوریتم Argon2 هش می‌شوند.
- احراز هویت کاربران با JWT انجام می‌شود.
- دسترسی به عملیات مدیریتی با سیستم نقش‌محور کنترل می‌شود.
- اطلاعات اتصال دیتابیس و کلیدهای API باید به‌صورت محلی تنظیم شوند.
- فایل `.env` از کنترل نسخه Git مستثنا شده است.

