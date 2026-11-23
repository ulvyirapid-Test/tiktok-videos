"""Light chat-UI explainer (1080x1920): AI Sales Agent for a shop.
Usage: python3 build.py OUT.mp4 [seed] | python3 build.py --peek OUT_DIR"""
import asyncio, json, os, random, shutil, subprocess, sys, tempfile
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "worktips")); sys.path.insert(0, os.path.join(HERE, ".."))
import render as R
from playwright.async_api import async_playwright

TOPIC = "AI Sales Agent ដែលជួយហាងលក់តាម Messenger"

def E(html, at, **kw):
    attrs = "".join(f' data-{k}="{v}"' for k, v in kw.items())
    return f'<div class="el" data-at="{at}"{attrs}>{html}</div>'

def qr():
    random.seed(7); cells = []
    for r in range(11):
        for c in range(11):
            corner = (r < 3 and c < 3) or (r < 3 and c > 7) or (r > 7 and c < 3)
            on = corner and not (r % 2 == 1 and (c % 2 == 1)) if corner else random.random() < 0.5
            cells.append("<i></i>" if on else '<i class="o"></i>')
    return '<div class="qr">' + "".join(cells) + "</div>"

MS = '<div class="ic" style="background:#0084FF">💬</div>'
TG = '<div class="ic" style="background:#229ED9">✈️</div>'
def chead(icon, name, tag): return f'<div class="chead">{icon}<span>{name}</span><span class="tag">{tag}</span></div>'

SCENES = [
 dict(bg="linear-gradient(180deg,#F1F5FB,#E6EEF9)",
  speak="ភ្ញៀវឆាតច្រើន ឆ្លើយមិនទាន់? AI Sales Agent ឆ្លើយភ្ញៀវទាំងយប់ទាំងថ្ងៃ ផ្ញើតម្លៃ និងទទួល Order ជំនួសអ្នក។",
  cap=["ភ្ញៀវឆាត *ច្រើនពេក*?", "AI ឆ្លើយ *២៤/៧*", "ផ្ញើតម្លៃ · ទទួល *Order*"],
  html=E('<div class="h1">AI ឆ្លើយភ្ញៀវ<br><span class="hl">២៤/៧</span> 🤖</div>', 0) +
   E('<div class="card" style="position:relative">' + chead(MS, "Inbox · ហាង", "Messenger") +
     '<div class="msgs">' + "".join(f'<div class="b c">{q}</div>' for q in ["តម្លៃប៉ុន្មាន?", "មានស្តុកទេ?", "បង់តាម KHQR បានទេ?"]) + E('<div class="b a" style="margin-left:auto"><small>🤖 AI</small>ឆ្លើយរួច ✅ ៩៩ សារ</div>', 0.75, pop=1) +
     '</div>' + E('<div class="badge">24</div>', 0.0, until=0.35) + E('<div class="badge">57</div>', 0.35, until=0.6) + E('<div class="badge">99+</div>', 0.6) +
     '</div>', 0.05, pop=1)),
 dict(bg="linear-gradient(180deg,#ECFDF7,#E0F5EE)",
  speak="AI Sales Agent ធ្វើការបួនជំហាន៖ ឆ្លើយភ្ញៀវក្នុង Messenger, គិតលុយ, ផ្ញើ KHQR, ហើយប្រាប់បុគ្គលិកក្នុង Telegram ឱ្យ Confirm។",
  cap=["AI Sales Agent", "ធ្វើការ *៤ ជំហាន*", "ឆ្លើយ → គិតលុយ → KHQR", "→ បុគ្គលិក *Confirm*"],
  html=E('<div class="label">ដំណើរការ ៤ ជំហាន</div>', 0) + '<div class="flow">' +
   E('<div class="n"><div class="ic">💬</div><b>ឆ្លើយភ្ញៀវ</b></div>', 0.15, pop=1) + E('<div class="ar">→</div>', 0.25) +
   E('<div class="n"><div class="ic">🧾</div><b>គិតលុយ</b></div>', 0.35, pop=1) + E('<div class="ar">→</div>', 0.45) +
   E('<div class="n"><div class="ic">📲</div><b>KHQR</b></div>', 0.55, pop=1) + E('<div class="ar">→</div>', 0.65) +
   E('<div class="n"><div class="ic">✅</div><b>Confirm</b></div>', 0.75, pop=1) + '</div>'),
 dict(bg="linear-gradient(180deg,#EFF6FF,#DBEAFE)",
  speak="ឧទាហរណ៍ ភ្ញៀវសួរក្នុង Messenger ថា កាស Pro មានស្តុកទេ? AI អានតារាងទំនិញ ហើយឆ្លើយភ្លាម ព្រមទាំងផ្ញើរូប និងតម្លៃ។",
  cap=["ភ្ញៀវសួរក្នុង *Messenger*", "AI អាន *តារាងទំនិញ*", "ឆ្លើយភ្លាម + រូប + តម្លៃ"],
  html=E('<div class="label">① ភ្ញៀវសួរ → AI ឆ្លើយ</div>', 0) +
   E('<div class="card">' + chead(MS, "Sokha · Messenger", "AI") + '<div class="msgs">' +
     E('<div class="b c">កាស Pro មានស្តុកទេ? តម្លៃប៉ុន្មាន?</div>', 0.1) +
     E('<div class="dots">• • •</div>', 0.3, until=0.45, blink=1) +
     E('<div class="b a"><small>🤖 AI</small>មាន! នៅសល់ ១២ គ្រឿង 👍<div class="prod"><div class="pi" style="width:160px;height:160px;font-size:100px">🎧</div><div><b>Earbuds Pro</b><span>$25</span></div></div></div>', 0.45, pop=1) +
     '</div></div>', 0.02)),
 dict(bg="linear-gradient(180deg,#FFFBEB,#FEF3C7)",
  speak="ពេលភ្ញៀវព្រមយក AI សួរឈ្មោះ លេខទូរស័ព្ទ និងអាសយដ្ឋាន។ រួច Make គណនាលុយសរុបពីតារាង៖ តម្លៃ ដកបញ្ចុះតម្លៃ បូកថ្លៃដឹក ដើម្បីកុំឱ្យខុស។",
  cap=["ភ្ញៀវព្រមយក", "AI សួរ *ឈ្មោះ · លេខ · អាសយដ្ឋាន*", "*Make* គណនាលុយសរុប ពីតារាង"],
  html=E('<div class="label">② គិតលុយសរុប</div>', 0) +
   E('<div class="card">' + chead('<div class="ic" style="background:#D97706">🧾</div>', "សង្ខេបការកុម្ម៉ង់", "#1024") +
     E('<div class="row"><span>👤 សុខា · 012 345 678</span></div>', 0.1) + E('<div class="row"><span>📍 ភ្នំពេញ · ផ្លូវ 271</span></div>', 0.2) +
     E('<div class="row"><span>Earbuds Pro × 1</span><span>$25.00</span></div>', 0.4) +
     E('<div class="row"><span>Promo 10% (ពី Sheet)</span><span class="minus">−$2.50</span></div>', 0.55) +
     E('<div class="row"><span>ថ្លៃដឹក (ភ្នំពេញ)</span><span>$1.50</span></div>', 0.7) +
     E('<div class="row tot"><span>សរុប</span><span class="hl">$24.00</span></div>', 0.72, pop=1) + '</div>', 0.02)),
 dict(bg="linear-gradient(180deg,#FEF2F2,#FDE4E4)",
  speak="បន្ទាប់មក AI ផ្ញើ KHQR របស់ហាង ហើយប្រាប់ចំនួនលុយ ២៤ ដុល្លារ។ ភ្ញៀវស្កេន វាយចំនួនលុយ បង់ ហើយផ្ញើរូបបង្កាន់ដៃមកវិញ។",
  cap=["AI ផ្ញើ *KHQR* របស់ហាង", "+ ប្រាប់ចំនួនលុយ *$24*", "ភ្ញៀវស្កេនបង់ · ផ្ញើរូបបង្កាន់ដៃ 🧾"],
  html=E('<div class="label">③ ផ្ញើ KHQR</div>', 0) +
   E('<div class="card khqr"><div class="bar">KHQR · ហាង</div>' + qr() + '</div>', 0.1, pop=1) + E('<div class="b a" style="align-self:flex-end"><small>🤖 AI</small>សូមបង់ <b>$24.00</b> 🙏</div>', 0.3) +
   E('<div class="b c" style="align-self:flex-start">📎 បង់រួចហើយ ✅</div>', 0.6) + E('<div class="li" style="font-size:38px"><i>⚠️</i>រូបបង្កាន់ដៃ<b>អាចក្លែងបាន</b> → ពិនិត្យ App ធនាគារ</div>', 0.8)),
 dict(bg="linear-gradient(180deg,#F0F9FF,#E0F2FE)",
  speak="សំខាន់៖ AI មិនសម្រេចរឿងលុយទេ។ វាផ្ញើ Order ទៅក្រុមបុគ្គលិកក្នុង Telegram។ បុគ្គលិកពិនិត្យថាលុយចូលកម្មវិធីធនាគារពិតមែន ទើបចុច Confirm ហើយ AI ប្រាប់ភ្ញៀវ។ បើលុយមិនទាន់ចូល ចុច មិនទាន់ចូល ហើយ AI សុំភ្ញៀវពិនិត្យម្តងទៀត។",
  cap=["AI *មិនសម្រេចរឿងលុយ*", "Order ទៅក្រុម *Telegram*", "បុគ្គលិកពិនិត្យលុយចូល", "ចុច *Confirm* → AI ប្រាប់ភ្ញៀវ", "មិនទាន់ចូល → AI សុំ*ពិនិត្យម្តងទៀត*"],
  html=E('<div class="label">④ មនុស្ស Confirm</div>', 0) +
   E('<div class="card">' + chead(TG, "Staff group · Telegram", "Bot") +
     '<div class="row"><span>🔔 Order ថ្មី #1024 · សុខា</span><span class="hl">$24.00</span></div>' +
     '<div class="row" style="font-size:38px;color:#334155"><span>📎 រូបបង់ប្រាក់ · ពិនិត្យក្នុង App ធនាគារ</span></div>' +
     '<div style="display:flex;gap:20px;justify-content:center;margin-top:18px">' + E('<span class="btn">✓ Confirm</span>', 0.3, press=0.62) + E('<span class="btn" style="background:#F1F5F9;color:#64748B;border-color:#CBD5E1">✗ មិនទាន់ចូល</span>', 0.35) + '</div></div>', 0.05) +
   E('<div class="ntf"><div class="ic" style="background:#0D9488">🤖</div><div><small>AI → សុខា</small>✅ បានទទួល! កំពុងវេចខ្ចប់ 📦</div></div>', 0.72, pop=1)),
 dict(bg="linear-gradient(180deg,#F5F3FF,#EDE9FE)",
  speak="យើងប្រាប់ AI កុំទាយ៖ បើមិនដឹង ឬភ្ញៀវខឹង វាជូនដំណឹងបុគ្គលិក។ បុគ្គលិកចុច Take over ក្នុង Telegram។ Make សរសេរពាក្យ Human ក្នុង Sheet ហើយ AI ឃើញ ក៏ឈប់ឆ្លើយ ឱ្យបុគ្គលិកឆាតជំនួស។ ចុច Release ពេលចង់ឱ្យ AI ឆ្លើយវិញ។",
  cap=["AI មិនដឹង? → *កុំទាយ*", "ជូនដំណឹងបុគ្គលិក 🔔", "*Take over* → Sheet = Human", "AI ឈប់ · មនុស្សឆាត", "*Release* → AI ឆ្លើយវិញ"],
  html=E('<div class="label">AI មិនដឹង → កុំទាយ → មនុស្សជួយ</div>', 0) +
   E('<div class="card"><div class="msgs">' + E('<div class="b c">ខ្ញុំចង់ដូរកាសដែលខូច…</div>', 0.05) +
     E('<div class="b a"><small>🤖 AI</small>ខ្ញុំបញ្ជូនទៅបុគ្គលិក សូមរង់ចាំបន្តិច 🙏</div>', 0.3) + '</div></div>', 0.02) +
   E('<div class="ntf"><div class="ic" style="background:#229ED9">🔔</div><div style="flex:1"><small>Telegram · Staff</small>សុខា ត្រូវការមនុស្ស</div>' +
     E('<span class="btn">✋ Take over</span>', 0.4, press=0.5) + '</div>', 0.35, pop=1) +
   E('<div class="card" style="padding:24px 34px"><div class="row"><span>📊 Sheet · សុខា · ស្ថានភាព</span>' + E('<b class="hl">AI</b>', 0.0, until=0.55) + E('<b class="am">Human ✋</b>', 0.55) + '</div></div>', 0.5)),
 dict(bg="linear-gradient(180deg,#F0FDF4,#DCFCE7)",
  speak="ត្រូវការអ្វីខ្លះដើម្បីបង្កើត? Facebook Page, Make ឬ n8n សម្រាប់តភ្ជាប់, AI Model, Google Sheet ជាតារាងទំនិញនិងស្តុក, និង Telegram Bot សម្រាប់ក្រុមបុគ្គលិក។",
  cap=["ត្រូវការអ្វីខ្លះ?", "*Facebook Page* + *Make / n8n*", "AI Model + *Google Sheet*", "+ *Telegram Bot*"],
  html=E('<div class="h2">ត្រូវការ<span class="hl">អ្វីខ្លះ?</span> 🛠️</div>', 0) + '<div class="list">' +
   E('<div class="li big"><i>📘</i><div><b>Facebook Page</b><small>ភ្ញៀវឆាតក្នុង Messenger</small></div></div>', 0.12, pop=1) +
   E('<div class="li big"><i>🔗</i><div><b>Make / n8n</b><small>តភ្ជាប់ · គណនាលុយ</small></div></div>', 0.3, pop=1) +
   E('<div class="li big"><i>🧠</i><div><b>AI Model</b><small>ខួរក្បាលឆ្លើយភ្ញៀវ</small></div></div>', 0.45, pop=1) +
   E('<div class="li big"><i>📊</i><div><b>Google Sheet</b><small>តម្លៃ · ស្តុក · Order</small></div></div>', 0.58, pop=1) +
   E('<div class="li big"><i>✈️</i><div><b>Telegram Bot</b><small>បុគ្គលិក Confirm</small></div></div>', 0.78, pop=1) + '</div>'),
 dict(bg="linear-gradient(180deg,#FFF7ED,#FFEDD5)",
  speak="ច្បាប់សំខាន់៖ ឱ្យ AI ឆ្លើយតែពីតារាងទំនិញ កុំសន្យាអ្វីដែលហាងមិនមាន។ យប់ AI ប្រាប់ភ្ញៀវថា បុគ្គលិកនឹង Confirm ព្រឹកស្អែក។ Messenger អនុញ្ញាតឱ្យ Bot ឆ្លើយបាន ក្នុង ២៤ ម៉ោង ក្រោយសារចុងក្រោយរបស់ភ្ញៀវ។ ហើយចាប់ផ្តើមពីការឆ្លើយសំណួរសិន។",
  cap=["AI ឆ្លើយតែពី *តារាងទំនិញ*", "យប់ → *Confirm ព្រឹកស្អែក*", "Bot ឆ្លើយបាន *២៤ម៉ោង ក្រោយសារភ្ញៀវ*", "ចាប់ផ្តើម *តូចៗ* សិន"],
  html=E('<div class="h2">⚠️ ច្បាប់<span class="am">សំខាន់</span></div>', 0) + '<div class="list">' +
   E('<div class="li"><i>📋</i>AI ឆ្លើយតែពីតារាងទំនិញ · <b>មិនសន្យាអ្វីដែលគ្មាន</b></div>', 0.12) +
   E('<div class="li"><i>🌙</i>យប់៖ «បុគ្គលិកនឹង <b>Confirm ព្រឹកស្អែក</b>»</div>', 0.4) +
   E('<div class="li"><i>⏱️</i>Bot ឆ្លើយបាន<b> ២៤ម៉ោង ក្រោយភ្ញៀវផ្ញើសារ</b></div>', 0.55) + E('<div class="li"><i>🚀</i>ចាប់ផ្តើមពី<b>ឆ្លើយសំណួរ</b>សិន រួចបន្ថែម Order</div>', 0.75) + '</div>'),
 dict(bg="linear-gradient(180deg,#F1F5FB,#E2E8F0)",
  speak="ហាងរបស់អ្នក លក់អ្វី? Comment ប្រាប់ខ្ញុំ ខ្ញុំនឹងណែនាំថា AI គួរជួយអ្វីមុនគេ។ Save ទុក ហើយចុច Follow។",
  cap=["ហាងអ្នក *លក់អ្វី?*", "Comment ប្រាប់ខ្ញុំ 👇", "*Save* ទុក · ចុច *Follow* @ulvyi"],
  html=E('<div class="cta-big" style="font-size:92px">ហាងរបស់អ្នក<br><span class="hl">លក់អ្វី?</span> 👇</div>', 0) +
   E('<div class="li" style="width:auto"><i>💬</i>Comment → ខ្ញុំណែនាំថា AI គួរជួយអ្វីមុន</div>', 0.3) +
   E('<div class="follow">🔔 Follow @ulvyi</div>', 0.6, pop=1)),
]

CAPTION = ("ភ្ញៀវឆាតច្រើនពេក? AI ឆ្លើយ ២៤/៧ 🤖🛒\nMessenger → KHQR → បុគ្គលិក Confirm ក្នុង Telegram · Make/n8n + Google Sheet · AI ជួយ មនុស្សសម្រេចរឿងលុយ\nSave ទុកដើម្បីបង្កើតតាម 📌\n"
           "ហាងរបស់អ្នក លក់អ្វី? 👇\n#AIAgent #AISales #Make #n8n #Messenger #KHQR #Telegram #AIសម្រាប់ការងារ #TikTokខ្មែរ")

def spec():
    sp = {"topic": TOPIC, "voice": "km-KH-PisethNeural", "scenes": [dict(s) for s in SCENES]}
    for s in sp["scenes"]: s["anim"] = 3.0
    sp = R.apply_house_rules(sp)
    sp["scenes"][0]["cap"] = ["សួស្តីបងប្អូនទាំងអស់គ្នា! 👋", "ស្វាគមន៍មកកាន់ Channel របស់ខ្ញុំ", "វីដេអូនេះ៖ *AI Sales Agent*", "ជួយហាងលក់តាម *Messenger*"] + sp["scenes"][0]["cap"]
    return sp

async def frames(sp, times, out_dir):
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--allow-file-access-from-files"])
        pg = await b.new_page(viewport={"width": 1080, "height": 1920})
        await pg.goto("file://" + os.path.join(HERE, "engine.html")); await pg.evaluate("document.fonts.ready")
        total = await pg.evaluate("s => setup(s)", sp); await pg.evaluate("document.fonts.ready")
        if times is None: times = [i / R.FPS for i in range(int(total * R.FPS))]
        for i, t in enumerate(times):
            await pg.evaluate(f"draw({t})"); await pg.screenshot(path=os.path.join(out_dir, f"f{i:05d}.jpg"), type="jpeg", quality=88)
        await b.close(); return total

def main():
    sp = spec()
    R.anim_floor = lambda s: s.get("anim", 3.0)
    if sys.argv[1] == "--peek":
        out = sys.argv[2]; os.makedirs(out, exist_ok=True)
        for s in sp["scenes"]: s["dur"] = s["talk"] = 8.0
        times = [8.0 * k + 7.6 for k in range(len(sp["scenes"]))]
        asyncio.run(frames(sp, times, out))
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", os.path.join(out, "f%05d.jpg"), "-vf", "scale=360:-1,tile=5x2", "-frames:v", "1", os.path.join(out, "sheet.jpg")], check=True)
        return
    out_mp4, seed = sys.argv[1], int(sys.argv[2]) if len(sys.argv) > 2 else 0
    tmp = tempfile.mkdtemp()
    clips = R.synth_voices(sp, tmp)
    json.dump(sp, open(os.path.splitext(out_mp4)[0] + "_spec.json", "w"), ensure_ascii=False, indent=1)
    total = asyncio.run(frames(sp, None, tmp))
    from music import make_music
    make_music(os.path.join(tmp, "music.wav"), total, seed=seed)
    R.mix_audio(clips, os.path.join(tmp, "music.wav"), total, os.path.join(tmp, "m.wav"))
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-framerate", str(R.FPS), "-i", os.path.join(tmp, "f%05d.jpg"), "-i", os.path.join(tmp, "m.wav"),
                    "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p", "-r", str(R.FPS),
                    "-c:a", "aac", "-b:a", "128k", "-shortest", "-movflags", "+faststart", out_mp4], check=True)
    shutil.rmtree(tmp); print(out_mp4, f"{total:.1f}s")

if __name__ == "__main__":
    main()
