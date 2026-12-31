from logging import getLogger, config as logging_conf
logger_config = {}
logger_config['version'] = 1
logger_config['disable_existing_loggers'] = False
logger_config['formatters'] = {}
logger_config['formatters']['simple'] = {}
logger_config['formatters']['simple']['format'] = '%(asctime)s %(name)s:%(lineno)s %(funcName)s [%(levelname)s]: %(message)s'
logger_config['formatters']['simple']['format'] = '%(asctime)s %(levelname)s: %(message)s'
logger_config['handlers'] = {}
logger_config['handlers']['consoleHandler'] = {}
logger_config['handlers']['consoleHandler']['class'] = 'logging.StreamHandler'
logger_config['handlers']['consoleHandler']['level'] = 'INFO'
logger_config['handlers']['consoleHandler']['formatter'] = 'simple'
logger_config['handlers']['consoleHandler']['stream'] = 'ext://sys.stdout'
logger_config['handlers']['fileHandler'] = {}
logger_config['handlers']['fileHandler']['class'] = 'logging.FileHandler'
logger_config['handlers']['fileHandler']['level'] = 'DEBUG'
logger_config['handlers']['fileHandler']['formatter'] = 'simple'
logger_config['handlers']['fileHandler']['filename'] = '/log/custom/console.log'
logger_config['handlers']['discord'] = {}
logger_config['handlers']['discord']['class'] = 'logging.FileHandler'
logger_config['handlers']['discord']['level'] = 'DEBUG'
logger_config['handlers']['discord']['formatter'] = 'simple'
logger_config['handlers']['discord']['filename'] = '/log/custom/console.log'
logger_config['handlers']['discord.http'] = {}
logger_config['handlers']['discord.http']['class'] = 'logging.FileHandler'
logger_config['handlers']['discord.http']['level'] = 'DEBUG'
logger_config['handlers']['discord.http']['formatter'] = 'simple'
logger_config['handlers']['discord.http']['filename'] = '/log/custom/console.log'
logger_config['loggers'] = {}
logger_config['loggers']['__main__'] = {}
logger_config['loggers']['__main__']['level'] = 'DEBUG'
logger_config['loggers']['__main__']['handlers'] = ['consoleHandler', 'fileHandler']
logger_config['loggers']['__main__']['propagate'] = False
logger_config['loggers']['same_hierarchy'] = {}
logger_config['loggers']['same_hierarchy']['level'] = 'DEBUG'
logger_config['loggers']['same_hierarchy']['handlers'] = ['consoleHandler', 'fileHandler']
logger_config['loggers']['same_hierarchy']['propagate'] = False
logger_config['loggers']['lower.sub'] = {}
logger_config['loggers']['lower.sub']['level'] = 'DEBUG'
logger_config['loggers']['lower.sub']['handlers'] = ['consoleHandler', 'fileHandler']
logger_config['loggers']['lower.sub']['propagate'] = False
logger_config['root'] = {}
logger_config['root']['level'] = 'INFO'
logging_conf.dictConfig(logger_config)
logger = getLogger(__name__)
logger.info('Init')

import os, sys
import hashlib
import traceback
import discord
from discord.ext import commands, tasks
import json
import datetime
from zoneinfo import ZoneInfo
import math
from dotenv import load_dotenv
from google import genai

APP_VERSION = '0.9'
INIT_TIME = datetime.datetime.now(datetime.timezone.utc)

logger.info(datetime.datetime.now(ZoneInfo("Asia/Tokyo")))

load_dotenv()
TOKEN_DISCORD = os.environ['TOKEN_DISCORD']
if len(TOKEN_DISCORD) > 0:
    logger.info('Load & set the token DISCORD: {}'.format(
        hashlib.sha256(TOKEN_DISCORD.encode()).hexdigest()[:10]
    ))
else:
    raise ValueError('Require the token.discord')

USER_CONFIG = '/etc/custom/user.json'
if not os.path.exists(USER_CONFIG):
    with open(USER_CONFIG, 'w', encoding = 'utf-8') as f:
        json.dump({}, f, ensure_ascii = False, indent = 4)

TEST_GUILD = None

logger.info(f'develop_mode: {os.environ.get('develop_mode', 0)}')
if int(os.environ.get('develop_mode', 0)) == 1:
    APP_VERSION += f'-dev-r{datetime.datetime.now(ZoneInfo("Asia/Tokyo")).strftime("%Y%m%d-%H%M%S")}'
    TEST_GUILD = os.environ.get('TEST_GUILD_ID', '').strip()
    if TEST_GUILD.isdigit():
        TEST_GUILD = discord.Object(id=int(TEST_GUILD))
    else:
        logger.warning('TEST_GUILD_ID is missing or invalid; skipping guild object creation')
logger.info(f'APP_VERSION: {APP_VERSION}')

intents = discord.Intents.default()
intents.message_content = True
intents.reactions = True
intents.typing = True
client = discord.Client(intents = intents)
tree = discord.app_commands.CommandTree(client)

@tasks.loop(seconds = 3600)
async def loops():
    pass
    # os.execv(sys.executable, [sys.executable] + sys.argv)

@tree.command(name = "help", description = "コマンドヘルプを表示します。")
async def help(interaction: discord.Interaction):
    logger.info((
        f'command: {interaction.command.name if interaction.command else None} '
        f'user.id: {interaction.user.id} '
        f'guild.id: {interaction.guild_id} '
        f'channel.id: {interaction.channel_id} '
    ))
    logger.debug(f'command: {interaction.command.name if interaction.command else None}')
    logger.debug(f'user.id: {interaction.user.id}')
    logger.debug(f'user.username: {interaction.user.name}')
    logger.debug(f'user.global_name: {interaction.user.global_name}')
    logger.debug(f'user.nickname: {getattr(interaction.user, "display_name", None)}')
    logger.debug(f'guild.id: {interaction.guild_id}')
    logger.debug(f'guild.name: {interaction.guild.name if interaction.guild else None}')
    logger.debug(f'channel.id: {interaction.channel_id}')
    logger.debug(f'channel.name: {getattr(interaction.channel, "name", None)}')

    embed = discord.Embed(
        title = "/help",
        description = f"Version: {APP_VERSION}",
        timestamp = INIT_TIME
    )
    embed.add_field(name = "/help", value = "コマンドヘルプを表示します。", inline = False)
    embed.add_field(name = "/ping", value = "Botのレイテンシを測定します。", inline = False)
    embed.add_field(
        name = "/authorize",
        value = "Google Gemini AI API Key を設定します。再設定する場合もこちら\nhttps://aistudio.google.com/api-keys",
        inline = False,
    )
    embed.add_field(
        name = "/modelchange",
        value = "使用するAI modelを変更します。\nhttps://aistudio.google.com/docs#meet-the-models",
        inline = False,
    )
    embed.add_field(
        name = "/okgemini",
        value = "Google Gemini AIによる生成を行います。",
        inline = False,
    )
    await interaction.response.send_message(embed = embed, ephemeral = True)# ephemeral = True → 「これらはあなただけに表示されています」

@tree.command(name = "ping", description = "Botのレイテンシを測定します。")
async def ping(interaction: discord.Interaction):
    logger.info((
        f'command: {interaction.command.name if interaction.command else None} '
        f'user.id: {interaction.user.id} '
        f'guild.id: {interaction.guild_id} '
        f'channel.id: {interaction.channel_id} '
    ))
    logger.debug(f'command: {interaction.command.name if interaction.command else None}')
    logger.debug(f'user.id: {interaction.user.id}')
    logger.debug(f'user.username: {interaction.user.name}')
    logger.debug(f'user.global_name: {interaction.user.global_name}')
    logger.debug(f'user.nickname: {getattr(interaction.user, "display_name", None)}')
    logger.debug(f'guild.id: {interaction.guild_id}')
    logger.debug(f'guild.name: {interaction.guild.name if interaction.guild else None}')
    logger.debug(f'channel.id: {interaction.channel_id}')
    logger.debug(f'channel.name: {getattr(interaction.channel, "name", None)}')

    # Ping値を秒単位で取得
    raw_ping = client.latency

    # ミリ秒に変換して丸める
    ping = round(raw_ping * 10**3)

    embed = discord.Embed(
        title = "/ping",
        description = f"Pong! Bot RTT: {ping}ms",
        timestamp = datetime.datetime.now(datetime.timezone.utc),
    )
    logger.info(f'Ping/Pong: {ping}ms')

    # 送信する
    await interaction.response.send_message(embed = embed, ephemeral = True)# ephemeral = True → 「これらはあなただけに表示されています」

@tree.command(name = "authorize", description = "Google Gemini AI API Key を設定します。再設定する場合もこちら\nhttps://aistudio.google.com/api-keys")
async def googleai_1(interaction: discord.Interaction, apikey: str):
    logger.info((
        f'command: {interaction.command.name if interaction.command else None} '
        f'user.id: {interaction.user.id} '
        f'guild.id: {interaction.guild_id} '
        f'channel.id: {interaction.channel_id} '
    ))
    logger.debug(f'command: {interaction.command.name if interaction.command else None}')
    logger.debug(f'user.id: {interaction.user.id}')
    logger.debug(f'user.username: {interaction.user.name}')
    logger.debug(f'user.global_name: {interaction.user.global_name}')
    logger.debug(f'user.nickname: {getattr(interaction.user, "display_name", None)}')
    logger.debug(f'guild.id: {interaction.guild_id}')
    logger.debug(f'guild.name: {interaction.guild.name if interaction.guild else None}')
    logger.debug(f'channel.id: {interaction.channel_id}')
    logger.debug(f'channel.name: {getattr(interaction.channel, "name", None)}')

    try:
        # ユーザごとの設定読込み
        USER_CONFIG_DATA = None
        with open(USER_CONFIG, 'r', encoding = 'utf-8') as f:
            USER_CONFIG_DATA = json.load(f)

        logger.debug(USER_CONFIG_DATA)
        USER_CONFIG_DATA.setdefault(f'{interaction.guild_id}', {}).setdefault(f'{interaction.channel_id}', {}).setdefault(f'{interaction.user.id}', {})['created_at'] = datetime.datetime.now(ZoneInfo("Asia/Tokyo")).isoformat()
        USER_CONFIG_DATA[f'{interaction.guild_id}']['name'] = interaction.guild.name if interaction.guild else None
        USER_CONFIG_DATA[f'{interaction.guild_id}'][f'{interaction.channel_id}']['name'] = getattr(interaction.channel, "name", None)
        USER_CONFIG_DATA[f'{interaction.guild_id}'][f'{interaction.channel_id}'][f'{interaction.user.id}']['username'] = interaction.user.name
        USER_CONFIG_DATA[f'{interaction.guild_id}'][f'{interaction.channel_id}'][f'{interaction.user.id}']['global_name'] = interaction.user.global_name
        USER_CONFIG_DATA[f'{interaction.guild_id}'][f'{interaction.channel_id}'][f'{interaction.user.id}']['nickname'] = getattr(interaction.user, "display_name", None)
        USER_CONFIG_DATA[f'{interaction.guild_id}'][f'{interaction.channel_id}'][f'{interaction.user.id}']['name'] = getattr(interaction.user, "display_name", None)
        USER_CONFIG_DATA[f'{interaction.guild_id}'][f'{interaction.channel_id}'][f'{interaction.user.id}']['apikey'] = apikey
        USER_CONFIG_DATA[f'{interaction.guild_id}'][f'{interaction.channel_id}'][f'{interaction.user.id}']['aimodel'] = 'gemini-3.1-flash-lite'
        USER_CONFIG_DATA[f'{interaction.guild_id}'].setdefault(f'{interaction.user.id}', {})['apikey'] = apikey
        USER_CONFIG_DATA[f'{interaction.guild_id}'].setdefault(f'{interaction.user.id}', {})['aimodel'] = 'gemini-3.1-flash-lite'
        logger.debug(USER_CONFIG_DATA)

        with open(USER_CONFIG, 'w', encoding = 'utf-8') as f:
            json.dump(USER_CONFIG_DATA, f, ensure_ascii = False, indent = 4)

        guild_cfg = USER_CONFIG_DATA.get(f'{interaction.guild_id}')
        channel_cfg = guild_cfg.get(f'{interaction.channel_id}') if isinstance(guild_cfg, dict) else None
        user_cfg = channel_cfg.get(f'{interaction.user.id}') if isinstance(channel_cfg, dict) else None

        embed = discord.Embed(
            title = f"/{interaction.command.name if interaction.command else 'Unknown'}",
            description = "編集内容は全て注意深く記録されています。",
            color = 0x00A968,
            timestamp = datetime.datetime.now(datetime.timezone.utc),
        )
    except (Exception) as e:
        tb = traceback.extract_tb(sys.exc_info()[2])[-1]
        err_type = type(e).__name__
        logger.error(f"[{err_type}] {tb.filename}:{tb.lineno} ({tb.name}) - {e}")

        embed = discord.Embed(
            title = f"/{interaction.command.name if interaction.command else 'Unknown'}",
            description = "Error Occurred",
            color = 0xE0115F,
            timestamp = datetime.datetime.now(datetime.timezone.utc),
        )

    await interaction.response.send_message(embed = embed, ephemeral = True)# ephemeral = True → 「これらはあなただけに表示されています」

@tree.command(name = "modelchange", description = "使用するAI modelを変更します。\nhttps://aistudio.google.com/docs#meet-the-models")
@discord.app_commands.choices(model=[
    discord.app_commands.Choice(name="<default>gemini-3.1-flash-lite", value="gemini-3.1-flash-lite"),
    discord.app_commands.Choice(name="[Gemini 4]gemini-4-carbon", value="gemini-4-carbon"),
    discord.app_commands.Choice(name="[Gemini 4]gemini-4-neon", value="gemini-4-neon"),
    discord.app_commands.Choice(name="[Gemini 4]gemini-helium", value="gemini-helium"),
    discord.app_commands.Choice(name="[Gemini 4]gemini-live-1", value="gemini-live-1"),
    discord.app_commands.Choice(name="[Gemini 4]gemini-live-duplex-1", value="gemini-live-duplex-1"),
    discord.app_commands.Choice(name="[Gemini 4]gemini-4-live-translate", value="gemini-4-live-translate"),
    discord.app_commands.Choice(name="[Gemini 3]gemini-3.8-flash", value="gemini-3.8-flash"),
    discord.app_commands.Choice(name="[Gemini 3]gemini-3.8-live", value="gemini-3.8-live"),
    discord.app_commands.Choice(name="[Gemini 3]gemini-3.8-live-extended-thinking", value="gemini-3.8-live-extended-thinking"),
    discord.app_commands.Choice(name="[Gemini 3]gemini-3.6-flash", value="gemini-3.6-flash"),
    discord.app_commands.Choice(name="[Gemini 3]gemini-3.5-flash-lite", value="gemini-3.5-flash-lite"),
    discord.app_commands.Choice(name="[Gemini 3]gemini-3.1-flash-lite", value="gemini-3.1-flash-lite"),
    discord.app_commands.Choice(name="[Gemini 3]gemini-nano-banana-3", value="gemini-nano-banana-3"),
    discord.app_commands.Choice(name="[Gemini 3]gemini-nano-banana-2.1", value="gemini-nano-banana-2.1"),
    discord.app_commands.Choice(name="[Gemini 3]gemini-3.1-flash-image", value="gemini-3.1-flash-image"),
    discord.app_commands.Choice(name="[Gemini 3]gemini-3.1-flash-lite-image", value="gemini-3.1-flash-lite-image"),
    discord.app_commands.Choice(name="[Gemini 3]gemini-3-pro-image", value="gemini-3-pro-image"),
])
async def googleai_2(interaction: discord.Interaction, model: discord.app_commands.Choice[str]):
    logger.info((
        f'command: {interaction.command.name if interaction.command else None} '
        f'user.id: {interaction.user.id} '
        f'guild.id: {interaction.guild_id} '
        f'channel.id: {interaction.channel_id} '
    ))
    logger.debug(f'command: {interaction.command.name if interaction.command else None}')
    logger.debug(f'user.id: {interaction.user.id}')
    logger.debug(f'user.username: {interaction.user.name}')
    logger.debug(f'user.global_name: {interaction.user.global_name}')
    logger.debug(f'user.nickname: {getattr(interaction.user, "display_name", None)}')
    logger.debug(f'guild.id: {interaction.guild_id}')
    logger.debug(f'guild.name: {interaction.guild.name if interaction.guild else None}')
    logger.debug(f'channel.id: {interaction.channel_id}')
    logger.debug(f'channel.name: {getattr(interaction.channel, "name", None)}')

    try:
        # ユーザごとの設定読込み
        USER_CONFIG_DATA = None
        with open(USER_CONFIG, 'r', encoding = 'utf-8') as f:
            USER_CONFIG_DATA = json.load(f)

        logger.debug(USER_CONFIG_DATA)
        USER_CONFIG_DATA.setdefault(f'{interaction.guild_id}', {}).setdefault(f'{interaction.channel_id}', {}).setdefault(f'{interaction.user.id}', {})['created_at'] = datetime.datetime.now(ZoneInfo("Asia/Tokyo")).isoformat()
        USER_CONFIG_DATA[f'{interaction.guild_id}']['name'] = interaction.guild.name if interaction.guild else None
        USER_CONFIG_DATA[f'{interaction.guild_id}'][f'{interaction.channel_id}']['name'] = getattr(interaction.channel, "name", None)
        USER_CONFIG_DATA[f'{interaction.guild_id}'][f'{interaction.channel_id}'][f'{interaction.user.id}']['username'] = interaction.user.name
        USER_CONFIG_DATA[f'{interaction.guild_id}'][f'{interaction.channel_id}'][f'{interaction.user.id}']['global_name'] = interaction.user.global_name
        USER_CONFIG_DATA[f'{interaction.guild_id}'][f'{interaction.channel_id}'][f'{interaction.user.id}']['nickname'] = getattr(interaction.user, "display_name", None)
        USER_CONFIG_DATA[f'{interaction.guild_id}'][f'{interaction.channel_id}'][f'{interaction.user.id}']['name'] = getattr(interaction.user, "display_name", None)
        USER_CONFIG_DATA[f'{interaction.guild_id}'][f'{interaction.channel_id}'][f'{interaction.user.id}']['apikey'] = USER_CONFIG_DATA[f'{interaction.guild_id}'][f'{interaction.channel_id}'][f'{interaction.user.id}'].get('apikey')
        USER_CONFIG_DATA[f'{interaction.guild_id}'][f'{interaction.channel_id}'][f'{interaction.user.id}']['aimodel'] = model.value
        USER_CONFIG_DATA[f'{interaction.guild_id}'].setdefault(f'{interaction.user.id}', {})['apikey'] = USER_CONFIG_DATA[f'{interaction.guild_id}'][f'{interaction.channel_id}'][f'{interaction.user.id}'].get('apikey')
        USER_CONFIG_DATA[f'{interaction.guild_id}'].setdefault(f'{interaction.user.id}', {})['aimodel'] = model.value
        logger.debug(USER_CONFIG_DATA)

        with open(USER_CONFIG, 'w', encoding = 'utf-8') as f:
            json.dump(USER_CONFIG_DATA, f, ensure_ascii = False, indent = 4)

        guild_cfg = USER_CONFIG_DATA.get(f'{interaction.guild_id}')
        channel_cfg = guild_cfg.get(f'{interaction.channel_id}') if isinstance(guild_cfg, dict) else None
        user_cfg = channel_cfg.get(f'{interaction.user.id}') if isinstance(channel_cfg, dict) else None

        apikey = user_cfg.get('apikey') if isinstance(user_cfg, dict) else None
        if apikey is None and isinstance(channel_cfg, dict):
            apikey = channel_cfg.get('apikey')

        embed = discord.Embed(
            title = f"/{interaction.command.name if interaction.command else 'Unknown'}",
            description = "編集内容は全て注意深く記録されています。",
            color = 0x00A968,
            timestamp = datetime.datetime.now(datetime.timezone.utc),
        )
        embed.add_field(
            name = 'apikey',
            value = '未設定' if apikey is None else '設定済み',
            inline = False
        )
        embed.add_field(
            name = 'model',
            value = f'{model.name}\n({model.value})',
            inline = False
        )
    except (Exception) as e:
        tb = traceback.extract_tb(sys.exc_info()[2])[-1]
        err_type = type(e).__name__
        logger.error(f"[{err_type}] {tb.filename}:{tb.lineno} ({tb.name}) - {e}")

        embed = discord.Embed(
            title = f"/{interaction.command.name if interaction.command else 'Unknown'}",
            description = "Error Occurred",
            color = 0xE0115F,
            timestamp = datetime.datetime.now(datetime.timezone.utc),
        )

    await interaction.response.send_message(embed = embed, ephemeral = True)# ephemeral = True → 「これらはあなただけに表示されています」

@tree.command(name = "okgemini", description = "Google Gemini AIによる生成を行います。")
async def googleai_3(interaction: discord.Interaction, prompt: str):
    logger.info((
        f'command: {interaction.command.name if interaction.command else None} '
        f'user.id: {interaction.user.id} '
        f'guild.id: {interaction.guild_id} '
        f'channel.id: {interaction.channel_id} '
    ))
    logger.debug(f'command: {interaction.command.name if interaction.command else None}')
    logger.debug(f'user.id: {interaction.user.id}')
    logger.debug(f'user.username: {interaction.user.name}')
    logger.debug(f'user.global_name: {interaction.user.global_name}')
    logger.debug(f'user.nickname: {getattr(interaction.user, "display_name", None)}')
    logger.debug(f'guild.id: {interaction.guild_id}')
    logger.debug(f'guild.name: {interaction.guild.name if interaction.guild else None}')
    logger.debug(f'channel.id: {interaction.channel_id}')
    logger.debug(f'channel.name: {getattr(interaction.channel, "name", None)}')

    await interaction.response.defer(ephemeral=False)

    try:
        # ユーザごとの設定読込み
        USER_CONFIG_DATA = None
        with open(USER_CONFIG, 'r', encoding = 'utf-8') as f:
            USER_CONFIG_DATA = json.load(f)

        guild_cfg = USER_CONFIG_DATA.get(f'{interaction.guild_id}')
        channel_cfg = guild_cfg.get(f'{interaction.channel_id}') if isinstance(guild_cfg, dict) else None
        user_cfg = channel_cfg.get(f'{interaction.user.id}') if isinstance(channel_cfg, dict) else None

        apikey = user_cfg.get('apikey') if isinstance(user_cfg, dict) else None
        if apikey is None and isinstance(channel_cfg, dict):
            apikey = channel_cfg.get('apikey')

        aimodel = user_cfg.get('aimodel') if isinstance(user_cfg, dict) else None
        if aimodel is None and isinstance(channel_cfg, dict):
            aimodel = channel_cfg.get('aimodel')
        if not aimodel:
            aimodel = 'gemini-3.1-flash-lite'

        g_client = genai.Client(api_key = apikey)

        g_response = g_client.models.generate_content(
            model = aimodel,
            contents = prompt,
        )

        response_text = g_response.text or ''
        if len(response_text) > 4000:
            response_text = response_text[:3997] + '...'

        embed = discord.Embed(
            title = f"/{interaction.command.name if interaction.command else 'Unknown'}",
            description = g_response.text,
            color = 0x00A968,
            timestamp = datetime.datetime.now(datetime.timezone.utc),
        )
        embed.add_field(name = 'model', value = f'{aimodel}', inline = False)
        embed.add_field(name = 'prompt', value = f'{prompt}', inline = False)
    except (Exception) as e:
        tb = traceback.extract_tb(sys.exc_info()[2])[-1]
        err_type = type(e).__name__
        logger.error(f"[{err_type}] {tb.filename}:{tb.lineno} ({tb.name}) - {e}")

        embed = discord.Embed(
            title = f"/{interaction.command.name if interaction.command else 'Unknown'}",
            description = "Error Occurred",
            color = 0xE0115F,
            timestamp = datetime.datetime.now(datetime.timezone.utc),
        )

    await interaction.followup.send(embed=embed, ephemeral=False)# ephemeral = True → 「これらはあなただけに表示されています」

@client.event
async def on_ready():
    logger.info('Connect OK id: {0}'.format(client.user.id))
    logger.info('Invite link: https://discord.com/oauth2/authorize?client_id={}&scope=bot'.format(client.user.id))

    # スラッシュコマンドを同期
    logger.info('Starting: Sync Tree Commands')
    if int(os.environ.get('develop_mode', 0)) == 1:
        if TEST_GUILD is not None:
            tree.clear_commands(guild = TEST_GUILD)
            tree.copy_global_to(guild = TEST_GUILD)
            await tree.sync(guild = TEST_GUILD)
            logger.info(f'Started: Sync Tree Commands: guild: {TEST_GUILD.id}')
        else:
            logger.warning('develop_mode is enabled, but TEST_GUILD is None; skipping guild sync')
    else:
        await tree.sync()
        logger.info('Started: Sync Tree Commands')

    if True:
        logger.info('Starting: Loop Task')
        loops.start()
        logger.info('Started: Loop Task')

    await client.change_presence(
        status = discord.Status.online,
        activity = discord.CustomActivity(name = client.user.name)
    )
    logger.info('Change presence to {}'.format(discord.Status.online))

    # 起動完了
    logger.info('Ready')

@client.event
async def on_connect():
    logger.info('Connected')

@client.event
async def on_disconnect():
    logger.warning('Disconnected')

@client.event
async def on_resumed():
    logger.info('resumed')

@client.event
async def on_error(event, args, kwargs):
    logger.error('on_error: {}'.format(
        event,
    ))
    logger.error(sys.exc_info())

@client.event
async def on_typing(channel, user, when):
    logger.info('on_typing: channel:{} user:{} when:{}'.format(
        channel.id,
        user.id,
        when,
    ))

@client.event
async def on_message_delete(message):
    logger.info('on_message_delete')

@client.event
async def on_bulk_message_delete(message):
    logger.info('on_bulk_message_delete')

@client.event
async def on_message_edit(before, after):
    # 送信者が自分自身である場合は弾く
    if after.author.id == client.user.id:
        return
    # 送信者がbotである場合は弾く
    if after.author.bot:
        logger.warning('Message author is BOT: {}({})'.format(
            after.author.name,
            after.author.id,
        ))
        return
    # テキストチャンネルのみ処理
    if after.channel.type != discord.ChannelType.text:
        logger.warning('Channel type is not text channel')
        return
    # メッセージ受取り
    logger.info('on_message_edit author: {}({}) guild:{} channel:{}'.format(
        after.author.name,
        after.author.id,
        after.guild.id,
        after.channel.id,
    ))
    logger.debug('on_message_edit author: {}({}) guild:{}({}) channel:{}({}) content:{}'.format(
        after.author.name,
        after.author.id,
        after.guild.id,
        after.guild.name,
        after.channel.id,
        after.channel.name,
        after.content,
    ))

@client.event
async def on_message(message):
    # 変数初期化
    timeu = datetime.datetime.now(datetime.timezone.utc)
    title = None
    descr = None
    color = 0x000000
    color_custom = {
        'success': 0x00FF00,
        'failure': 0xFF0000,
    }
    url = None
    text = None

    # 送信者が自分自身である場合は弾く
    if message.author.id == client.user.id:
        return
    # 送信者がbotである場合は弾く
    if message.author.bot:
        logger.warning('Message author is BOT: {}({})'.format(
            message.author.name,
            message.author.id,
        ))
        return
    # テキストチャンネルのみ処理
    if message.channel.type != discord.ChannelType.text:
        logger.warning('Channel type is not text channel')
        return

    # ユーザごとの設定読込み
    USER_CONFIG_DATA = None
    with open(USER_CONFIG, 'r', encoding = 'utf-8') as f:
        USER_CONFIG_DATA = json.load(f)


# botを起動
def main():
    logger.info('Connecting to Discord API')
    try:
        client.run(TOKEN_DISCORD)
    except discord.errors.PrivilegedIntentsRequired:
        logger.error(traceback.format_exc())
        sys.exit(1)

if __name__ == '__main__':
    main()
