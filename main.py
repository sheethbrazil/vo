import os
import asyncio
import discord
from discord.ext import commands

# مصفوفة تحتوي على إعدادات البوتات (التوكن المستدعى من البيئة + آيدي الروم الصوتي الخاص به)
BOTS_CONFIG = [
    {"token": os.getenv("BOT_TOKEN_1"), "channel_id": 1429240481568526428},
    {"token": os.getenv("BOT_TOKEN_2"), "channel_id": 1429240479014195392},
    {"token": os.getenv("BOT_TOKEN_3"), "channel_id": 1429240484349345904},
    {"token": os.getenv("BOT_TOKEN_4"), "channel_id": 1509723397221777589},
    {"token": os.getenv("BOT_TOKEN_5"), "channel_id": 1509723462925549750}
]

async def run_bot(config, bot_index):
    token = config["token"]
    channel_id = config["channel_id"]
    
    # التحقق من وجود التوكن لتجنب كراش الكود في Railway
    if not token:
        print(f"❌ خطأ: لم يتم العثور على BOT_TOKEN_{bot_index} في متغيرات البيئة!")
        return

    # إعداد الصلاحيات (Intents)
    intents = discord.Intents.default()
    bot = commands.Bot(command_prefix="!", intents=intents)

    @bot.event
    async def on_ready():
        print(f"✅ {bot.user.name} (بوت {bot_index}) متصل الآن!")
        
        # محاولة دخول الروم الصوتي المخصص
        try:
            channel = bot.get_channel(channel_id)
            if channel and isinstance(channel, discord.VoiceChannel):
                # إذا كان البوت متصل أصلاً بروم، ما يسوي شيء، لو مش متصل يدخل
                if not bot.voice_clients:
                    await channel.connect()
                    print(f"🔊 {bot.user.name} دخل الروم الصوتي: {channel.name}")
            else:
                print(f"❌ بوت {bot_index}: لم يتم العثور على الروم الصوتي، أو الآيدي غير صحيح.")
        except Exception as e:
            print(f"❌ حدث خطأ أثناء دخول بوت {bot_index} للروم: {e}")

    # ميزة ذكية: لو البوت طردوه من الروم أو فصل لأي سبب، يرجع يدخل تلقائياً
    @bot.event
    async def on_voice_state_update(member, before, after):
        if member.id == bot.user.id and after.channel is None:
            print(f"⚠️ {bot.user.name} تم إخراجه من الروم! محاولة إعادة الاتصال...")
            await asyncio.sleep(5) # انتظر 5 ثواني قبل إعادة الدخول
            try:
                channel = bot.get_channel(channel_id)
                if channel:
                    await channel.connect()
            except Exception as e:
                print(f"❌ فشل إعادة الاتصال لبوت {bot_index}: {e}")

    # تشغيل البوت
    async with bot:
        await bot.start(token)

async def main():
    # تشغيل الخمس بوتات معاً في نفس الوقت بـ Tasks منفصلة
    tasks = []
    for index, config in enumerate(BOTS_CONFIG, start=1):
        tasks.append(run_bot(config, index))
        
    await asyncio.gather(*tasks)

if __name__ == "__main__":
    # تشغيل الدالة الأساسية
    asyncio.run(main())