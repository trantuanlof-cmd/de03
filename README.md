# de03 - Thuc hanh PMNM (De so 4)

- **Ho ten:** Tran Manh Tuan
- **Lop:** D23_TH07
- **MSSV:** DH52302229

## Chay local

    pip install -r requirements.txt
    python app.py

Mo http://localhost:5000

## Chay bang Docker & Docker Compose

    docker build -t tuan2102205/de03-web:1.0 .
    docker compose up -d

Mo http://localhost:8085 (MySQL 8.0 port 3308, named volume db_data)

## Deploy CI/CD

Push len nhanh main (hoac merge Pull Request) -> GitHub Actions kiem tra cu phap Python va goi RENDER_DEPLOY_HOOK de deploy len Render.