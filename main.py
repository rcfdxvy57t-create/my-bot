import discord
from discord.ext import commands
from discord.ui import Button, View
import random
import asyncio
import os
from http.server import HTTPServer, BaseHTTPRequestHandler
import threading

# --- 1. جزء الخدعة لـ Koyeb (عشان ما يطلع Error) ---
class MyServer(BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200)
        self.send_header("Content-type", "text/html")
        self.end_headers()
        self.wfile.write(bytes("Bot is running perfectly!", "utf-8"))

def run_web_server():
    # المنفذ 8000 هو اللي يطلبه Koyeb في حسابات الـ Free
    server = HTTPServer(('0.0.0.0', 8000), MyServer)
    server.serve_forever()

# تشغيل السيرفر الوهمي في خلفية البوت
threading.Thread(target=run_web_server, daemon=True).start()

# --- 2. إعدادات البوت والألعاب (كودك الأصلي) ---
intents = discord.Intents.all()
bot = commands.Bot(command_prefix='!', intents=intents)

WELCOME_ID = 1459960380389327044
CHAT_ID = 1459960380389327052

# قاعدة بيانات النقاط والتحذيرات
users_db = {}

def get_user(uid):
    if uid not in users_db:
        users_db[uid] = {"points": 1000, "warns": 0}
    return users_db[uid]

# نظام الحماية (Auto-Mod)
@bot.event
async def on_message(message):
    if message.author.bot: return
    
    bad_words = ["سب1", "سب2", "سب3"] 
    if any(word in message.content for word in bad_words) or "http" in message.content:
        try:
            await message.delete()
            u = get_user(message.author.id)
            u["warns"] += 1
            await message.channel.send(f"⚠️ {message.author.mention} ممنوع السب أو الروابط! (تحذير {u['warns']}/3)", delete_after=5)
            if u["warns"] >= 3:
                await message.author.timeout(discord.utils.utcnow() + asyncio.timedelta(minutes=10))
                await message.channel.send(f"🚫 تم إعطاء ميوت لـ {message.author.name} لمدة 10 دقائق.")
        except: pass

    await bot.process_commands(message)

# نظام الألعاب السرية
class PrivateView(View):
    def __init__(self, secret_text):
        super().__init__(timeout=60)
        self.secret_text = secret_text
    @discord.ui.button(label="كشف هويتي/ورقتي 👁️", style=discord.ButtonStyle.danger)
    async def reveal(self, interaction: discord.Interaction, button: Button):
        await interaction.response.send_message(f"سرك هو: **{self.secret_text}** 🤫", ephemeral=True)

# الألعاب المطورة
@bot.command()
async def daqsh(ctx):
    if ctx.channel.id != CHAT_ID: return
    card = random.choice(["آس ♦️", "شايب ♠️", "بنت ♥️", "جوكر 🃏"])
    await ctx.send(f"🃏 {ctx.author.mention} وزعت لك ورقة داقش بالسر، اضغط الزر:", view=PrivateView(card))

@bot.command()
async def mafia(ctx):
    if ctx.channel.id != CHAT_ID: return
    role = random.choice(["مافيا 🔪", "دكتور 💉", "شرطي 👮", "مواطن 👤"])
    await ctx.send(f"🕵️ {ctx.author.mention} حددت دورك بالسر، اضغط الزر:", view=PrivateView(role))

@bot.command()
async def marry(ctx):
    if ctx.channel.id != CHAT_ID: return
    m = [u for u in ctx.guild.members if not u.bot]
    if len(m) < 2: return await ctx.send("ما فيه ناس كفاية بالسيرفر!")
    p1, p2 = random.sample(m, 2)
    await ctx.send(f"🎊 زواج مكس عشوائي: \n{p1.mention} ❤️ {p2.mention}!")

@bot.command()
async def roulette(ctx, bet: int):
    if ctx.channel.id != CHAT_ID: return
    u = get_user(ctx.author.id)
    if bet > u["points"]: return await ctx.send("نقاطك ما تكفي!")
    if random.random() < 0.45:
        u["points"] += bet
        await ctx.send(f"👑 فزت! رصيدك الجديد: {u['points']}")
    else:
        u["points"] -= bet
        await ctx.send(f"💀 خسرت! رصيدك المتبقي: {u['points']}")

# الترحيب والتشغيل
@bot.event
async def on_member_join(member):
    ch = bot.get_channel(WELCOME_ID)
    if ch:
        embed = discord.Embed(title="🌿 نورت VOR 🌿", description=f"أهلاً بك {member.mention}!", color=0x2ecc71)
        embed.set_image(url="https://images.unsplash.com/photo-1470071459604-3b5ec3a7fe05")
        await ch.send(embed=embed)

@bot.event
async def on_ready():
    print(f'✅ البوت أونلاين: {bot.user}')

# تشغيل البوت بالتوكن حقك
bot.run('MTQ2MDA0MzE0ODc5MjE3MjczMg.GlUE6M.fDfOssSbZ_d5nEVeg-BLbrd66ZY-R0Htv3k_Sc')
