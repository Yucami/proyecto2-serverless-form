# Proyecto 2 — Serverless Contact Form

Formulario de contacto serverless desplegado en AWS como segundo proyecto del portfolio cloud.

## Servicios utilizados

- **AWS Lambda**: función Python que valida los datos del formulario y envía el email
- **Amazon API Gateway**: endpoint HTTPS que recibe las peticiones desde el frontend React
- **Amazon SES**: servicio de envío de email
- **Amazon CloudWatch**: logs estructurados en JSON de cada ejecución de Lambda
- **Zoho Mail**: buzón `contacto@yucami.com` vinculado al dominio yucami.com donde se reciben los mensajes

## Arquitectura

El formulario React recoge nombre, email y mensaje del visitante y hace un POST al endpoint de API Gateway. API Gateway invoca la función Lambda, que valida que los campos no estén vacíos, registra logs estructurados en CloudWatch y llama a SES para enviar el mensaje a `contacto@yucami.com`. El email llega al buzón de Zoho Mail donde puede leerse y responderse manualmente.

## Por qué estos servicios

- **Lambda**: no requiere gestionar servidores, solo se ejecuta cuando hay una petición y el coste es prácticamente cero para un portfolio
- **API Gateway**: proporciona un endpoint HTTPS público para que el frontend pueda invocar Lambda desde el navegador, con CORS configurable
- **SES**: servicio de email gestionado por AWS, gratuito para el volumen de un portfolio y con integración directa desde Lambda sin librerías externas
- **CloudWatch**: recoge automáticamente los logs de Lambda sin configuración adicional

## Cuándo NO usar estos servicios

- **Lambda**: si el proceso dura más de 15 minutos o necesita estado persistente entre ejecuciones
- **API Gateway**: si la comunicación es solo entre servicios internos de AWS, donde se puede invocar Lambda directamente
- **SES**: si necesitas envíos masivos con tracking avanzado de aperturas y clics, para eso existe Amazon Pinpoint

## Decisiones técnicas destacadas

**CORS con localhost en desarrollo**

Al desarrollar en local (`http://localhost:3000`), las peticiones al endpoint de API Gateway eran bloqueadas porque Lambda solo permitía el origen `https://yucami.com`. El error en consola era:

```
Access to fetch at 'https://dezerftu66.execute-api.us-east-1.amazonaws.com/prod/contact'
from origin 'http://localhost:3000' has been blocked by CORS policy:
No 'Access-Control-Allow-Origin' header is present on the requested resource.
```

Se resolvió en dos pasos:

1. Configurar CORS en API Gateway para permitir ambos orígenes:

```bash
aws apigatewayv2 update-api \
  --api-id dezerftu66 \
  --cors-configuration AllowOrigins="https://yucami.com,http://localhost:3000",AllowMethods="POST,OPTIONS",AllowHeaders="Content-Type"
```

2. Cambiar el header `Access-Control-Allow-Origin` en Lambda de `https://yucami.com` a `*` durante el desarrollo.

**Logs estructurados en CloudWatch**

En lugar de usar `print()`, Lambda registra logs en formato JSON con timestamp, nivel y contexto:

```python
logger.info(json.dumps({
    "timestamp": datetime.now(timezone.utc).isoformat(),
    "level": "INFO",
    "message": "Email enviado correctamente",
    "nombre": nombre,
    "request_id": context.aws_request_id
}))
```

**SES en modo sandbox**

SES arranca en modo sandbox, donde solo puede enviar emails a direcciones verificadas. Para este formulario no es un problema porque el destinatario siempre es `contacto@yucami.com`, que está verificado. El campo email del formulario es solo un dato incluido en el cuerpo del mensaje para poder responder manualmente desde Zoho.

**Rol IAM para Lambda**

Lambda necesita un rol IAM para poder llamar a SES y escribir logs en CloudWatch. Se creó el rol `lambda-ses-role` con dos políticas:
- `AmazonSESFullAccess`: para enviar emails
- `AWSLambdaBasicExecutionRole`: para escribir logs en CloudWatch

## Flujo de acceso

1. El visitante rellena el formulario en `yucami.com` y hace clic en enviar
2. React hace un POST a `https://dezerftu66.execute-api.us-east-1.amazonaws.com/prod/contact`
3. El navegador hace una petición OPTIONS (preflight) para verificar CORS
4. API Gateway responde al preflight con los headers CORS correctos
5. El navegador hace el POST real con los datos en JSON
6. API Gateway pasa la petición a Lambda
7. Lambda valida que nombre, email y mensaje no estén vacíos
8. Si la validación falla, devuelve 400 sin llamar a SES
9. Si la validación pasa, Lambda llama a SES
10. SES envía el email a `contacto@yucami.com`
11. El mensaje llega a Zoho Mail con el nombre, email y mensaje del visitante
12. Lambda registra el resultado en CloudWatch y devuelve 200
13. React muestra el mensaje de confirmación y limpia el formulario

## Coste mensual estimado

- **Lambda**: 0$ (1 millón de peticiones gratis al mes, permanente)
- **API Gateway**: 0$ (1 millón de llamadas gratis el primer año)
- **SES**: 0$ (62.000 emails gratis al mes enviando desde Lambda)
- **CloudWatch**: 0$ (5 GB de logs gratis al mes)
- **Zoho Mail**: 0$ (plan Forever Free)

**Total: 0$/mes**

## Integración con el Proyecto 1

El formulario está integrado en la sección de contacto del portfolio (`yucami.com`). El deploy se hace sincronizando con el mismo bucket S3 e invalidando la caché de CloudFront:

```bash
aws s3 sync build/ s3://mi-portfolio-aws --delete
aws cloudfront create-invalidation --distribution-id E38AGKD56LCPKN --paths "/*"
```

## Estructura del proyecto

```
proyecto2-serverless-form/
└── lambda/
    ├── lambda_function.py
    └── function.zip
```

## URLs

- **Endpoint API**: `https://dezerftu66.execute-api.us-east-1.amazonaws.com/prod/contact`
- **Portfolio**: https://yucami.com