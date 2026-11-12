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

## 4. Referencias

**Render.** *Render Pricing – Cloud Application Hosting for Developers*. Disponible en: https://render.com [Consultado: noviembre de 2026].
**Amazon Web Services (AWS).** *AWS Pricing Calculator*. Disponible en: https://calculator.aws [Consultado: noviembre de 2026].
**Amazon Web Services (AWS).** *Precios de Amazon S3*. Disponible en: https://amazon.com [Consultado: noviembre de 2026].
**Amazon Web Services (AWS).** *Precios de Amazon CloudFront*. Disponible en: https://amazon.com [Consultado: noviembre de 2026].
**Amazon Web Services (AWS).** *Precios de AWS App Runner*. Disponible en: https://amazon.com [Consultado: noviembre de 2026].
**Amazon Web Services (AWS).** *Precios de AWS Certificate Manager*. Disponible en: https://amazon.com [Consultado: noviembre de 2026].
**Amazon Web Services (AWS).** *Precios de Amazon CloudWatch*. Disponible en: https://amazon.com [Consultado: noviembre de 2026].
**Microsoft Azure.** *Calculadora de precios de Microsoft Azure*. Disponible en: https://microsoft.com [Consultado: noviembre de 2026].
**Microsoft Azure.** *Precios de Azure Blob Storage*. Disponible en: https://microsoft.com [Consultado: noviembre de 2026].
**Google Cloud.** *Precios de Google Cloud Run*. Disponible en: https://google.com [Consultado: noviembre de 2026].
**Google Cloud.** *Precios de Cloud Storage*. Disponible en: https://google.com [Consultado: noviembre de 2026].
21. **Cloudflare.** *Cloudflare Registrar – Domain Name Registration*. Disponible en: https://cloudflare.com [Consultado: noviembre de 2026].
**Let's Encrypt.** *Free SSL/TLS Certificates*. Disponible en: https://letsencrypt.org [Consultado: noviembre de 2026].