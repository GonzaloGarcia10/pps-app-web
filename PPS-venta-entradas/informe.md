# Presupuesto de despliegue y mantenimiento en producción

Se plantea el despliegue de una aplicación web de venta de entradas utilizando cuatro proveedores cloud: Render, AWS, Microsoft Azure y Google Cloud.

La arquitectura estará formada por tres componentes principales:
- **Frontend:** aplicación web encargada de mostrar los eventos, gestionar el proceso de compra y permitir a los usuarios consultar sus entradas.
- **Backend:** API encargada de gestionar usuarios, autenticación, eventos, disponibilidad de entradas, pedidos y pagos.
- **Base de datos PostgreSQL:** almacenamiento de usuarios, eventos, entradas, pedidos y transacciones.

## 1. Comparativa de costes de infraestructura

| Concepto | Render | AWS | Microsoft Azure | Google Cloud |
|---|---|---|---|---|
| **Frontend** | Static Site: 0 €/mes. Alojamiento de archivos estáticos y despliegue desde GitHub. | Amazon S3 + CloudFront: 1-3 €/mes. Almacenamiento y distribución de archivos estáticos mediante CDN. | Azure Static Web Apps: 0 €/mes en plan Free o aproximadamente 9 €/mes en Standard. | Firebase Hosting: 0-1 €/mes para un uso reducido. Alojamiento y distribución del frontend. |
| **Backend** | Web Service Standard: 1 CPU y 2 GB RAM. Aproximadamente 22,40 €/mes. | AWS App Runner: configuración aproximada de 1 CPU y 2 GB RAM. Entre 11-15 €/mes para un uso moderado, sujeto a facturación por recursos y tiempo de ejecución. | Azure App Service B1: 1 CPU y 1,75 GB RAM. Aproximadamente 11,75 €/mes. | Google Cloud Run: 1 CPU y 1 GB RAM. Aproximadamente 15-18 €/mes con tráfico moderado y una instancia activa. |
| **Base de datos PostgreSQL** | PostgreSQL gestionado con 1 GB RAM. Aproximadamente 17 €/mes. | Amazon RDS PostgreSQL, instancia db.t4g.small. Aproximadamente 22,86 €/mes. | Azure Database for PostgreSQL Flexible Server, configuración B1ms. Aproximadamente 11,10 €/mes. | Google Cloud SQL PostgreSQL, configuración de 1 CPU y 3,75 GB RAM. Aproximadamente 53 €/mes. |
| **Almacenamiento de base de datos** | 2,5 GB incluidos en la configuración considerada. | 20 GB de almacenamiento SSD. Aproximadamente 2,06 €/mes. | 32 GB de almacenamiento. Aproximadamente 3,30 €/mes. | 10 GB de almacenamiento SSD. Aproximadamente 1,50 €/mes. |
| **Almacenamiento de archivos** | Almacenamiento externo o volúmenes persistentes, según las necesidades de la aplicación. | Amazon S3 para imágenes de eventos, documentos y otros archivos. | Azure Blob Storage para imágenes y documentos. | Google Cloud Storage para imágenes y documentos. |
| **Copias de seguridad** | Backups de PostgreSQL según las características del plan contratado. | Copias automáticas de RDS y snapshots. Coste adicional según almacenamiento y retención. | Backups automáticos de PostgreSQL y recuperación a un punto temporal, según configuración. | Backups automáticos de Cloud SQL y recuperación a un punto temporal, según configuración. |
| **Seguridad y HTTPS** | Certificado SSL automático y gestión de HTTPS. | AWS Certificate Manager, HTTPS y políticas IAM. | Certificados SSL y Microsoft Entra ID/IAM para la gestión de accesos. | Certificados SSL y gestión de permisos mediante IAM. |
| **Monitorización** | Métricas básicas de los servicios y registros de ejecución. | Amazon CloudWatch para métricas, registros y alarmas. | Azure Monitor y Application Insights. | Google Cloud Monitoring y Cloud Logging. |
| **Red y transferencia** | Incluida parcialmente según el plan y los límites de transferencia. | Coste variable según transferencia de datos y solicitudes. | Coste variable según transferencia y consumo. | Coste variable según transferencia y solicitudes. |
| **Dominio** | Dominio propio: aproximadamente 1,50 €/mes prorrateado. | Dominio propio: aproximadamente 1,50 €/mes prorrateado. | Dominio propio: aproximadamente 1,50 €/mes prorrateado. | Dominio propio: aproximadamente 1,50 €/mes prorrateado. |
| **Plan de plataforma** | Workspace Pro: aproximadamente 22,40 €/mes, si se necesita. | Sin cuota general de plataforma. Se paga por los servicios utilizados. | Sin cuota general de plataforma. Se paga por los servicios utilizados. | Sin cuota general de plataforma. Se paga por los servicios utilizados. |
| **TOTAL MENSUAL ESTIMADO** | **64-66 €** | **40-48 €** | **30-34 €** | **74-82 €** |
| **TOTAL ANUAL ESTIMADO** | **768-792 €** | **480-576 €** | **360-408 €** | **888-984 €** |

## 2. Costes adicionales

Además de la infraestructura principal, hay otros gastos que deben tenerse en cuenta para mantener la aplicación en producción.

| Concepto | Coste estimado | Descripción |
|---|---:|---|
| Dominio | 15-20 €/año | Registro y renovación del dominio de la aplicación. |
| Certificado SSL | 0 € | Se puede utilizar Let's Encrypt o los certificados gestionados por el proveedor cloud. |
| Pasarela de pago | Variable | Comisiones por cada operación realizada mediante Stripe, Redsys u otro proveedor. |
| Almacenamiento adicional | 1-5 €/mes | Imágenes de eventos, documentos y archivos subidos por los usuarios. |
| Copias de seguridad adicionales | 2-5 €/mes | Ampliación de la retención y almacenamiento de copias. |
| Monitorización avanzada | 0-10 €/mes | Supervisión adicional de errores, rendimiento y disponibilidad. |
| Mantenimiento técnico | Variable | Actualizaciones, corrección de errores, seguridad y mejoras de la aplicación. |

## 3. Estimación del coste anual

Tomando como referencia los costes de infraestructura de la primera tabla:

| Proveedor | Coste mensual | Coste anual |
|---|---:|---:|
| Render | 64-66 € | 768-792 € |
| AWS | 40-48 € | 480-576 € |
| Microsoft Azure | 30-34 € | 360-408 € |
| Google Cloud | 74-82 € | 888-984 € |

## 4. Referencias bibliográficas

Las siguientes fuentes corresponden a las páginas oficiales de los proveedores y se han utilizado como referencia para consultar las características de los servicios, sus tarifas y las opciones de despliegue.

**Render**

- Render. *Pricing – Cloud Application Hosting*. Disponible en: https://render.com/pricing
- Render. *Static Sites Documentation*. Disponible en: https://render.com/docs/static-sites

**Amazon Web Services (AWS)**

- Amazon Web Services. *AWS Pricing Calculator*. Disponible en: https://calculator.aws/
- Amazon Web Services. *Amazon RDS for PostgreSQL Pricing*. Disponible en: https://aws.amazon.com/rds/postgresql/pricing/
- Amazon Web Services. *Amazon S3 Pricing*. Disponible en: https://aws.amazon.com/s3/pricing/
- Amazon Web Services. *Amazon CloudFront Pricing*. Disponible en: https://aws.amazon.com/cloudfront/pricing/
- Amazon Web Services. *AWS App Runner Pricing*. Disponible en: https://aws.amazon.com/apprunner/pricing/
- Amazon Web Services. *AWS Certificate Manager*. Disponible en: https://aws.amazon.com/certificate-manager/
- Amazon Web Services. *Amazon CloudWatch Pricing*. Disponible en: https://aws.amazon.com/cloudwatch/pricing/

**Microsoft Azure**

- Microsoft Azure. *Azure Pricing Calculator*. Disponible en: https://azure.microsoft.com/pricing/calculator/
- Microsoft Azure. *Azure App Service Pricing*. Disponible en: https://azure.microsoft.com/pricing/details/app-service/
- Microsoft Azure. *Azure Static Web Apps Pricing*. Disponible en: https://azure.microsoft.com/pricing/details/app-service/static/
- Microsoft Azure. *Azure Database for PostgreSQL – Flexible Server Pricing*. Disponible en: https://azure.microsoft.com/pricing/details/postgresql/flexible-server/
- Microsoft Azure. *Azure Blob Storage Pricing*. Disponible en: https://azure.microsoft.com/pricing/details/storage/blobs/
- Microsoft Azure. *Azure Monitor Pricing*. Disponible en: https://azure.microsoft.com/pricing/details/monitor/

**Google Cloud**

- Google Cloud. *Google Cloud Pricing Calculator*. Disponible en: https://cloud.google.com/products/calculator
- Google Cloud. *Cloud Run Pricing*. Disponible en: https://cloud.google.com/run/pricing
- Google Cloud. *Cloud SQL Pricing*. Disponible en: https://cloud.google.com/sql/pricing
- Google Cloud. *Cloud Storage Pricing*. Disponible en: https://cloud.google.com/storage/pricing
- Google Cloud. *Firebase Pricing*. Disponible en: https://firebase.google.com/pricing
- Google Cloud. *Google Cloud Monitoring Pricing*. Disponible en: https://cloud.google.com/stackdriver/pricing

**Servicios complementarios**

- Cloudflare. *Cloudflare Registrar – Domain Registration Pricing*. Disponible en: https://www.cloudflare.com/products/registrar/
- Let's Encrypt. *Free SSL/TLS Certificates*. Disponible en: https://letsencrypt.org/

**Fecha de consulta de las fuentes:** noviembre de 2026.