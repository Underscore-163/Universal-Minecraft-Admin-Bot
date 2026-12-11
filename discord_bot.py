import json
import discord
import yaml
import asyncio
import incus_bot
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
            await self.channel.send("=======Help=======\n`whitelist <username>` add your minecraft username to the whitelist\n`status` see the status of crafty (the server host) and the VM\n`start` Attempt to start the minecraft VM if it has crashed.")


        elif command == "whitelist":
            if len(parameters)==1:
                await self.whitelist(author,parameters[0])
            else:
                await self.channel.send("Incorrect number of parameters for `whitelist`")

        elif command=="status":
            await self.get_status()

        elif command=="start":
            await self.start_vm()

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

    async def get_status(self,):

        crafty_status= await minecraft_bot.get_crafty_status()
        vm_status= await incus_bot.get_vm_status()

        await self.channel.send(f"**Status Overview:**\nCrafty Controller Status: {crafty_status}\nVM Status: {vm_status}")

    async def start_vm(self):
        if await incus_bot.get_vm_status() != "Running":
            if await incus_bot.start_vm() == 200:
                await self.channel.send("Successfully started Minecraft VM.\n Please wait a few moments for servers to start.")
            else:
                await self.channel.send(f"Failed to start Minecraft VM.\nPinging Admin...\n<@{config["emergency_ping_id"]}>")
        else:
            await self.channel.send("VM is already running.")

def start_bot():
    intents = discord.Intents.default()
    intents.message_content = True

    client = Client(intents=intents)
    client.run(config['bot_token'])