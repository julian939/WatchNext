# WatchNext

KI-gestütztes Film- und Serienempfehlungssystem mit AWS.

## Frontend

http://watchnext-frontend-1a98a8b9.s3-website.eu-central-1.amazonaws.com/

## Architektur

- **Frontend:** React (S3 Website Hosting)
- **Backend:** AWS Lambda (Python)
- **Datenbank:** DynamoDB
- **KI:** AWS Bedrock (Claude)
- **API:** API Gateway
- **IaC:** Terraform

## Voraussetzungen

- AWS Account
- Terraform installiert
- AWS CLI konfiguriert (`aws configure`)
- Node.js installiert

## Installation

### 1. Repository klonen
```bash
git clone https://github.com/julian939/watchnext.git
cd watchnext
```

### 2. Lambda vorbereiten
```bash
cd lambda
zip lambda.zip main.py
```

### 3. Infrastruktur deployen
```bash
cd ../terraform
terraform init
terraform apply
```

### 4. Frontend bauen und hochladen
```bash
cd ../frontend
npm install
npm run build
aws s3 sync build s3://BUCKET_NAME --delete
```

Den Bucket-Namen findest du mit `terraform output frontend_url`.

## Nutzung

1. Öffne die Frontend-URL im Browser
2. Füge Filme/Serien mit Bewertung hinzu
3. Wähle ein Genre (optional)
4. Klicke auf "Empfehlungen generieren"

## API Endpoints

| Methode | Pfad | Beschreibung |
|---------|------|--------------|
| GET | /history | Watch-History abrufen |
| POST | /history | Film/Serie hinzufügen |
| DELETE | /history | Eintrag löschen |
| POST | /recommend | KI-Empfehlungen generieren |
