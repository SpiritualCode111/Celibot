import discord
from discord.ext import commands
import json
import os

TOKEN = os.getenv("TOKEN")
DATA_FILE = "streaks.json"

intents = discord.Intents.default()
intents.message_content = True

bot = commands.Bot(command_prefix="!", intents=intents)


def load_data():
    if not os.path.exists(DATA_FILE):
        return {}
    with open(DATA_FILE, "r") as f:
        return json.load(f)


def save_data(data):
    with open(DATA_FILE, "w") as f:
        json.dump(data, f, indent=2)


@bot.event
async def on_ready():
    print(f"Logged in as {bot.user}")


@bot.command()
async def createstreak(ctx, *, streakname):
    data = load_data()
    user_id = str(ctx.author.id)

    data.setdefault(user_id, {})

    if streakname in data[user_id]:
        await ctx.send(f"❌ `{streakname}` already exists.")
        return

    data[user_id][streakname] = 0
    save_data(data)

    await ctx.send(f"✅ Created streak `{streakname}`.")


@bot.command()
async def streak(ctx, *, streakname):
    data = load_data()
    user_id = str(ctx.author.id)

    if user_id not in data or streakname not in data[user_id]:
        await ctx.send(f"❌ `{streakname}` not found.")
        return

    await ctx.send(f"```{streakname}: {data[user_id][streakname]} days```")


@bot.command()
async def streaks(ctx):
    data = load_data()
    user_id = str(ctx.author.id)

    if user_id not in data or not data[user_id]:
        await ctx.send("No streaks found.")
        return

    lines = [f"{name}: {days} days" for name, days in data[user_id].items()]
    await ctx.send("```" + "\n".join(lines) + "```")


@bot.command()
async def deletestreak(ctx, *, streakname):
    data = load_data()
    user_id = str(ctx.author.id)

    if user_id not in data or streakname not in data[user_id]:
        await ctx.send(f"❌ `{streakname}` not found.")
        return

    del data[user_id][streakname]
    save_data(data)

    await ctx.send(f"🗑️ Deleted streak `{streakname}`.")


@bot.event
async def on_message(message):
    if message.author.bot:
        return

    await bot.process_commands(message)

    if not message.content.startswith("!"):
        return

    parts = message.content[1:].split()

    if len(parts) != 2:
        return

    streakname, number = parts

    if not number.isdigit():
        return

    data = load_data()
    user_id = str(message.author.id)

    if user_id not in data or streakname not in data[user_id]:
        return

    data[user_id][streakname] = int(number)
    save_data(data)

    await message.channel.send(f"✅ Set `{streakname}` to `{number}` days.")


bot.run(TOKEN)