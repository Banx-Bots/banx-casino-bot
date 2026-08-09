import discord
from discord.ext import commands
import random
import json
import os
from datetime import datetime, timedelta

intents = discord.Intents.default()
intents.message_content = True

bot = commands.Bot(command_prefix="!", intents=intents)

DATA_FILE = "data.json"

# -----------------------
# LOAD / SAVE DATA
# -----------------------
def load_data():
    if not os.path.exists(DATA_FILE):
        return {}
    with open(DATA_FILE, "r") as f:
        return json.load(f)

def save_data(data):
    with open(DATA_FILE, "w") as f:
        json.dump(data, f, indent=4)

def get_user(data, user_id):
    if str(user_id) not in data:
        data[str(user_id)] = {
            "balance": 1000,
            "last_daily": ""
        }
    return data[str(user_id)]

# -----------------------
# READY EVENT
# -----------------------
@bot.event
async def on_ready():
    print(f"✅ Logged in as {bot.user}")

# -----------------------
# BALANCE
# -----------------------
@bot.command()
async def balance(ctx):
    data = load_data()
    user = get_user(data, ctx.author.id)
    await ctx.send(f"💰 {ctx.author.mention} Balance: {user['balance']} coins")

# -----------------------
# DAILY
# -----------------------
@bot.command()
async def daily(ctx):
    data = load_data()
    user = get_user(data, ctx.author.id)

    now = datetime.utcnow()
    if user["last_daily"]:
        last = datetime.fromisoformat(user["last_daily"])
        if now - last < timedelta(hours=24):
            await ctx.send("⏳ You already claimed your daily reward!")
            return

    reward = random.randint(200, 500)
    user["balance"] += reward
    user["last_daily"] = now.isoformat()

    save_data(data)
    await ctx.send(f"🎁 You received {reward} coins!")

# -----------------------
# SLOTS
# -----------------------
@bot.command()
async def slots(ctx, amount: int):
    data = load_data()
    user = get_user(data, ctx.author.id)

    if amount <= 0 or amount > user["balance"]:
        await ctx.send("❌ Invalid bet")
        return

    symbols = ["🍒", "🍋", "🍊", "💎", "7️⃣"]
    result = [random.choice(symbols) for _ in range(3)]

    winnings = 0
    if result[0] == result[1] == result[2]:
        winnings = amount * 5
    elif result[0] == result[1] or result[1] == result[2]:
        winnings = amount * 2

    user["balance"] -= amount
    user["balance"] += winnings

    save_data(data)

    await ctx.send(f"{' | '.join(result)}\n💰 You won {winnings} coins!")

# -----------------------
# BLACKJACK
# -----------------------
def draw_card():
    return random.randint(1, 11)

@bot.command()
async def blackjack(ctx, bet: int):
    data = load_data()
    user = get_user(data, ctx.author.id)

    if bet <= 0 or bet > user["balance"]:
        await ctx.send("❌ Invalid bet")
        return

    player = draw_card() + draw_card()
    dealer = draw_card() + draw_card()

    while player < 17:
        player += draw_card()

    while dealer < 17:
        dealer += draw_card()

    if player > 21:
        result = "❌ You bust!"
        winnings = -bet
    elif dealer > 21 or player > dealer:
        result = "🎉 You win!"
        winnings = bet
    elif player == dealer:
        result = "🤝 Draw!"
        winnings = 0
    else:
        result = "❌ You lose!"
        winnings = -bet

    user["balance"] += winnings
    save_data(data)

    await ctx.send(f"🃏 You: {player} | Dealer: {dealer}\n{result}")

# -----------------------
# LEADERBOARD
# -----------------------
@bot.command()
async def leaderboard(ctx):
    data = load_data()

    sorted_users = sorted(data.items(), key=lambda x: x[1]["balance"], reverse=True)

    msg = "🏆 Leaderboard:\n"
    for i, (user_id, info) in enumerate(sorted_users[:5], start=1):
        user = await bot.fetch_user(int(user_id))
        msg += f"{i}. {user.name} - {info['balance']} coins\n"

    await ctx.send(msg)

# -----------------------
# RUN BOT
# -----------------------
bot.run(os.getenv("DISCORD_TOKEN"))