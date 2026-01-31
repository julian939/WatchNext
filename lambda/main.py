import json
from decimal import Decimal
import boto3
from datetime import datetime
from boto3.dynamodb.conditions import Key

dynamodb = boto3.resource('dynamodb')
table = dynamodb.Table('WatchNext')
bedrock = boto3.client('bedrock-runtime', region_name='eu-central-1')

def decimal_to_int(obj):
    if isinstance(obj, Decimal):
        return int(obj)
    raise TypeError

def handler(event, context):
    method = event.get('httpMethod') or event.get('requestContext', {}).get('http', {}).get('method')
    path = event.get('path') or event.get('rawPath', '')
    
    headers = {
        'Content-Type': 'application/json',
        'Access-Control-Allow-Origin': '*',
        'Access-Control-Allow-Methods': 'GET, POST, DELETE, OPTIONS',
        'Access-Control-Allow-Headers': 'Content-Type'
    }
    
    if method == 'OPTIONS':
        return {'statusCode': 200, 'headers': headers, 'body': ''}
    
    try:
        if path == '/history' and method == 'POST':
            return add_history(event, headers)
        elif path == '/history' and method == 'GET':
            return get_history(event, headers)
        elif path == '/history' and method == 'DELETE':
            return delete_history(event, headers)
        elif path == '/recommend' and method == 'POST':
            return get_recommendations(event, headers)
        else:
            return {'statusCode': 200, 'headers': headers, 'body': json.dumps({'message': 'WatchNext API'})}
    except Exception as e:
        return {'statusCode': 500, 'headers': headers, 'body': json.dumps({'error': str(e)})}


def add_history(event, headers):
    body = json.loads(event.get('body', '{}'))
    
    item = {
        'userId': body.get('userId', 'default'),
        'itemId': f"{body['title']}",
        'title': body['title'],
        'type': body['type'],
        'rating': body['rating'],
        'addedAt': datetime.now().isoformat()
    }
    
    table.put_item(Item=item)
    return {'statusCode': 200, 'headers': headers, 'body': json.dumps({'message': 'Gespeichert', 'item': item})}


def get_history(event, headers):
    params = event.get('queryStringParameters') or {}
    user_id = params.get('userId', 'default')
    
    response = table.query(
        KeyConditionExpression=Key('userId').eq(user_id)
    )
    
    return {'statusCode': 200, 'headers': headers, 'body': json.dumps({'items': response.get('Items', [])}, default=decimal_to_int)}


def delete_history(event, headers):
    params = event.get('queryStringParameters') or {}
    user_id = params.get('userId', 'default')
    item_id = params.get('itemId')
    
    table.delete_item(Key={'userId': user_id, 'itemId': item_id})
    return {'statusCode': 200, 'headers': headers, 'body': json.dumps({'message': 'Deleted'})}


def get_recommendations(event, headers):
    body = json.loads(event.get('body', '{}'))
    user_id = body.get('userId', 'default')
    genre = body.get('genre', '')
    
    # Watch-History holen
    response = table.query(
        KeyConditionExpression=Key('userId').eq(user_id)
    )
    history = response.get('Items', [])
    
    if not history:
        return {'statusCode': 400, 'headers': headers, 'body': json.dumps({'error': 'Keine Watch-History gefunden'})}
    
    # Prompt bauen
    history_text = "\n".join([f"- {item['title']} ({item['type']}): {item['rating']}/10" for item in history])
    
    prompt = f"""
        Du bist ein Film- und Serienexperte. Empfehle 5 Titel basierend auf dieser Watch-History:

        {history_text}

        Gewünschtes Genre: {genre if genre else 'Egal'}

        Antworte NUR mit JSON in diesem Format:
        [{{"title": "Name", "type": "movie/series", "reason": "Kurze Begründung"}}]
    """

    # Bedrock aufrufen
    bedrock_response = bedrock.invoke_model(
        modelId='anthropic.claude-3-haiku-20240307-v1:0',
        body=json.dumps({
            "anthropic_version": "bedrock-2023-05-31",
            "max_tokens": 1000,
            "messages": [{"role": "user", "content": prompt}]
        })
    )
    
    result = json.loads(bedrock_response['body'].read())
    recommendations = result['content'][0]['text']
    
    return {'statusCode': 200, 'headers': headers, 'body': recommendations}