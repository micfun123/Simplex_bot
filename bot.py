import discord
import os
import json
import asyncio
from discord.ext import commands
from dotenv import load_dotenv

import faulthandler
faulthandler.enable()



# Load environment variables
load_dotenv()
TOKEN = os.getenv("DISCORD_TOKEN")
if not TOKEN:
    raise SystemExit("❌ DISCORD_TOKEN is not set. Add it to .env or the environment.")

# Load intents
intents = discord.Intents.default()
intents.message_content = True
intents.members = True

# Load custom prefixes once at startup; changeprefix keeps this in sync with the file
def load_prefixes():
    try:
        with open("prefixes.json", "r") as f:
            return json.load(f)
    except FileNotFoundError:
        return {}
    except (OSError, json.JSONDecodeError) as e:
        print(f"❌ Failed to read prefixes.json: {e}")
        return {}

prefixes = load_prefixes()

def get_prefix(bot, message):
    if message.guild is None:
        return "."
    return prefixes.get(str(message.guild.id), ".")

# Bot setup
bot = commands.Bot(
    command_prefix=get_prefix,
    intents=intents,
    case_insensitive=True,
    chunk_guilds_at_startup=False,
    allowed_mentions=discord.AllowedMentions(everyone=False),
)

class NewHelp(commands.MinimalHelpCommand):
    async def send_pages(self):
        destination = self.get_destination()
        # Send the help message and schedule deletion
        for page in self.paginator.pages:
            embed = discord.Embed(description=page, color=discord.Color.blue())
            embed.set_footer(text="Thank you for using Simplex! By using it you agree to its terms: github.com/micfun123/Simplex_bot/blob/main/TOS.md")
            help_message = await destination.send(embed=embed)

            # Schedule deletion after 5 minutes (300 seconds)
            async def delete_later(msg):
                await asyncio.sleep(300)
                try:
                    await msg.delete()
                except discord.NotFound:
                    pass

            # Run deletion task in background
            asyncio.create_task(delete_later(help_message))

    def get_command_signature(self, command):
        return f"{self.clean_prefix}{command.qualified_name} {command.signature}"

    def format_command(self, command):
        return f"**{self.get_command_signature(command)}** - {command.short_doc or 'No description'}"



@bot.event
async def on_message(message):
    if message.author.bot:
        return

    if bot.user.mentioned_in(message) and not message.mention_everyone and message.reference is None:
        prefix = get_prefix(bot, message)
        await message.channel.send(f"hello im simplex. my prefix is `{prefix}` use `{prefix}help` for a list of my commands")

    await bot.process_commands(message)


# Commands
@bot.command()
async def ping(ctx):
    await ctx.send(f"Pong! {round(bot.latency * 1000)}ms")

@bot.command()
async def vote(ctx):
    await ctx.send("Vote for the bot here: https://top.gg/bot/902240397273743361")

@bot.command(aliases=["source"])
async def contribute(ctx):
    await ctx.send("Contribute to the bot: https://github.com/micfun123/Simplex_bot")

@bot.command()
async def maker(ctx):
    await ctx.send("Made by Michael (@michaelrbparker). Buy him a coffee: https://www.buymeacoffee.com/Michaelrbparker")

@bot.command()
async def link(ctx):
    await ctx.send("Join the support server: https://discord.gg/d2gjWqFsTP")

@bot.command()
async def server(ctx):
    await ctx.send("Simplex server: https://discord.gg/d2gjWqFsTP")

@bot.command(hidden=True)
async def bond(ctx):
    await ctx.send("Hello Mr. Bond. I was not expecting you.")

@bot.command(hidden=True)
async def echo(ctx, *, content: str):
    await ctx.send(f"{content}\n\n||Sent by {ctx.author}||", allowed_mentions=discord.AllowedMentions.none())

@bot.command(hidden=True)
async def easter_egg(ctx):
    await ctx.send("Did you think I'd just give you the easter eggs? Have fun finding them!")

@bot.command()
@commands.has_permissions(administrator=True)
async def changeprefix(ctx, prefix):
    prefixes[str(ctx.guild.id)] = prefix

    with open("prefixes.json", "w") as f:
        json.dump(prefixes, f, indent=4)

    await ctx.send(f"Prefix changed to: `{prefix}`")



@bot.command(aliases=["purge"])
@commands.has_permissions(administrator=True)
async def clear(ctx, amount: int = 5):
    if amount < 1:
        await ctx.send("Amount must be at least 1.")
        return
    await ctx.channel.purge(limit=amount + 1)

async def load_cogs():
    from os import listdir
    from os.path import isfile, join

    for file in listdir("./cogs"):
        if file.endswith(".py") and isfile(join("cogs", file)):
            try:
                bot.load_extension(f"cogs.{file[:-3]}")
                print(f"🔹 Loaded cog: {file}")
            except Exception as e:
                print(f"❌ Failed to load cog {file}: {e}")



# Start bot
if __name__ == "__main__":
    async def main():
        # `async with bot` runs Client.__aenter__, which rebinds http.loop to the
        # running loop. Without it, the rate-limit lock release scheduled via
        # loop.call_later() targets the import-time loop and never fires, so the
        # first reaction in a channel deadlocks its bucket and all later reactions
        # in that channel silently hang.
        async with bot:
            await load_cogs()
            await bot.start(TOKEN)

    asyncio.run(main())
