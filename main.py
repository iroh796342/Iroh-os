import os, requests
from telegram import Update
from telegram.ext import Application, CommandHandler, ContextTypes

def get_rug(mint):
    try:
        r=requests.get(f"https://api.rugcheck.xyz/v1/tokens/{mint}/report",timeout=15).json()
        top10=sum([h.get('pct',0) for h in r.get('topHolders',[])[:10]])
        dev=next((h.get('pct',0) for h in r.get('topHolders',[]) if h.get('insider')),0)
        return {"top10":round(top10,2),"dev":round(dev,2)}
    except: return None

def get_dex(mint):
    try:
        r=requests.get(f"https://api.dexscreener.com/latest/dex/tokens/{mint}",timeout=10).json()
        p=r.get('pairs',[{}])[0]
        return {"liq":p.get('liquidity',{}).get('usd',0)}
    except: return None

async def check(update:Update,context:ContextTypes.DEFAULT_TYPE):
    if not context.args:
        await update.message.reply_text("Use: /check <address>");return
    mint=context.args[0].strip()
    await update.message.reply_text(f"Scanning {mint[:6]}...")
    rug=get_rug(mint);dex=get_dex(mint)
    risks=[]
    if rug:
        if rug['top10']>50:risks.append(f"Top10 {rug['top10']}%")
        if rug['dev']>15:risks.append(f"Dev {rug['dev']}%")
    if dex and dex['liq'] and dex['liq']<5000:risks.append("Low liq")
    verdict="🔴 DANGER" if len(risks)>=2 else "🟡 RISKY" if risks else "🟢 HEALTHY"
    msg=f"{verdict}\nTop10:{rug['top10'] if rug else '?'}%\nDev:{rug['dev'] if rug else '?'}%\nLiq:${int(dex['liq']) if dex and dex['liq'] else '?'}\nRisks:{', '.join(risks) if risks else 'None'}"
    await update.message.reply_text(msg)

async def start(update:Update,context:ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("IROH OS LIVE ✅ /check <CA>")

app=Application.builder().token(os.getenv("BOT_TOKEN")).build()
app.add_handler(CommandHandler("check",check))
app.add_handler(CommandHandler("start",start))
app.run_polling()
