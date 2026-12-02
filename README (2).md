# 💼 Қызметкерлердің жұмыс уақытын есепке алу және еңбекақы есептеу жүйесі

![Python](https://img.shields.io/badge/Python-3.8%2B-blue)
![SQLite](https://img.shields.io/badge/DB-SQLite-green)
![Tkinter](https://img.shields.io/badge/GUI-Tkinter-orange)

Л. Н. Гумилев атындағы Еуразия ұлттық университеті, Ақпараттық технологиялар факультеті,
Жасанды интеллект технологиялары кафедрасы.
**Пән:** Деректер базасы және SQL сұратымдар (курстық жұмыс).

**Авторлар:** Уалиева Балжана, Талапхан Дина  
**Ғылыми жетекші:** Елибаева Г.К.

## 📌 Сипаттама
Python, SQLite және Tkinter негізінде жасалған бағдарлама. Қызметкерлер туралы мәлімет сақтауға,
жұмыс уақытын тіркеуге және сағаттық жүйе бойынша жалақыны автоматты есептеуге мүмкіндік береді.
Пайдаланушыға SQL жазудың қажеті жоқ, барлығы графикалық интерфейс арқылы орындалады.

## ✨ Мүмкіндіктер
| Қойынды | Қызметі |
|---|---|
| **Қызметкерлер** | қосу, сағаттық ақыны өзгерту, жою |
| **Жұмыс уақыты** | күн, басталу/аяқталу уақытын тіркеу, сағатты автоматты есептеу |
| **Еңбекақы** | ай (`ЖЖЖЖ-АА`) бойынша есептеу, нәтижені `Salary` кестесіне сақтау, жалпы сома |

Формула: **Жалпы жалақы = Жалпы жұмыс сағаты × Сағаттық төлемақы**

## 🗄️ Деректер базасының құрылымы
```mermaid
erDiagram
    Employees ||--o{ WorkTime : "employee_id"
    Employees ||--o{ Salary : "employee_id"
    Employees {
        INTEGER employee_id PK
        TEXT full_name
        TEXT position
        TEXT department
        TEXT hire_date
        INTEGER hourly_rate
    }
    WorkTime {
        INTEGER work_id PK
        INTEGER employee_id FK
        TEXT work_date
        TEXT start_time
        TEXT end_time
        INTEGER hours
    }
    Salary {
        INTEGER salary_id PK
        INTEGER employee_id FK
        TEXT month
        INTEGER total_hours
        INTEGER hourly_rate
        INTEGER total_salary
    }
```

## 🚀 Іске қосу
Қосымша кітапхана қажет емес (`tkinter` және `sqlite3` Python-мен бірге келеді).

```bash
git clone https://github.com/<ЛОГИНІҢ>/employee-payroll.git
cd employee-payroll
python main.py
```
Алғашқы іске қосқанда `payroll.db` өзі құрылады және 10 қызметкер енгізіледі.

## 📁 Жоба құрылымы
```
employee-payroll/
├── main.py            # Tkinter интерфейсі
├── database.py        # SQLite: кестелер және SQL сұраныстары
├── requirements.txt
├── .gitignore
└── README.md
```

## ⬆️ GitHub-қа жүктеу (PyCharm-ның GitHub логинінсіз)
PyCharm GitHub-қа кірмесе, `publish_to_github.py` файлын Run етіңіз. Скрипт `git init`, `commit` және `push` әрекеттерін өзі орындайды.
Қажет: [Git](https://git-scm.com/downloads), GitHub-та бос репозиторий және Personal Access Token (`repo` рұқсатымен).

## 🌐 GitHub Pages (сайт ретінде ашылады)
`index.html` — толық веб-нұсқа (SQLite браузер ішінде, [sql.js](https://github.com/sql-js/sql.js)). Серверсіз жұмыс істейді.
1. Репозиторийді GitHub-қа жүктеңіз (`publish_to_github.py`).
2. GitHub-та репозиторийге кіріп: `Settings → Pages → Build and deployment → Source: Deploy from a branch`.
3. `Branch: main`, папка `/ (root)` таңдап, `Save` басыңыз.
4. 1–2 минуттан кейін сайт ашылады: `https://<ЛОГИН>.github.io/employee-payroll/`
