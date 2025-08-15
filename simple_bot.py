import discord
from discord.ext import commands
import os
import asyncio
from datetime import datetime
import random

class SimpleTicketBot(commands.Bot):
    def __init__(self):
        intents = discord.Intents.default()
        intents.message_content = True
        intents.guilds = True
        
        super().__init__(
            command_prefix='!',
            intents=intents,
            help_command=None
        )
        
        # Ticket storage
        self.active_tickets = {}
        self.ticket_counter = 0
        
        # GIF URLs for queue
        self.queue_gifs = [
            "https://media.tenor.com/ZbSwV0CjGS0AAAAC/waiting-time.gif",
            "https://media.tenor.com/UN0MoHDYDP8AAAAC/waiting-please-wait.gif",
            "https://media.tenor.com/glitch-gif-25376022.gif"
        ]

    async def setup_hook(self):
        # Try syncing slash commands
        try:
            synced = await self.tree.sync()
            print(f"Synced {len(synced)} slash commands")
        except Exception as e:
            print(f"Slash command sync error: {e}")

    async def on_ready(self):
        print(f"{self.user} is ready!")
        print(f"In {len(self.guilds)} guilds")
        
    async def on_message(self, message):
        print(f"Message received: '{message.content}' from {message.author}")
        if message.author == self.user:
            return
        
        # Debug command processing
        if message.content.startswith('!'):
            print(f"Processing command: {message.content}")
            
        await self.process_commands(message)
    
    async def on_command_error(self, ctx, error):
        print(f"Command error: {error}")
        if ctx.command:
            print(f"Command: {ctx.command.name}")
        print(f"Message: {ctx.message.content}")
    
    async def on_command(self, ctx):
        print(f"Command executed: {ctx.command.name} by {ctx.author}")

# Create bot instance
bot = SimpleTicketBot()

# Slash Commands
@bot.tree.command(name="queue", description="Join the ticket queue")
async def queue_slash(interaction: discord.Interaction):
    try:
        user = interaction.user
        guild_id = interaction.guild.id
        user_key = f"{guild_id}_{user.id}"
        
        if user_key in bot.active_tickets:
            await interaction.response.send_message("You're already in the queue! Please wait for staff assistance.", ephemeral=True)
            return
        
        bot.ticket_counter += 1
        bot.active_tickets[user_key] = {
            'user_id': user.id,
            'username': user.display_name,
            'ticket_id': bot.ticket_counter,
            'timestamp': datetime.utcnow(),
            'guild_id': guild_id
        }
        
        embed = discord.Embed(
            title="**Player Added to Queue**",
            description="> Please Wait as Staff Treat Your Ticket",
            color=0x00ff00
        )
        
        embed.add_field(name="Player", value=user.mention, inline=True)
        embed.add_field(name="Ticket ID", value=f"#{bot.ticket_counter}", inline=True)
        embed.add_field(name="Position", value=f"{len(bot.active_tickets)}", inline=True)
        
        gif_url = random.choice(bot.queue_gifs)
        embed.set_image(url=gif_url)
        
        await interaction.response.send_message(embed=embed)
        print(f"User {user.display_name} added to queue via slash command")
        
    except Exception as e:
        print(f"Queue slash command error: {e}")
        await interaction.response.send_message("There was an error adding you to the queue. Please try again.", ephemeral=True)

@bot.tree.command(name="finishedq", description="Complete a user's ticket (Staff only)")
async def finishedq_slash(interaction: discord.Interaction, user: discord.Member):
    try:
        if not interaction.user.guild_permissions.manage_messages:
            await interaction.response.send_message("You don't have permission to use this command.", ephemeral=True)
            return
        
        guild_id = interaction.guild.id
        user_key = f"{guild_id}_{user.id}"
        
        if user_key not in bot.active_tickets:
            await interaction.response.send_message(f"{user.mention} doesn't have an active ticket.", ephemeral=True)
            return
        
        # Remove from queue
        ticket_info = bot.active_tickets[user_key]
        del bot.active_tickets[user_key]
        
        # Create response
        embed = discord.Embed(
            title="**Queue Finished**",
            description="> Staff Are Done with Your Ticket and Will be logging out\n> thanks For Trusting Us, Please Inv Friends !",
            color=0x00ff00
        )
        
        embed.add_field(name="Completed Ticket", value=f"#{ticket_info['ticket_id']}", inline=True)
        embed.add_field(name="Player", value=user.mention, inline=True)
        embed.add_field(name="Staff Member", value=interaction.user.mention, inline=True)
        
        await interaction.response.send_message(embed=embed)
        print(f"Ticket #{ticket_info['ticket_id']} completed by {interaction.user.display_name}")
        
    except Exception as e:
        print(f"Finishedq slash command error: {e}")
        await interaction.response.send_message("There was an error completing the ticket. Please try again.", ephemeral=True)

# Prefix Commands
@bot.command(name='queue')
async def queue_prefix(ctx):
    print(f"Queue prefix command triggered by {ctx.author}")
    try:
        user = ctx.author
        guild_id = ctx.guild.id
        user_key = f"{guild_id}_{user.id}"
        
        if user_key in bot.active_tickets:
            await ctx.send("You're already in the queue! Please wait for staff assistance.")
            return
        
        bot.ticket_counter += 1
        bot.active_tickets[user_key] = {
            'user_id': user.id,
            'username': user.display_name,
            'ticket_id': bot.ticket_counter,
            'timestamp': datetime.utcnow(),
            'guild_id': guild_id
        }
        
        embed = discord.Embed(
            title="**Player Added to Queue**",
            description="> Please Wait as Staff Treat Your Ticket",
            color=0x00ff00
        )
        
        embed.add_field(name="Player", value=user.mention, inline=True)
        embed.add_field(name="Ticket ID", value=f"#{bot.ticket_counter}", inline=True)
        embed.add_field(name="Position", value=f"{len(bot.active_tickets)}", inline=True)
        
        gif_url = random.choice(bot.queue_gifs)
        embed.set_image(url=gif_url)
        
        await ctx.send(embed=embed)
        print(f"User {user.display_name} added to queue via prefix command")
        
    except Exception as e:
        print(f"Prefix queue command error: {e}")
        await ctx.send("There was an error adding you to the queue. Please try again.")

@bot.command(name='finishedq')
async def finishedq_prefix(ctx, user: discord.Member):
    try:
        if not ctx.author.guild_permissions.manage_messages:
            await ctx.send("You don't have permission to use this command.")
            return
        
        guild_id = ctx.guild.id
        user_key = f"{guild_id}_{user.id}"
        
        if user_key not in bot.active_tickets:
            await ctx.send(f"{user.mention} doesn't have an active ticket.")
            return
        
        # Remove from queue
        ticket_info = bot.active_tickets[user_key]
        del bot.active_tickets[user_key]
        
        # Create response
        embed = discord.Embed(
            title="**Queue Finished**",
            description="> Staff Are Done with Your Ticket and Will be logging out\n> thanks For Trusting Us, Please Inv Friends !",
            color=0x00ff00
        )
        
        embed.add_field(name="Completed Ticket", value=f"#{ticket_info['ticket_id']}", inline=True)
        embed.add_field(name="Player", value=user.mention, inline=True)
        embed.add_field(name="Staff Member", value=ctx.author.mention, inline=True)
        
        await ctx.send(embed=embed)
        print(f"Ticket #{ticket_info['ticket_id']} completed by {ctx.author.display_name}")
        
    except Exception as e:
        print(f"Prefix finishedq command error: {e}")
        await ctx.send("There was an error completing the ticket. Please try again.")

# Main execution
async def main():
    # Get token
    token = os.getenv('DISCORD_TOKEN')
    if not token:
        print("Error: DISCORD_TOKEN not found in environment variables!")
        print("Please add your Discord bot token to the environment.")
        return
    
    try:
        await bot.start(token)
    except Exception as e:
        print(f"Error starting bot: {e}")

if __name__ == "__main__":
    asyncio.run(main())