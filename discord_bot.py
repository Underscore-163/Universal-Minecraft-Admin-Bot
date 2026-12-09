import json
import discord
import yaml
import asyncio
import minecraft_bot

with open("config.yml", 'r') as ymlfile:
    config = yaml.safe_load(ymlfile)["discord"]

class Client(discord.Client):

    async def on_ready(self):
        print('Logged in as')
        print(self.user.name)
        print(self.user.id)
        self.channel = self.get_channel(int(config["channel_id"]))
        print(self.channel)


    async def on_message(self, message):
        if message.author == self.user:
            return


        mentioned=False
        for mention in message.mentions:
            if mention.id == self.user.id:
                mentioned=True

        if mentioned:
            if message.channel != self.channel:
                await message.channel.send(f"<@{message.author.id}> Please only send messages to me in <#{self.channel.id}> to prevent cluttering the rest of the server.")
                return

            message_content = message.content.split(" ")

            if len(message_content)<=1:
                return
            else:
                for i in range(len(message_content)-1):
                    if not bool(message_content[i]):
                        message_content.pop(i)
                    if message_content[i] == f"<@{self.user.id}>":
                        message_content.pop(i)
                print(message_content)
                await self.process_command(message.author,message_content.pop(0),*message_content)
                #await message.self.channel.send(f"<@{message.author.id}>")

    async def process_command(self,author,command,*parameters):
        if command == "help":
            await self.channel.send("=======Help=======\n`whitelist <username>` add your minecraft username to the whitelist")


        elif command == "whitelist":
            if len(parameters)==1:
                await self.whitelist(author,parameters[0])
            else:
                await self.channel.send("Incorrect number of parameters for `whitelist`")


        else:
            await self.channel.send("Unknown or malformed command. Try `help` for a list of available commands")

    async def whitelist(self,author,username):
        with open("whitelist.json", 'r') as json_file:
            update=False
            whitelist = json.load(json_file)
            if str(author.id) in whitelist.keys():
                await self.channel.send(f"<@{author.id}>\nYou already have a Minecraft username registered with your account.\nI am changing it from {whitelist[str(author.id)]} to {username}")
                await minecraft_bot.remove_from_whitelist(username)
            else:
                await self.channel.send(f"<@{author.id}>\nI am registering the Minecraft username {username} with your account.")
            whitelist[str(author.id)]=username
        with open("whitelist.json", 'w') as outfile:
            json.dump(whitelist, outfile)
        await minecraft_bot.add_to_whitelist(username)




intents = discord.Intents.default()
intents.message_content = True

client = Client(intents=intents)
client.run(config['bot_token'])