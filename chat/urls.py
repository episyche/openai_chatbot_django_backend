from django.urls import path
from chat.views import ChatRoomView , MessagesView

urlpatterns = [
	path('room', ChatRoomView.as_view(), name='create chatRoom'),    
    path('room/<str:roomId>/messages', MessagesView.as_view(), name='messageList'),
]