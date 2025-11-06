from django.db import models
from shortuuidfield import ShortUUIDField

class ChatRoom(models.Model):
	roomId = ShortUUIDField()
	type = models.CharField(max_length=10, default='DM')
	name = models.CharField(max_length=20, null=True, blank=True)
	
class ChatMessage(models.Model):
	chat = models.ForeignKey(ChatRoom, on_delete=models.SET_NULL, null=True)
	system = models.BooleanField()
	message = models.CharField(max_length=255)
	timestamp = models.DateTimeField(auto_now_add=True)