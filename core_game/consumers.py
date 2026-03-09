import json
from datetime import datetime
from channels.generic.websocket import AsyncWebsocketConsumer


class IdeaConsumer(AsyncWebsocketConsumer):
    # Global state for the session
    ideas_archive = []
    online_authors = {}  # {channel_name: username}

    async def connect(self):
        self.room_name = 'idea_lab'
        await self.channel_layer.group_add(self.room_name, self.channel_name)
        await self.accept()

    async def disconnect(self, close_code):
        if self.channel_name in IdeaConsumer.online_authors:
            del IdeaConsumer.online_authors[self.channel_name]
        await self.broadcast_presence()
        await self.channel_layer.group_discard(self.room_name, self.channel_name)

    async def receive(self, text_data):
        data = json.loads(text_data)
        action = data.get('action')

        if action == 'login':
            IdeaConsumer.online_authors[self.channel_name] = data['username']
            # Send the existing history to the new user
            await self.send(text_data=json.dumps({
                'type': 'history',
                'history': IdeaConsumer.ideas_archive
            }))
            await self.broadcast_presence()

        elif action == 'new_idea':
            new_entry = {
                'author': data['author'],
                'text': data['text'],
                'timestamp': datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            }
            IdeaConsumer.ideas_archive.append(new_entry)

            # Broadcast to everyone
            await self.channel_layer.group_send(
                self.room_name, {'type': 'idea_broadcast', 'data': new_entry}
            )

    async def broadcast_presence(self):
        users = list(set(IdeaConsumer.online_authors.values()))
        await self.channel_layer.group_send(
            self.room_name, {'type': 'presence_update', 'users': users}
        )

    async def idea_broadcast(self, event):
        await self.send(text_data=json.dumps({'type': 'new_idea', 'data': event['data']}))

    async def presence_update(self, event):
        await self.send(text_data=json.dumps(event))