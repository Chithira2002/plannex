from django.db.models.signals import post_save
from django.dispatch import receiver
from channels.layers import get_channel_layer
from asgiref.sync import async_to_sync
from .models import Message

@receiver(post_save, sender=Message)
def notify_new_message(sender, instance, created, **kwargs):
    """Send notification when a new message is created"""
    if created:
        try:
            channel_layer = get_channel_layer()
            room_id = str(instance.room.id)
            
            # Send notification to the room group
            async_to_sync(channel_layer.group_send)(
                f'chat_{room_id}',
                {
                    'type': 'chat_message',
                    'message': instance.message,
                    'sender_name': instance.sender_name,
                }
            )
            print(f"Notification sent for message: {instance.message[:30]}")
        except Exception as e:
            print(f"Error sending notification: {e}")