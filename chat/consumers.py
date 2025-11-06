import json
import time
from channels.db import database_sync_to_async
from channels.generic.websocket import AsyncWebsocketConsumer
from .models import ChatRoom, ChatMessage
from lib.openai_function import *

class ChatConsumer(AsyncWebsocketConsumer):
    
    def saveMessage(self, message,  roomId):
        temp_resp ={}
        chatObj = ChatRoom.objects.get(roomId=roomId)
        chatMessageObj = ChatMessage.objects.create(
            chat=chatObj, message=message , system=False
        )
        # ai_resp = get_openai_resp(message , roomId)
        ai_resp = 'from django'
        chatMessageObj = ChatMessage.objects.create(
            chat=chatObj, message=ai_resp , system=True
        )
        temp_resp = {
        'action': 'message',
        'roomId': roomId,
        'message': ai_resp,
        'system':True,
        'timestamp': str(chatMessageObj.timestamp),
        'id': str(chatMessageObj.id)
        }
        return temp_resp
    
    async def connect(self):
        self.roomId = self.scope['url_route']['kwargs']['roomId']
        print("**************", self.roomId)
        
        await self.channel_layer.group_add(
            self.roomId,
            self.channel_name
        )
        await self.accept()

    async def disconnect(self, close_code):
        self.roomId = self.scope['url_route']['kwargs']['roomId']
        await self.channel_layer.group_discard(
            self.roomId,
            self.channel_name
        )

    async def receive(self, text_data):
        text_data_json = json.loads(text_data)
        action = text_data_json['action']
        roomId = text_data_json['roomId']
        chatMessage = {}

        if action == 'message':
            message = text_data_json['message']
            chatMessage = await database_sync_to_async(
                self.saveMessage
            )(message,  roomId )
            
        elif action == 'typing':
            chatMessage = text_data_json

        await self.channel_layer.group_send(
            roomId,
            {
                'type': 'chat_message',
                'message': chatMessage
            }
        )

    async def chat_message(self, event):
        message = event['message']
        await self.send(text_data=json.dumps(message))