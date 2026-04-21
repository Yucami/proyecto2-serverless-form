import json
import boto3
import logging
from datetime import datetime, timezone

# Logger estructurado
logger = logging.getLogger()
logger.setLevel(logging.INFO)

# Cliente SES
ses = boto3.client('ses', region_name='us-east-1')

SENDER    = 'contacto@yucami.com'
RECIPIENT = 'contacto@yucami.com'

def lambda_handler(event, context):
    
    # Log de entrada
    logger.info(json.dumps({
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "level": "INFO",
        "message": "Formulario recibido",
        "request_id": context.aws_request_id
    }))

    try:
        # Parsear body
        body = json.loads(event.get('body', '{}'))
        nombre  = body.get('nombre', '').strip()
        email   = body.get('email', '').strip()
        mensaje = body.get('mensaje', '').strip()

        # Validación
        if not nombre or not email or not mensaje:
            logger.warning(json.dumps({
                "timestamp": datetime.now(timezone.utc).isoformat(),
                "level": "WARNING",
                "message": "Campos vacíos en el formulario",
                "request_id": context.aws_request_id
            }))
            return response(400, 'Todos los campos son obligatorios')

        # Enviar email
        ses.send_email(
            Source=SENDER,
            Destination={'ToAddresses': [RECIPIENT]},
            Message={
                'Subject': {'Data': f'Nuevo mensaje de {nombre}'},
                'Body': {
                    'Text': {'Data': f'Nombre: {nombre}\nEmail: {email}\nMensaje: {mensaje}'}
                }
            }
        )

        logger.info(json.dumps({
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "level": "INFO",
            "message": "Email enviado correctamente",
            "nombre": nombre,
            "request_id": context.aws_request_id
        }))

        return response(200, 'Mensaje enviado correctamente')

    except Exception as e:
        logger.error(json.dumps({
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "level": "ERROR",
            "message": str(e),
            "request_id": context.aws_request_id
        }))
        return response(500, 'Error interno del servidor')


def response(status_code, message):
    return {
        'statusCode': status_code,
        'headers': {
            'Access-Control-Allow-Origin': '*',
            'Access-Control-Allow-Headers': 'Content-Type',
            'Access-Control-Allow-Methods': 'POST,OPTIONS'
        },
        'body': json.dumps({'message': message})
    }