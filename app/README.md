# HubSpot Integration

Batch job que sincroniza contactos desde un Golden Report en S3 hacia HubSpot CRM mediante su API de upsert masivo. Se ejecuta como contenedor Docker en AWS Batch.

## Arquitectura

```
S3 (Golden Report .parquet)
        │
        ▼
 ContactServiceImpl         ← Application layer
  ├── lee registros por lotes de 100
  ├── sincroniza con HubSpot Batch Upsert API
  └── guarda log de ejecución en S3
        │
        ▼
S3 (Execution Log .parquet)
```

El proyecto sigue arquitectura hexagonal (ports & adapters):

```
entrypoint.py
├── application/
│   ├── service/           # Lógica de negocio (ContactServiceImpl)
│   ├── builder/           # Construcción del log de ejecución
│   ├── mapper/            # Mapeo de resultados
│   └── result/            # DTOs de resultado
├── domain/
│   ├── model/             # Entidades de dominio
│   ├── port/out/          # Interfaces de salida (puertos)
│   └── exception/         # Excepciones de dominio
└── infraestructure/
    ├── config/            # Variables de entorno y secrets
    ├── controller/        # Punto de entrada al servicio
    └── partner/
        ├── s3/            # Adaptador S3 (lectura Parquet, escritura logs)
        └── hubspot/       # Adaptador HubSpot (batch upsert API)
```

## Variables de entorno

| Variable                 | Descripción                                                  |
|--------------------------|--------------------------------------------------------------|
| `FECHA`                  | Fecha a procesar en formato `YYYY-MM-DD`. Default: hoy       |
| `GOLDEN_BUCKET`          | Bucket S3 donde está el Golden Report                        |
| `GOLDEN_PREFIX`          | Prefijo del Golden Report (ej. `pipeline/golden`)            |
| `LOG_BUCKET`             | Bucket S3 donde se guardan los logs de ejecución             |
| `LOG_PREFIX`             | Prefijo del directorio de logs                               |
| `PARQUET_KEY`            | Prefijo base para los archivos Parquet de log                |
| `SECRET_NAME`            | Nombre del secreto en AWS Secrets Manager con el token de HubSpot |
| `HUBSPOT_BASE_URL`       | URL base de la API de HubSpot                                |
| `HUBSPOT_BATCH_BASE_URL` | URL base para operaciones batch de HubSpot                   |
| `HUBSPOT_BATCH_UPSERT_URL` | Endpoint de upsert masivo de contactos                     |

El secreto en Secrets Manager debe tener la siguiente estructura:
```json
{ "token": "<hubspot-private-app-token>" }
```

El Golden Report se lee desde:
```
s3://<GOLDEN_BUCKET>/<GOLDEN_PREFIX>/year=<YYYY>/month=<M>/day=<D>/data_0.parquet
```

## Ejecución en AWS Batch

El job se ejecuta mediante AWS Batch con la siguiente definición:

```json
{
  "JobName": "TO_HUBSPOT",
  "JobQueue": "arn:aws:batch:us-east-1:992382450203:job-queue/pdp-analytics-batch-job-export-hubspot-queue",
  "JobDefinition": "arn:aws:batch:us-east-1:992382450203:job-definition/pdp-analytics-batch-job-export-hubspot:10",
  "ContainerOverrides": {
    "Environment": [
      {
        "Name": "FECHA",
        "Value": "2026-03-25"
      }
    ]
  }
}
```

> Solo es necesario sobreescribir `FECHA`. El resto de variables de entorno están configuradas en la Job Definition.

## Deploy

### Pre-requisitos

- AWS CLI configurado con SSO
- Docker instalado y corriendo
- Acceso al perfil `pdp-analytics-qa`

### Pasos

**1. Autenticarse en AWS**
```bash
aws sso login --profile pdp-analytics-qa
```

**2. Login en ECR**
```bash
aws ecr get-login-password --region us-east-1 --profile pdp-analytics-qa \
  | docker login --username AWS --password-stdin \
    654654503580.dkr.ecr.us-east-1.amazonaws.com
```

**3. Build de la imagen**
```bash
docker build -t hubspot-integration .
```

**4. Tag de la imagen**
```bash
docker tag hubspot-integration:latest \
  654654503580.dkr.ecr.us-east-1.amazonaws.com/analytics/qa/hubspot-integration:latest
```

**5. Push a ECR**
```bash
docker push \
  654654503580.dkr.ecr.us-east-1.amazonaws.com/analytics/qa/hubspot-integration:latest
```

## Dependencias

| Paquete    | Uso                                     |
|------------|-----------------------------------------|
| `boto3`    | Cliente AWS (S3, Secrets Manager)       |
| `pyarrow`  | Lectura y escritura de archivos Parquet |
| `requests` | Llamadas HTTP a la API de HubSpot       |
