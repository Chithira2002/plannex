from datetime import datetime
import json
from channels.generic.websocket import AsyncWebsocketConsumer
from asgiref.sync import sync_to_async
from .models import ChatRoom, Message




# =========================================
# Notification Consumer
# =========================================

class NotificationConsumer(AsyncWebsocketConsumer):

    async def connect(self):
        print("CONSUMER CONNECT CALLED")

        self.group_name = "notifications"

        await self.channel_layer.group_add(
            self.group_name,
            self.channel_name
        )

        await self.accept()

    async def disconnect(self, close_code):
        await self.channel_layer.group_discard(
            self.group_name,
            self.channel_name
        )

    async def send_notification(self, event):
        print("NOTIFICATION RECEIVED IN CONSUMER")

        message = event["message"]

        await self.send(text_data=json.dumps({
            "message": message
        }))


# =========================================
# Chat Consumer
# =========================================


from channels.generic.websocket import AsyncWebsocketConsumer
from channels.db import database_sync_to_async


class ChatConsumer(AsyncWebsocketConsumer):
    async def connect(self):
        self.room_id = self.scope['url_route']['kwargs']['room_id']
        self.room_group_name = f'chat_{self.room_id}'

        # Join room group
        await self.channel_layer.group_add(
            self.room_group_name,
            self.channel_name
        )

        await self.accept()

    async def disconnect(self, close_code):
        # Leave room group
        await self.channel_layer.group_discard(
            self.room_group_name,
            self.channel_name
        )

    async def receive(self, text_data):
        data = json.loads(text_data)
        message = data['message']
        sender_name = data['sender_name']

        # Save message to database
        await self.save_message(message, sender_name)

        # Send message to room group
        await self.channel_layer.group_send(
            self.room_group_name,
            {
                'type': 'chat_message',
                'message': message,
                'sender_name': sender_name,
                'timestamp': str(datetime.now())
            }
        )

    async def chat_message(self, event):
        message = event['message']
        sender_name = event['sender_name']

        # Send message to WebSocket
        await self.send(text_data=json.dumps({
            'message': message,
            'sender_name': sender_name,
        }))

    @database_sync_to_async
    def save_message(self, message, sender_name):
        room = ChatRoom.objects.get(id=self.room_id)
        Message.objects.create(
            room=room,
            message=message,
            sender_name=sender_name
        )