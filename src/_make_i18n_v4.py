# -*- coding: utf-8 -*-
"""把 v4 原型改造成五语言可切换版本。"""
import json
import re
import time
import urllib.parse
import urllib.request
from pathlib import Path

BASE = Path(__file__).resolve().parent.parent  # 仓库根目录；需自行放入原始数据后使用
SRC = BASE / "双引擎辨证原型_v4.html"
OUT = BASE / "双引擎辨证原型_v4_i18n.html"

html = SRC.read_text(encoding="utf-8")

m = re.search(r"const SIX = (\{.*?\});\n", html)
SIX = json.loads(m.group(1))
OPT_STRINGS = list(dict.fromkeys(x for v in SIX["qOptions"].values() for x in v))

UI_ZH = [
    "经方辩症 · 双引擎辨证原型", "经方辩症 · 双引擎辨证", "口语辨证", "十二问辨证", "四诊引导", "使用引导",
    "学习研究用途", "把不舒服的地方，像跟大夫说话一样讲出来……", "发送",
    "十二问模式：请用上方选项作答，也可直接描述主诉", "辨 证 面 板", "全 量 数 据 库",
    "尚未开始问诊。", "方剂", "医案", "官方", "本草", "穴位", "治法", "药典", "古籍",
    "官方名方", "治法组方", "中国药典", "中医古籍", "搜方名、药味、病名、主诉……",
    "搜方名、药味、出处……", "搜主诉、病名、处方……", "搜官方方名、典籍、组成……",
    "搜药名、功效、性味……", "搜穴位、编号、定位……", "搜治法、药味……",
    "搜中成药名、问答……", "搜书名……",
    "本原型仅供中医学习与研究，不构成医疗建议。方剂含附子、乌头等有毒药材，须执业医师处方。医案数据来自开源社区，仅供对照学习。",
    "追问确认中", "已收网", "参考方：", "十二问采集", "已答：", "无", "必选", "参考",
    "方药", "首", "例", "医", "我",
    "欢迎使用经方辩症", "这是一款中医学习研究工具：像跟大夫聊天一样描述不适，系统按经典方证给出参考思路。真正用药请找执业医师。",
    "选择语言", "右上角可随时切换语言。方名、药名与症状指针保留中文原文，旁边附拼音与当前语言释义；医案与条文保留中文全文。",
    "口语辨证", "像跟大夫说话一样讲不舒服的地方；系统会追问、复述确认，再给出方证方向。",
    "十二问辨证", "按经典十二问逐项作答，答完自动收网，列出参考方与相似医案。",
    "四诊引导", "查看望、闻、问、切的规范部位与可模仿动作动画，学会自查与他查。",
    "全量数据库", "右侧可检索方剂、医案、官方名方、本草、穴位、治法、药典与古籍八库。",
    "下一步", "上一步", "开始使用", "跳过", "关闭",
    "望诊 · 看神色形态", "闻诊 · 听声嗅气", "问诊 · 一问一答", "切诊 · 脉诊与按诊",
    "选自然光，正坐面对使用者。", "先观神：目光、反应、精神状态。", "再观色：面色青赤黄白黑与光泽。",
    "最后看舌：伸舌自然，查舌质与舌苔。", "听语声高低强弱、呼吸快慢。", "听咳嗽、呃逆、肠鸣等异常声音。",
    "留意口气与分泌物气味，保持距离与礼貌。", "围绕主诉展开，先问起病与经过。",
    "按寒热、汗、渴、二便、饮食、睡眠逐项确认。", "复述要点请对方确认，不诱导作答。",
    "腕后高骨（桡骨茎突）内侧为「关」。", "关前为寸，关后为尺，三指齐平同按。",
    "轻取（浮）、中取、重按（沉）三种指力。", "单部按脉不少于一分钟，静息十分钟后测为宜。",
    "寸", "关", "尺", "高骨",
    "四诊引导用于学习与自查参考，异常体征请及时就医。", "四诊引导 · 望闻问切",
    "来，哪里不舒服？从头慢慢说——怎么开始的，什么地方难受。",
    "你也可以点下面这几句，看看大夫是怎么问的。",
    "我们把规矩立在前头：中医问诊讲「一问一答」，我按十二问一项项问，你照实答。",
    "咱们照规矩来，我先问你寒热——手脚是温的，还是发热、发凉？一项一项答，答完我给你掰扯清楚。",
    "你先讲了我记着，不过咱们还是按规矩来——我从第一问开始，你照选项答更准。",
    "我听明白了。", "嗯……你讲的这个，我一时还没听出是哪个方向。",
    "你再想想，最难受的是哪儿？怕冷还是怕热？出不出汗？头身疼不疼？或者点上面「十二问辨证」，我按顺序问你。",
    "听你说的，像 ", " 这个方向。不过我先不下结论——问诊要一问一答才准。",
    "我再问你——", "，你有这个情况吗？", "有", "没有", "说不准",
    "好，我问到这就够了。", " — 你这个证，关键在「", "」。", "治法是：", "方用", "等",
    "右边列了组成、剂量与原文依据，你自己对一对。",
    "记住：这只是学习参考。真要吃药，找执业医师当面看过再说。",
    "选一个最贴切的（可跳过）", "不清楚 / 跳过", "不清楚",
    "记下了。你这个证，我心里大概有数了，咱们接着往下问。",
    "嗯，记下了。还有几处要再问问，你接着说。",
    "你现在手脚是温的、还是发热或发凉？", "脉象若不清楚可跳过，把脉是辅助。",
    "口干吗？想喝冷水还是热水？", "出汗情况怎样，什么时候出汗？",
    "哪里痛、什么性质的痛？", "大便成形、干结还是腹泻？", "小便颜色与次数？",
    "胃口如何，有没有恶心呕吐？", "睡眠怎么样，几点醒来？", "精神状态如何？",
    "女问月经，男问性功能；可跳过。", "若恶心呕吐，吐的是什么样？",
    "请选择最接近的一项。",
    "嗯，照你答的这些，我一时还想不出哪张方子能对得上。",
    "这证要么不在经方的路上，要么是我还没问到点子上。你可以换个说法，再把最难受的地方讲给我听。",
    "好，问到这儿，我心里清楚了。你这个证，是 ", " 这一路。", "我再叮嘱你一句：",
    "右边的方子组成、剂量，还有几个类似的病案，我都给你摆出来了，自己对一对。真要吃药，找执业医师当面看过再说。",
    "我感冒了，身上有点发烧，一直微微出汗，风一吹就特别怕冷",
    "我脖子后面和整个后背僵硬得不得了，转头都困难",
    "我拉肚子之后胸口闷得像压了大石头，脉搏又快又急",
    "我晚上睡不着，手脚心发热，口干但不想多喝",
    "权威出处：", "国家中医药管理局", "古代经典名方目录", "出处：", "组成（原文）：",
    "制法用法：", "组成剂量：", "煎服：", "禁忌：", "说明：",
    "本方仅收录方名，组成剂量请以经典原文与执业医师处方为准。", "鉴别：", "辨证指针：",
    "原文：", "相似医案", "来自开源医案库，仅供对照学习", "未标注诊断", "【处方】",
    "主诉：", "问诊：", "脉：", "舌：", "处方：", "功效：", "本草典开放数据 · 中英对照",
    "定位：", "主治：", "本草典开放数据", "组方药味：",
    "治法–处方数据集 · 药味组合参考，非固定方剂", "药典问答", "问：", "《中国药典》一部",
    "组成：", "本地全文：", "中医古籍文本集 · 约", " KB。原文文件在本地目录，可另行检索。",
    "成药", "未标注", "输入关键词检索全部", " 条", "输入关键词检索「",
    "没找到相关的，换个词试试。", "显示", " 条 · 共", " 条可检索", "官方经典名方",
    "口语画像 · 匹配", "方药库 ·", "太阳经", "阳明经", "少阳经", "太阴经", "少阴经", "厥阴经",
    "太阳", "阳明", "少阳", "太阴", "少阴", "厥阴",
    "寒热", "脉象", "渴饮", "汗出", "疼痛不适", "大便", "小便", "胃口", "睡眠", "精神",
    "月经/性功能", "呕吐",
    "机器辅助翻译，病情与方药原文以中文为准。",
]
UI_ZH = list(dict.fromkeys(UI_ZH))

EN = {
    "经方辩症 · 双引擎辨证原型": "Jing Fang Diagnosis · Dual-Engine Prototype",
    "经方辩症 · 双引擎辨证": "Jing Fang Diagnosis",
    "口语辨证": "Oral consultation", "十二问辨证": "Twelve-question consultation",
    "学习研究用途": "For study and research",
    "把不舒服的地方，像跟大夫说话一样讲出来……": "Tell me what feels wrong, just as you would tell a doctor…",
    "发送": "Send", "十二问模式：请用上方选项作答，也可直接描述主诉": "Twelve-question mode: answer with the options above, or describe your complaint",
    "辨 证 面 板": "SYNDROME PANEL", "全 量 数 据 库": "FULL DATABASE",
    "尚未开始问诊。": "No consultation yet.",
    "方剂": "Formulas", "医案": "Cases", "官方": "Official", "本草": "Materia medica",
    "穴位": "Acupoints", "治法": "Treatment", "药典": "Pharmacopoeia", "古籍": "Classics",
    "官方名方": "Official formulas", "治法组方": "Treatment combinations",
    "中国药典": "Chinese Pharmacopoeia", "中医古籍": "TCM classics",
    "搜方名、药味、病名、主诉……": "Search formula, herb, disease, complaint…",
    "搜方名、药味、出处……": "Search formula, herb, source…",
    "搜主诉、病名、处方……": "Search complaint, diagnosis, prescription…",
    "搜官方方名、典籍、组成……": "Search official formula, classic, composition…",
    "搜药名、功效、性味……": "Search herb, action, nature and flavor…",
    "搜穴位、编号、定位……": "Search acupoint, code, location…",
    "搜治法、药味……": "Search treatment, herbs…",
    "搜中成药名、问答……": "Search patent medicine, Q&A…", "搜书名……": "Search book title…",
    "本原型仅供中医学习与研究，不构成医疗建议。方剂含附子、乌头等有毒药材，须执业医师处方。医案数据来自开源社区，仅供对照学习。": "For TCM study and research only; not medical advice. Some formulas contain toxic herbs such as aconite and must be prescribed by a licensed practitioner. Case data comes from open-source communities for comparison only.",
    "追问确认中": "Confirming", "已收网": "Conclusion", "参考方：": "Reference formula:",
    "十二问采集": "Twelve questions", "已答：": "Answered:", "无": "none",
    "必选": "required", "参考": "reference", "方药": "formulas", "首": "", "例": "cases",
    "医": "Dr", "我": "Me",
    "四诊引导": "Four Exams Guide", "使用引导": "Quick guide",
    "欢迎使用经方辩症": "Welcome to Jing Fang Diagnosis",
    "这是一款中医学习研究工具：像跟大夫聊天一样描述不适，系统按经典方证给出参考思路。真正用药请找执业医师。": "A TCM study tool: describe what feels wrong as if talking to a doctor, and it suggests classical formula patterns as reference. Always consult a licensed practitioner before taking any medicine.",
    "选择语言": "Choose language",
    "右上角可随时切换语言。方名、药名与症状指针保留中文原文，旁边附拼音与当前语言释义；医案与条文保留中文全文。": "Switch languages anytime from the top right. Formula names, herb names and pattern indicators keep the Chinese original, with pinyin and a gloss in your language beside them; case records and classic texts stay in Chinese.",
    "口语辨证": "Oral consultation",
    "像跟大夫说话一样讲不舒服的地方；系统会追问、复述确认，再给出方证方向。": "Describe your complaints as if talking to a doctor; the system asks follow-ups, confirms by restating, then suggests a formula-pattern direction.",
    "十二问辨证": "Twelve-question consultation",
    "按经典十二问逐项作答，答完自动收网，列出参考方与相似医案。": "Answer the classical twelve questions one by one; when done it concludes automatically with reference formulas and similar cases.",
    "四诊引导": "Four Exams Guide",
    "查看望、闻、问、切的规范部位与可模仿动作动画，学会自查与他查。": "Animated guides for the four exams — Inspection, Listening, Inquiry and Palpation — showing exact body locations and standard actions you can imitate.",
    "全量数据库": "Full database",
    "右侧可检索方剂、医案、官方名方、本草、穴位、治法、药典与古籍八库。": "Search eight databases on the right: formulas, cases, official formulas, materia medica, acupoints, treatments, pharmacopoeia and classics.",
    "下一步": "Next", "上一步": "Back", "开始使用": "Get started", "跳过": "Skip", "关闭": "Close",
    "望诊 · 看神色形态": "Inspection · Spirit, color, form",
    "闻诊 · 听声嗅气": "Listening · Voice and smell",
    "问诊 · 一问一答": "Inquiry · One question, one answer",
    "切诊 · 脉诊与按诊": "Palpation · Pulse-taking",
    "选自然光，正坐面对使用者。": "Use natural light; sit facing the person.",
    "先观神：目光、反应、精神状态。": "First observe spirit: eyes, responsiveness, energy.",
    "再观色：面色青赤黄白黑与光泽。": "Then color: blue, red, yellow, pale or dark complexion, and its luster.",
    "最后看舌：伸舌自然，查舌质与舌苔。": "Last, the tongue: extend naturally; check body and coating.",
    "听语声高低强弱、呼吸快慢。": "Listen to voice volume, strength, and breathing pace.",
    "听咳嗽、呃逆、肠鸣等异常声音。": "Listen for cough, hiccups, bowel sounds and other abnormal noises.",
    "留意口气与分泌物气味，保持距离与礼貌。": "Notice breath and discharge odors; keep respectful distance.",
    "围绕主诉展开，先问起病与经过。": "Start from the chief complaint: onset and course first.",
    "按寒热、汗、渴、二便、饮食、睡眠逐项确认。": "Confirm item by item: temperature, sweat, thirst, stool and urine, appetite, sleep.",
    "复述要点请对方确认，不诱导作答。": "Restate key points for confirmation; never lead the answers.",
    "腕后高骨（桡骨茎突）内侧为「关」。": "The 'Guan' position is just inside the styloid process of the radius (the bony bump behind the wrist).",
    "关前为寸，关后为尺，三指齐平同按。": "Cun is toward the hand, Chi toward the elbow; three fingers level, pressing together.",
    "轻取（浮）、中取、重按（沉）三种指力。": "Use three pressures: light (floating), medium, heavy (deep).",
    "单部按脉不少于一分钟，静息十分钟后测为宜。": "Hold each position at least one minute; rest ten minutes before measuring.",
    "寸": "Cun", "关": "Guan", "尺": "Chi", "高骨": "bony landmark",
    "四诊引导用于学习与自查参考，异常体征请及时就医。": "The Four Exams guide is for study and self-check reference; seek medical care for any abnormal signs.",
    "四诊引导 · 望闻问切": "Four Exams · Inspection, Listening, Inquiry, Palpation",
    "来，哪里不舒服？从头慢慢说——怎么开始的，什么地方难受。": "Tell me, where does it hurt? Start from the beginning — how did it begin, and what feels uncomfortable?",
    "你也可以点下面这几句，看看大夫是怎么问的。": "You can also tap the examples below to see how the doctor asks.",
    "我们把规矩立在前头：中医问诊讲「一问一答」，我按十二问一项项问，你照实答。": "Let's set the rule first: Chinese medicine consultation goes one question at a time. I'll ask the twelve questions in order; answer as accurately as you can.",
    "咱们照规矩来，我先问你寒热——手脚是温的，还是发热、发凉？一项一项答，答完我给你掰扯清楚。": "Let's follow the rule. First, temperature — are your hands and feet warm, hot, or cold? Answer one by one; when we're done I'll explain clearly.",
    "你先讲了我记着，不过咱们还是按规矩来——我从第一问开始，你照选项答更准。": "I've noted what you said, but let's still follow the rule — I'll start with the first question, and choosing an option will be more accurate.",
    "我听明白了。": "I understand.", "嗯……你讲的这个，我一时还没听出是哪个方向。": "Hmm... I can't yet tell which direction this points to.",
    "你再想想，最难受的是哪儿？怕冷还是怕热？出不出汗？头身疼不疼？或者点上面「十二问辨证」，我按顺序问你。": "Think again: where does it hurt most? Cold or hot? Sweating or not? Any head or body pain? Or tap 'Twelve-question consultation' above and I'll ask in order.",
    "听你说的，像 ": "From what you say, it sounds like ",
    " 这个方向。不过我先不下结论——问诊要一问一答才准。": " — but I won't conclude yet. Consultation needs one question at a time to be accurate.",
    "我再问你——": "Let me ask you again — ", "，你有这个情况吗？": " — do you have this?",
    "有": "Yes", "没有": "No", "说不准": "Not sure",
    "好，我问到这就够了。": "All right, that's enough.",
    " — 你这个证，关键在「": " — the key to this pattern is '", "」。": "'.",
    "治法是：": "Treatment principle: ", "方用": "The formula is ", "等": ", etc.",
    "右边列了组成、剂量与原文依据，你自己对一对。": "The composition, dosage and source text are listed on the right — check them against this.",
    "记住：这只是学习参考。真要吃药，找执业医师当面看过再说。": "Remember: this is for study only. If you plan to take medicine, see a licensed practitioner in person first.",
    "选一个最贴切的（可跳过）": "Choose the closest match (can skip)",
    "不清楚 / 跳过": "Unclear / skip", "不清楚": "Unclear",
    "记下了。你这个证，我心里大概有数了，咱们接着往下问。": "Noted. I have a rough idea now; let's continue.",
    "嗯，记下了。还有几处要再问问，你接着说。": "Mm, noted. A few more things to check; go on.",
    "你现在手脚是温的、还是发热或发凉？": "Are your hands and feet warm, hot, or cold?",
    "脉象若不清楚可跳过，把脉是辅助。": "If the pulse is unclear, skip it; pulse taking is only supportive.",
    "口干吗？想喝冷水还是热水？": "Are you thirsty? Do you want cold or warm water?",
    "出汗情况怎样，什么时候出汗？": "How do you sweat, and when?",
    "哪里痛、什么性质的痛？": "Where does it hurt, and what kind of pain?",
    "大便成形、干结还是腹泻？": "Are bowel movements formed, dry, or loose?",
    "小便颜色与次数？": "What is the urine color and frequency?",
    "胃口如何，有没有恶心呕吐？": "How is your appetite? Any nausea or vomiting?",
    "睡眠怎么样，几点醒来？": "How is your sleep? Do you wake at a specific time?",
    "精神状态如何？": "How is your energy and mental state?",
    "女问月经，男问性功能；可跳过。": "For women, menstrual cycle; for men, sexual function. You may skip.",
    "若恶心呕吐，吐的是什么样？": "If vomiting, what does the vomit look like?",
    "请选择最接近的一项。": "Please choose the closest option.",
    "嗯，照你答的这些，我一时还想不出哪张方子能对得上。": "Hmm, from these answers I can't yet match a formula.",
    "这证要么不在经方的路上，要么是我还没问到点子上。你可以换个说法，再把最难受的地方讲给我听。": "Either this pattern is outside the classical-formula framework, or I haven't asked the right question yet. Try rephrasing and tell me again what hurts most.",
    "好，问到这儿，我心里清楚了。你这个证，是 ": "All right, I'm clear now. This pattern is ",
    " 这一路。": " — this type.", "我再叮嘱你一句：": "One more caution: ",
    "右边的方子组成、剂量，还有几个类似的病案，我都给你摆出来了，自己对一对。真要吃药，找执业医师当面看过再说。": "I've laid out the formula composition, dosage and a few similar cases on the right. Check them yourself. If you plan to take medicine, see a licensed practitioner first.",
    "我感冒了，身上有点发烧，一直微微出汗，风一吹就特别怕冷": "I have a cold with a slight fever and constant mild sweating; I feel very sensitive to wind and cold.",
    "我脖子后面和整个后背僵硬得不得了，转头都困难": "The back of my neck and my whole upper back are extremely stiff; I can hardly turn my head.",
    "我拉肚子之后胸口闷得像压了大石头，脉搏又快又急": "After diarrhea my chest feels pressed by a heavy stone, and my pulse is fast and hurried.",
    "我晚上睡不着，手脚心发热，口干但不想多喝": "I can't sleep at night; my palms and soles are hot, my mouth is dry but I don't want to drink much.",
    "权威出处：": "Authoritative source: ", "国家中医药管理局": "National Administration of Traditional Chinese Medicine",
    "古代经典名方目录": "Catalogue of Ancient Classical Formulas", "出处：": "Source: ",
    "组成（原文）：": "Composition (original text): ", "制法用法：": "Preparation and use: ",
    "组成剂量：": "Composition and dosage: ", "煎服：": "Decoction and administration: ",
    "禁忌：": "Contraindications: ", "说明：": "Note: ",
    "本方仅收录方名，组成剂量请以经典原文与执业医师处方为准。": "Only the formula name is recorded here; refer to the original classic and a licensed prescription for composition and dosage.",
    "鉴别：": "Differentiation: ", "辨证指针：": "Pattern indicators: ", "原文：": "Original text: ",
    "相似医案": "Similar cases", "来自开源医案库，仅供对照学习": "From open-source case collections; for comparison only",
    "未标注诊断": "No diagnosis labeled", "【处方】": "[Prescription]", "主诉：": "Chief complaint: ",
    "问诊：": "Inquiry: ", "脉：": "Pulse: ", "舌：": "Tongue: ", "处方：": "Prescription: ",
    "功效：": "Actions: ", "本草典开放数据 · 中英对照": "Materia medica open data · bilingual",
    "定位：": "Location: ", "主治：": "Indications: ", "本草典开放数据": "Materia medica open data",
    "组方药味：": "Herbs in combination: ",
    "治法–处方数据集 · 药味组合参考，非固定方剂": "Treatment–prescription dataset · herb combination reference, not a fixed formula",
    "药典问答": "Pharmacopoeia Q&A", "问：": "Q: ", "《中国药典》一部": "Chinese Pharmacopoeia, Part I",
    "组成：": "Composition: ", "本地全文：": "Local full text: ", "中医古籍文本集 · 约": "TCM classics text collection · about ",
    " KB。原文文件在本地目录，可另行检索。": " KB. The original file is in the local directory and can be searched separately.",
    "成药": "Patent medicine", "未标注": "Unlabeled", "输入关键词检索全部": "Enter keywords to search all ",
    " 条": " entries", "输入关键词检索「": "Enter keywords to search '",
    "没找到相关的，换个词试试。": "Nothing found. Try different keywords.",
    "显示": "Showing", " 条 · 共": " entries · ", " 条可检索": " entries searchable",
    "官方经典名方": "Official classical formulas", "口语画像 · 匹配": "Oral profile · match ",
    "方药库 ·": "Formula library · ", "太阳经": "Taiyang meridian", "阳明经": "Yangming meridian",
    "少阳经": "Shaoyang meridian", "太阴经": "Taiyin meridian", "少阴经": "Shaoyin meridian",
    "厥阴经": "Jueyin meridian", "太阳": "Taiyang", "阳明": "Yangming", "少阳": "Shaoyang",
    "太阴": "Taiyin", "少阴": "Shaoyin", "厥阴": "Jueyin", "寒热": "Temperature", "脉象": "Pulse",
    "渴饮": "Thirst", "汗出": "Sweating", "疼痛不适": "Pain", "大便": "Bowel", "小便": "Urine",
    "胃口": "Appetite", "睡眠": "Sleep", "精神": "Energy", "月经/性功能": "Menstruation / sexual function",
    "呕吐": "Vomiting", "机器辅助翻译，病情与方药原文以中文为准。": "Machine-assisted translation; the original Chinese text remains authoritative for clinical content.",
}

from _i18n_manual import OPT_EN, OPT_ES, OPT_DE, OPT_FR, UI_ES, UI_DE, UI_FR

# 旧称谓 -> 新称谓（全局改名：经方辩症）
RENAME_KEYS = {"倪师经方 · 双引擎辨证原型": "经方辩症 · 双引擎辨证原型",
               "倪师经方 · 双引擎辨证": "经方辩症 · 双引擎辨证"}
RENAME_VALS = {"Ni's Classical Formulas · Dual-Engine Prototype": "Jing Fang Diagnosis · Dual-Engine Prototype",
               "Ni's Classical Formulas": "Jing Fang Diagnosis"}

# 四诊引导与使用导览的西/德/法人工翻译
NEWLANG = {
    "经方辩症 · 双引擎辨证原型": ("Diagnóstico Jing Fang · Prototipo de doble motor", "Jing-Fang-Diagnostik · Zwei-Motor-Prototyp", "Diagnostic Jing Fang · Prototype à double moteur"),
    "经方辩症 · 双引擎辨证": ("Diagnóstico Jing Fang", "Jing-Fang-Diagnostik", "Diagnostic Jing Fang"),
    "四诊引导": ("Guía de las cuatro exploraciones", "Vier-Diagnostiken-Führung", "Guide des quatre examens"),
    "使用引导": ("Guía rápida", "Kurzanleitung", "Guide rapide"),
    "欢迎使用经方辩症": ("Bienvenido a Diagnóstico Jing Fang", "Willkommen bei Jing-Fang-Diagnostik", "Bienvenue dans Diagnostic Jing Fang"),
    "这是一款中医学习研究工具：像跟大夫聊天一样描述不适，系统按经典方证给出参考思路。真正用药请找执业医师。": ("Herramienta de estudio de la medicina china: describa sus molestias como si hablara con un médico y el sistema dará referencias según los síndromes clásicos. Para tomar medicación consulte a un profesional.", "Ein Lernwerkzeug der chinesischen Medizin: Beschreiben Sie Ihre Beschwerden wie mit einem Arzt; das System gibt Referenzen nach klassischen Syndromen. Nehmen Sie Arznei nur nach ärztlicher Verordnung.", "Outil d'étude de la médecine chinoise : décrivez vos gênes comme avec un médecin ; le système donne des références selon les syndromes classiques. Consultez toujours un praticien avant tout médicament."),
    "选择语言": ("Elegir idioma", "Sprache wählen", "Choisir la langue"),
    "右上角可随时切换语言。方名、药名与症状指针保留中文原文，旁边附拼音与当前语言释义；医案与条文保留中文全文。": ("Cambie de idioma arriba a la derecha. Nombres de fórmulas, hierbas e indicadores conservan el original chino con pinyin y glosa en su idioma; los casos y textos clásicos se mantienen en chino.", "Sprachwechsel jederzeit oben rechts. Namen von Formeln, Kräutern und Indikatoren bleiben im chinesischen Original mit Pinyin und Glosse; Fallberichte und Klassikertexte bleiben chinesisch.", "Changez de langue en haut à droite. Noms de formules, plantes et indicateurs conservent l'original chinois avec pinyin et glose ; les cas et textes classiques restent en chinois."),
    "像跟大夫说话一样讲不舒服的地方；系统会追问、复述确认，再给出方证方向。": ("Describa sus molestias como con un médico; el sistema pregunta, repite para confirmar y orienta hacia un síndrome.", "Beschreiben Sie Ihre Beschwerden wie mit einem Arzt; das System fragt nach, wiederholt zur Bestätigung und gibt eine Richtung an.", "Décrivez vos gênes comme avec un médecin ; le système pose des questions, reformule pour confirmer puis oriente vers un syndrome."),
    "按经典十二问逐项作答，答完自动收网，列出参考方与相似医案。": ("Responda las doce preguntas clásicas una a una; al terminar se concluye con fórmulas de referencia y casos similares.", "Beantworten Sie die zwölf klassischen Fragen einzeln; am Ende folgen Referenzformeln und ähnliche Fälle.", "Répondez aux douze questions classiques une à une ; à la fin, formules de référence et cas similaires."),
    "查看望、闻、问、切的规范部位与可模仿动作动画，学会自查与他查。": ("Vea animaciones de inspección, escucha, interrogatorio y palpación: posiciones y movimientos imitables.", "Sehen Sie Animationen von Inspektion, Hören, Befragung und Palpation: Stellen und nachahmbare Bewegungen.", "Voyez des animations d'inspection, écoute, interrogatoire et palpation : zones et gestes imitables."),
    "右侧可检索方剂、医案、官方名方、本草、穴位、治法、药典与古籍八库。": ("Busque en ocho bases: fórmulas, casos, fórmulas oficiales, materia médica, puntos, tratamientos, farmacopea y clásicos.", "Durchsuchen Sie acht Datenbanken: Formeln, Fälle, offizielle Formeln, Materia medica, Punkte, Behandlungen, Pharmakopöe und Klassiker.", "Cherchez dans huit bases : formules, cas, formules officielles, matière médicale, points, traitements, pharmacopée et classiques."),
    "下一步": ("Siguiente", "Weiter", "Suivant"), "上一步": ("Anterior", "Zurück", "Précédent"),
    "开始使用": ("Comenzar", "Los geht's", "Commencer"), "跳过": ("Omitir", "Überspringen", "Passer"),
    "关闭": ("Cerrar", "Schließen", "Fermer"),
    "望诊 · 看神色形态": ("Inspección · espíritu, color y forma", "Inspektion · Geist, Farbe, Gestalt", "Inspection · esprit, couleur, forme"),
    "闻诊 · 听声嗅气": ("Escucha y olfato · voz y olores", "Hören und Riechen · Stimme und Geruch", "Écoute et odorat · voix et odeurs"),
    "问诊 · 一问一答": ("Interrogatorio · una pregunta, una respuesta", "Befragung · eine Frage, eine Antwort", "Interrogatoire · une question, une réponse"),
    "切诊 · 脉诊与按诊": ("Palpación · toma del pulso", "Palpation · Puls tasten", "Palpation · prise du pouls"),
    "选自然光，正坐面对使用者。": ("Use luz natural; siéntese frente a la persona.", "Nutzen Sie Tageslicht; sitzen Sie dem Gegenüber.", "Utilisez la lumière naturelle ; asseyez-vous face à la personne."),
    "先观神：目光、反应、精神状态。": ("Primero el espíritu: mirada, reacción y energía.", "Zuerst der Geist: Blick, Reaktion, Energie.", "D'abord l'esprit : regard, réactions, énergie."),
    "再观色：面色青赤黄白黑与光泽。": ("Luego el color: verdoso, rojo, amarillo, pálido u oscuro, y su brillo.", "Dann die Farbe: bläulich, rot, gelb, blass oder dunkel, und ihr Glanz.", "Puis la couleur : verdâtre, rouge, jaune, pâle ou sombre, et son éclat."),
    "最后看舌：伸舌自然，查舌质与舌苔。": ("Al final la lengua: sáquela con naturalidad; revise cuerpo y saburra.", "Zuletzt die Zunge: natürlich herausstrecken; Körper und Belag prüfen.", "Enfin la langue : sortez-la naturellement ; corps et enduit."),
    "听语声高低强弱、呼吸快慢。": ("Escuche el volumen de la voz y el ritmo respiratorio.", "Achten Sie auf Lautstärke und Atemrhythmus.", "Écoutez le volume de la voix et le rythme respiratoire."),
    "听咳嗽、呃逆、肠鸣等异常声音。": ("Escuche tos, hipo, ruidos intestinales y otros sonidos anormales.", "Achten Sie auf Husten, Schluckauf, Darmgeräusche.", "Écoutez toux, hoquet, bruits intestinaux et autres bruits anormaux."),
    "留意口气与分泌物气味，保持距离与礼貌。": ("Note el aliento y olores de secreciones, con distancia y respeto.", "Atem und Sekrete beachten; respektvollen Abstand wahren.", "Notez l'haleine et les odeurs, en gardant distance et respect."),
    "围绕主诉展开，先问起病与经过。": ("Parta del motivo principal: inicio y evolución.", "Beginnen Sie mit der Hauptsache: Beginn und Verlauf.", "Partez de la plainte principale : début et évolution."),
    "按寒热、汗、渴、二便、饮食、睡眠逐项确认。": ("Confirme frío/calor, sudor, sed, heces y orina, apetito y sueño.", "Bestätigen Sie Kälte/Hitze, Schweiß, Durst, Stuhl/Urin, Appetit, Schlaf.", "Confirmez froid/chaleur, sueur, soif, selles et urines, appétit, sommeil."),
    "复述要点请对方确认，不诱导作答。": ("Repita los puntos clave y pida confirmación sin inducir respuestas.", "Wiederholen Sie Kernpunkte zur Bestätigung ohne Suggestivfragen.", "Reformulez les points clés pour confirmation, sans questions orientées."),
    "腕后高骨（桡骨茎突）内侧为「关」。": ("«Guan» está justo dentro del apófisis estiloides del radio.", "\"Guan\" liegt direkt innen am Radius-Stilus (Knochenhöcker hinter dem Handgelenk).", "« Guan » est juste en dedans de l'apophysis styloïde du radius."),
    "关前为寸，关后为尺，三指齐平同按。": ("Cun hacia la mano, Chi hacia el codo; tres dedos al mismo nivel.", "Cun zur Hand, Chi zum Ellbogen; drei Finger flächig gemeinsam.", "Cun vers la main, Chi vers le coude ; trois doigts à plat ensemble."),
    "轻取（浮）、中取、重按（沉）三种指力。": ("Tres presiones: ligera (flotante), media y fuerte (profunda).", "Drei Drücke: leicht (oberflächlich), mittel, stark (tief).", "Trois pressions : légère (flottant), moyenne, forte (profond)."),
    "单部按脉不少于一分钟，静息十分钟后测为宜。": ("Palpe cada posición al menos un minuto; descanse diez minutos antes.", "Tasten Sie jede Position mindestens eine Minute; vorher zehn Minuten Ruhe.", "Palpez chaque position au moins une minute ; dix minutes de repos avant."),
    "寸": ("Cun", "Cun", "Cun"), "关": ("Guan", "Guan", "Guan"), "尺": ("Chi", "Chi", "Chi"),
    "高骨": ("hueso prominente", "Knochenhöcker", "os saillant"),
    "四诊引导用于学习与自查参考，异常体征请及时就医。": ("La guía de las cuatro exploraciones es de referencia; ante signos anómalos acuda al médico.", "Die Vier-Diagnostiken-Führung dient dem Lernen; bei auffälligen Zeichen zum Arzt.", "Le guide des quatre examens est une référence d'étude ; consultez un médecin devant tout signe anormal."),
    "四诊引导 · 望闻问切": ("Cuatro exploraciones ·望闻问切", "Vier Diagnostiken · Inspection, Hören, Fragen, Palpieren", "Quatre examens · inspection, écoute, question, palpation"),
}

I18N = {
    "zh": {},
    "en": dict(EN),
    "es": dict(UI_ES),
    "de": dict(UI_DE),
    "fr": dict(UI_FR),
}
# 全局改名与四诊/导览词条合并
def _rename(d):
    for old, new in RENAME_KEYS.items():
        if old in d:
            d[new] = d.pop(old)
    for old, new in RENAME_VALS.items():
        for k, v in list(d.items()):
            if v == old:
                d[k] = new
    d.pop("倪", None)

for _d in [I18N["en"], I18N["es"], I18N["de"], I18N["fr"]]:
    _rename(_d)
for lang in ["es", "de", "fr"]:
    idx = {"es": 0, "de": 1, "fr": 2}[lang]
    for k, v in NEWLANG.items():
        I18N[lang][k] = v[idx]
for lang in ["en", "es", "de", "fr"]:
    for k in UI_ZH:
        if k not in I18N[lang]:
            I18N[lang][k] = EN.get(k, k)
    I18N[lang]["医"] = {"en": "Dr", "es": "Méd.", "de": "Arzt", "fr": "Dr"}[lang]
    I18N[lang]["我"] = {"en": "Me", "es": "Yo", "de": "Ich", "fr": "Moi"}[lang]

OPT_SETS = {"en": OPT_EN, "es": OPT_ES, "de": OPT_DE, "fr": OPT_FR}
OPTS = {}
for lang, arr in OPT_SETS.items():
    assert len(arr) == len(OPT_STRINGS), (lang, len(arr), len(OPT_STRINGS))
    OPTS[lang] = {k: v for k, v in zip(OPT_STRINGS, arr)}
    for k, v in EN.items():
        if k in OPT_STRINGS:
            OPTS[lang][k] = v

for lang in ["en", "es", "de", "fr"]:
    blob = dict(I18N[lang])
    blob.update(OPTS[lang])
    I18N[lang] = blob
    for k, v in list(I18N[lang].items()):
        kk = k.strip()
        if kk != k:
            I18N[lang][kk] = v.strip()

# ---------- 静态 HTML 改造 ----------
html = html.replace("<html lang=\"zh-CN\">", "<html lang=\"zh-CN\">", 1)
html = html.replace(
    ".mode-switch button.on{background:var(--jade);color:#fff}",
    ".mode-switch button.on{background:var(--jade);color:#fff}\n"
    ".lang-switch{margin-left:4px}.lang-switch select{background:var(--paper2);border:1px solid var(--line);color:var(--ink2);font-family:inherit;font-size:11px;padding:5px 6px;border-radius:5px;outline:none}\n"
    "body.lang-en,body.lang-es,body.lang-de,body.lang-fr{font-family:system-ui,-apple-system,\"Segoe UI\",Roboto,sans-serif}\n"
    "body.lang-de .bubble{font-size:13px}\n"
    ".gloss{font-size:11px;font-style:italic;opacity:.72;font-weight:400;margin-left:3px;letter-spacing:.1px}\n"
    "#guidebtn{background:var(--paper2);border:1px solid var(--line);color:var(--ink2);font-family:inherit;font-size:12px;padding:5px 9px;border-radius:5px;cursor:pointer}\n"
    "#fourview{position:fixed;inset:0;z-index:60;background:var(--paper);overflow:auto;display:none}\n"
    "#fourview .fvwrap{max-width:1080px;margin:0 auto;padding:18px 20px 40px}\n"
    "#fourview .fvhead{display:flex;align-items:center;justify-content:space-between;gap:10px;flex-wrap:wrap}\n"
    "#fourview .fvgrid{display:grid;grid-template-columns:repeat(auto-fit,minmax(300px,1fr));gap:14px;margin-top:14px}\n"
    "#fourview .fvcard{background:var(--paper2);border:1px solid var(--line);border-radius:10px;padding:12px}\n"
    "#fourview .fvcard h4{margin:0 0 6px;font-size:14px}\n"
    "#fourview .fvcard ol{margin:6px 0 0 18px;padding:0;font-size:12px;color:var(--ink2);line-height:1.55}\n"
    "#fourview .fvnote{margin-top:12px;font-size:11px;color:var(--ink3,#888);text-align:center}\n"
    "#fourview svg{display:block;margin:0 auto}\n"
    "@keyframes fvscan{0%{transform:translateY(0)}50%{transform:translateY(34px)}100%{transform:translateY(0)}}\n"
    "@keyframes fvpulse{0%,100%{opacity:.25}50%{opacity:.9}}\n"
    "@keyframes fvwave{0%{opacity:.9;transform:scale(.7)}100%{opacity:0;transform:scale(1.6)}}\n"
    "@keyframes fvchat{0%,100%{transform:translateY(0)}50%{transform:translateY(-3px)}}\n"
    "@keyframes fvfinger{0%,100%{r:7;opacity:.5}50%{r:11;opacity:1}}\n"
    ".fv-scan{animation:fvscan 3.2s ease-in-out infinite}\n"
    ".fv-glow{animation:fvpulse 2.4s ease-in-out infinite}\n"
    ".fv-wave{animation:fvwave 1.8s ease-out infinite;transform-origin:center}\n"
    ".fv-chat{animation:fvchat 2.2s ease-in-out infinite}\n"
    ".fv-finger{animation:fvfinger 1.6s ease-in-out infinite}\n"
    "#onboard{position:fixed;inset:0;z-index:70;background:rgba(20,30,25,.55);display:none;align-items:center;justify-content:center}\n"
    "#onboard .obcard{background:var(--paper);border:1px solid var(--line);border-radius:12px;max-width:460px;width:92%;padding:20px 22px;box-shadow:0 12px 40px rgba(0,0,0,.25)}\n"
    "#onboard .obtitle{font-size:16px;font-weight:700;margin-bottom:8px}\n"
    "#onboard .obbody{font-size:13px;color:var(--ink2);line-height:1.6;min-height:64px}\n"
    "#onboard .obnav{display:flex;align-items:center;gap:8px;margin-top:14px}\n"
    "#onboard .obdots{display:flex;gap:5px;margin-right:auto}\n"
    "#onboard .obdots i{width:7px;height:7px;border-radius:50%;background:var(--line);display:block}\n"
    "#onboard .obdots i.on{background:var(--jade)}\n"
    "#onboard button{border:1px solid var(--line);background:var(--paper2);color:var(--ink2);font-family:inherit;font-size:12px;padding:6px 12px;border-radius:6px;cursor:pointer}\n"
    "#onboard button.primary{background:var(--jade);border-color:var(--jade);color:#fff}",
    1,
)
html = html.replace(
    '<h1>倪师经方 · 双引擎辨证</h1>\n  <div class="mode-switch"><button id="m-oral" class="on">口语辨证</button><button id="m-six">十二问辨证</button></div>',
    '<h1 data-i18n="经方辩症 · 双引擎辨证">经方辩症 · 双引擎辨证</h1>\n'
    '  <button id="guidebtn" aria-label="guide">?</button>\n'
    '  <div class="lang-switch"><select id="lang" aria-label="Language"><option value="zh">中文</option><option value="en">English</option><option value="es">Español</option><option value="de">Deutsch</option><option value="fr">Français</option></select></div>\n'
    '  <div class="mode-switch"><button id="m-oral" class="on" data-i18n="口语辨证">口语辨证</button><button id="m-six" data-i18n="十二问辨证">十二问辨证</button><button id="m-four" data-i18n="四诊引导">四诊引导</button></div>',
    1,
)
html = html.replace('<span class="tag">学习研究用途</span>', '<span class="tag" data-i18n="学习研究用途">学习研究用途</span>', 1)
html = html.replace('<textarea id="input" placeholder="把不舒服的地方，像跟大夫说话一样讲出来……"></textarea>',
                    '<textarea id="input" data-i18n-ph="把不舒服的地方，像跟大夫说话一样讲出来……" placeholder="把不舒服的地方，像跟大夫说话一样讲出来……"></textarea>', 1)
html = html.replace('<button id="send">发送</button>', '<button id="send" data-i18n="发送">发送</button>', 1)
html = html.replace('<h3>辨 证 面 板</h3>', '<h3 data-i18n="辨 证 面 板">辨 证 面 板</h3>', 1)
html = html.replace('<div id="status">尚未开始问诊。</div>', '<div id="status" data-i18n="尚未开始问诊。">尚未开始问诊。</div>', 1)
html = html.replace('<h3 style="margin-top:18px">全 量 数 据 库</h3>', '<h3 style="margin-top:18px" data-i18n="全 量 数 据 库">全 量 数 据 库</h3>', 1)
labels = [("form", "方剂"), ("case", "医案"), ("official", "官方"), ("herb", "本草"),
          ("acupoint", "穴位"), ("treat", "治法"), ("pharm", "药典"), ("book", "古籍")]
for key, label in labels:
    old = f'<button id="lib-{key}"' + (' class="on"' if key == "form" else '') + f'>{label} <span id="cnt-{key}">0</span></button>'
    new = f'<button id="lib-{key}"' + (' class="on"' if key == "form" else '') + f'><span data-i18n="{label}">{label}</span> <span class="cnt" id="cnt-{key}">0</span></button>'
    assert old in html, key
    html = html.replace(old, new, 1)
html = html.replace('.libtabs span{opacity:.75}', '.libtabs span.cnt{opacity:.75}', 1)
html = html.replace('<input id="libsearch" class="libsearch" placeholder="搜方名、药味、病名、主诉……" />',
                    '<input id="libsearch" class="libsearch" data-i18n-ph="搜方名、药味、病名、主诉……" placeholder="搜方名、药味、病名、主诉……" />', 1)
old_footer = '<footer>本原型仅供中医学习与研究，不构成医疗建议。方剂含附子、乌头等有毒药材，须执业医师处方。医案数据来自开源社区，仅供对照学习。</footer>'
new_footer = '<footer><span data-i18n="本原型仅供中医学习与研究，不构成医疗建议。方剂含附子、乌头等有毒药材，须执业医师处方。医案数据来自开源社区，仅供对照学习。">本原型仅供中医学习与研究，不构成医疗建议。方剂含附子、乌头等有毒药材，须执业医师处方。医案数据来自开源社区，仅供对照学习。</span> · <span data-i18n="机器辅助翻译，病情与方药原文以中文为准。">机器辅助翻译，病情与方药原文以中文为准。</span></footer>'
assert old_footer in html
html = html.replace(old_footer, new_footer, 1)

# ---------- 注入运行时 ----------
runtime = """
/* ---------- 多语言运行时 ---------- */
const LANGS=['zh','en','es','de','fr'];
let lang=localStorage.getItem('ni_lang')||'zh';
if(!LANGS.includes(lang))lang='zh';
const I18N=/*__I18N__*/;
const GLOSS=/*__GLOSS__*/;
function T(s){return (I18N[lang]&&I18N[lang][s])||s;}
function glossHTML(name){
  if(lang==='zh')return '';
  const g=GLOSS[name];if(!g)return '';
  const v=g[lang]||g.en;const parts=[];
  if(g.py)parts.push(g.py);
  if(v)parts.push(v);
  return parts.length?' <span class="gloss">'+esc(parts.join(' · '))+'</span>':'';
}
function localizeHTML(s){
  const d=document.createElement('div');d.innerHTML=String(s==null?'':s);
  const walk=n=>{
    if(n.nodeType===3){const k=n.nodeValue.trim();if(k)n.nodeValue=n.nodeValue.replace(k,T(k));}
    else Array.from(n.childNodes).forEach(walk);
  };
  Array.from(d.childNodes).forEach(walk);
  return d.innerHTML;
}
function applyStaticI18n(){
  document.documentElement.lang=lang==='zh'?'zh-CN':lang;
  document.body.className=lang==='zh'?'':'lang-'+lang;
  document.title=T('经方辩症 · 双引擎辨证原型');
  document.querySelectorAll('[data-i18n]').forEach(el=>{el.textContent=T(el.dataset.i18n);});
  document.querySelectorAll('[data-i18n-ph]').forEach(el=>{el.placeholder=T(el.dataset.i18nPh);});
}
"""
marker = "/* ---------- UI ---------- */"
assert marker in html
html = html.replace(marker, runtime + "\n" + marker, 1)
html = html.replace("const I18N=/*__I18N__*/;", "const I18N=" + json.dumps(I18N, ensure_ascii=False).replace("</", "<\\/") + ";", 1)
GLOSS_DATA = json.loads((BASE / "_gloss.json").read_text(encoding="utf-8"))
html = html.replace("const GLOSS=/*__GLOSS__*/;", "const GLOSS=" + json.dumps(GLOSS_DATA, ensure_ascii=False).replace("</", "<\\/") + ";", 1)

# 让所有生成的 HTML 走本地化
html = html.replace("a.textContent=who==='doc'?'倪':'我';", "a.textContent=who==='doc'?T('医'):T('我');", 1)
html = html.replace("b.innerHTML=text;", "b.innerHTML=localizeHTML(text);", 1)
html = html.replace("$('status').innerHTML=h;", "$('status').innerHTML=localizeHTML(h);", 1)
html = html.replace("  $('candidates').innerHTML=list.map", "  $('candidates').innerHTML=localizeHTML(list.map", 1)
html = html.replace("    '</div>').join('');\n  document.querySelectorAll('.cand')", "    '</div>').join(''));\n  document.querySelectorAll('.cand')", 1)
for old, new in [
    ("$('card').innerHTML=html;$('card').style.display='block';renderPanel();", "$('card').innerHTML=localizeHTML(html);$('card').style.display='block';renderPanel();"),
    ("$('card').innerHTML=formCard(name,r.meridian+'经 · 必选'+r._req+' 参考'+r._ref);", "$('card').innerHTML=localizeHTML(formCard(name,T(r.meridian)+'经 · '+T('必选')+r._req+' '+T('参考')+r._ref));"),
    ("  $('casebox').innerHTML=html;$('casebox').style.display='block';", "  $('casebox').innerHTML=localizeHTML(html);$('casebox').style.display='block';"),
    ("      box.innerHTML='<div class=\"libmore\" style=\"text-align:left;padding:4px 0 8px\">官方经典名方</div>'+", "      box.innerHTML=localizeHTML('<div class=\"libmore\" style=\"text-align:left;padding:4px 0 8px\">官方经典名方</div>'+"),
    ("        '<div class=\"libmore\">输入关键词检索全部 '+libRows(libTab).length+' 条</div>';", "        '<div class=\"libmore\">输入关键词检索全部 '+libRows(libTab).length+' 条</div>');"),
    ("      box.innerHTML='<div class=\"libmore\">输入关键词检索「'+LIB_LABEL[libTab]+'」'+libRows(libTab).length+' 条</div>';", "      box.innerHTML=localizeHTML('<div class=\"libmore\">输入关键词检索「'+LIB_LABEL[libTab]+'」'+libRows(libTab).length+' 条</div>');"),
    ("    if(!res.length){box.innerHTML='<div class=\"libmore\">没找到相关的，换个词试试。</div>';return;}", "    if(!res.length){box.innerHTML=localizeHTML('<div class=\"libmore\">没找到相关的，换个词试试。</div>');return;}"),
    ("    box.innerHTML=res.map((x,i)=>{const it=libItem(libTab,x);", "    box.innerHTML=localizeHTML(res.map((x,i)=>{const it=libItem(libTab,x);"),
    ("      '<div class=\"libmore\">显示 '+res.length+' 条 · 共 '+libRows(libTab).length+' 条可检索</div>';", "      '<div class=\"libmore\">显示 '+res.length+' 条 · 共 '+libRows(libTab).length+' 条可检索</div>');"),
    ("sub:'必选'+r._req+' · 参考'+r._ref+' · '+r.meridian", "sub:T('必选')+r._req+' · '+T('参考')+r._ref+' · '+T(r.meridian)"),
    ("map(k=>QLABEL[k]||k).join('、')", "map(k=>T(QLABEL[k]||k)).join('、')"),
]:
    assert old in html, old[:70]
    html = html.replace(old, new, 1)

# ---------- 释义注入：名称类中文原文旁附拼音与当前语言释义 ----------
GLOSS_EDITS = [
    # formCard 标题与组成药味
    ("let html='<h4>'+esc(name)+'</h4><div class=\"meta\">'+esc(subtitle||'')+'</div>';",
     "let html='<h4>'+esc(name)+glossHTML(name)+'</h4><div class=\"meta\">'+esc(subtitle||'')+'</div>';"),
    ("f.components.map(c=>esc(c.name+' '+(c.dosage||''))).join('、')",
     "f.components.map(c=>esc(c.name+' '+(c.dosage||''))+glossHTML(c.name)).join('、')"),
    # 检索列表条目
    ("case 'form': return {t:esc(x.name)+(x.official?'<em>官方</em>':'')",
     "case 'form': return {t:esc(x.name)+glossHTML(x.name)+(x.official?'<em>官方</em>':'')"),
    ("case 'official': return {t:esc(x.name)+'<em>'+esc(x.batch||'官方')+'</em>'",
     "case 'official': return {t:esc(x.name)+glossHTML(x.name)+'<em>'+esc(x.batch||'官方')+'</em>'"),
    ("case 'herb': return {t:esc(x.name_zh)+' <small style=\"opacity:.6\">'+esc(x.name_en||'')+'</small>'",
     "case 'herb': return {t:esc(x.name_zh)+' <small style=\"opacity:.6\">'+esc(x.name_en||'')+'</small>'+glossHTML(x.name_zh)"),
    ("case 'acupoint': return {t:esc(x.name_zh)+'<em>'+esc(x.code||'')+'</em>'",
     "case 'acupoint': return {t:esc(x.name_zh)+glossHTML(x.name_zh)+'<em>'+esc(x.code||'')+'</em>'"),
    ("case 'book': return {t:esc(x.name),d:esc(x.size_kb+' KB · 本地全文')};",
     "case 'book': return {t:esc(x.name)+glossHTML(x.name),d:esc(x.size_kb+' KB · 本地全文')};"),
    # 详情卡
    ("h='<h4>'+esc(x.name)+'</h4><div class=\"meta\">'+esc(x.batch||'')+'",
     "h='<h4>'+esc(x.name)+glossHTML(x.name)+'</h4><div class=\"meta\">'+esc(x.batch||'')+'"),
    ("h='<h4>'+esc(x.name_zh)+' <small style=\"opacity:.6\">'+esc(x.name_en||'')+'</small></h4><div class=\"meta\">'+esc(x.category||'')",
     "h='<h4>'+esc(x.name_zh)+' <small style=\"opacity:.6\">'+esc(x.name_en||'')+'</small>'+glossHTML(x.name_zh)+'</h4><div class=\"meta\">'+esc(x.category||'')"),
    ("h='<h4>'+esc(x.name_zh)+' <small style=\"opacity:.6\">'+esc(x.code||'')+'</small></h4><div class=\"meta\">'+esc(x.name_en||'')",
     "h='<h4>'+esc(x.name_zh)+' <small style=\"opacity:.6\">'+esc(x.code||'')+'</small>'+glossHTML(x.name_zh)+'</h4><div class=\"meta\">'+esc(x.name_en||'')"),
    ("h='<h4>'+esc(x.name)+'</h4><div class=\"row\"><b>组成：</b>",
     "h='<h4>'+esc(x.name)+glossHTML(x.name)+'</h4><div class=\"row\"><b>组成：</b>"),
    ("return '<h4>'+esc(x.name)+'</h4><div class=\"row\"><b>本地全文：</b>'",
     "return '<h4>'+esc(x.name)+glossHTML(x.name)+'</h4><div class=\"row\"><b>本地全文：</b>'"),
    # 辨证候选卡
    ("'<div class=\"n\">'+esc(c.name)+'<span>'+c.score+'%</span></div>'+",
     "'<div class=\"n\">'+esc(c.name)+glossHTML(c.name)+'<span>'+c.score+'%</span></div>'+"),
    # 结论话术中的方名
    ("'</span> — 你这个证，关键在「'", "'</span>'+glossHTML(nm)+' — 你这个证，关键在「'"),
    ("'</span>：'+esc(f.components.map(c=>c.name).slice(0,6).join('、'))", "'</span>'+glossHTML(nm)+'：'+esc(f.components.map(c=>c.name).slice(0,6).join('、'))"),
]
for old, new in GLOSS_EDITS:
    assert old in html, "GLOSS_EDIT miss: " + old[:60]
    html = html.replace(old, new, 1)

# 动态控件文本
html = html.replace("btn.textContent=label;\n    btn.onclick=()=>{\n      oral.answers.push(k+'：'+val);", "btn.textContent=T(label);\n    btn.onclick=()=>{\n      oral.answers.push(T(k)+'：'+T(val));", 1)
html = html.replace("ttl.textContent='选一个最贴切的（可跳过）';", "ttl.textContent=T('选一个最贴切的（可跳过）');", 1)
html = html.replace("const btn=document.createElement('button');btn.textContent=(i+1)+'. '+label;", "const btn=document.createElement('button');btn.textContent=(i+1)+'. '+T(label);", 1)
html = html.replace("say(label,'me');", "say(T(label),'me');", 1)
html = html.replace("sk.textContent='不清楚 / 跳过';", "sk.textContent=T('不清楚 / 跳过');", 1)
html = html.replace("box.style.pointerEvents='none';say('不清楚','me');", "box.style.pointerEvents='none';say(T('不清楚'),'me');", 1)
html = html.replace("  return M[k]||'请选择最接近的选项。';", "  return T(M[k]||'请选择最接近的一项。');", 1)
html = html.replace("睡眠怎么样，几描绘醒？", "睡眠怎么样，几点醒来？", 1)

# 快捷示例：展示译文，但把中文原文送进匹配引擎
old_ex = "  const EX=['我感冒了，身上有点发烧，一直微微出汗，风一吹就特别怕冷','我脖子后面和整个后背僵硬得不得了，转头都困难','我拉肚子之后胸口闷得像压了大石头，脉搏又快又急','我晚上睡不着，手脚心发热，口干但不想多喝'];\n  $('quick').innerHTML=EX.map((e,i)=>'<button data-i=\"'+i+'\">'+e.slice(0,18)+'…</button>').join('');\n  document.querySelectorAll('#quick button').forEach(b=>b.onclick=()=>{say(EX[+b.dataset.i],'me');$('quick').innerHTML='';oralHandle(EX[+b.dataset.i]);});"
new_ex = "  const EX=['我感冒了，身上有点发烧，一直微微出汗，风一吹就特别怕冷','我脖子后面和整个后背僵硬得不得了，转头都困难','我拉肚子之后胸口闷得像压了大石头，脉搏又快又急','我晚上睡不着，手脚心发热，口干但不想多喝'];\n  $('quick').innerHTML=EX.map((e,i)=>'<button data-i=\"'+i+'\">'+esc(T(e).slice(0,26))+(T(e).length>26?'…':'')+'</button>').join('');\n  document.querySelectorAll('#quick button').forEach(b=>b.onclick=()=>{say(T(EX[+b.dataset.i]),'me');$('quick').innerHTML='';oralHandle(EX[+b.dataset.i]);});"
assert old_ex in html
html = html.replace(old_ex, new_ex, 1)
html = html.replace("function oralHandle(text){", "function oralHandle(text,display){", 1)
html = html.replace("say('我听明白了。<span class=\"kw\">'+esc(text.slice(0,42))+(text.length>42?'…':'')+'</span>');", "say('我听明白了。 <span class=\"kw\">'+esc((display||text).slice(0,42))+((display||text).length>42?'…':'')+'</span>');", 1)
html = html.replace("oralHandle(EX[+b.dataset.i]);", "oralHandle(EX[+b.dataset.i],T(EX[+b.dataset.i]));", 1)

# barinfo 与 placeholder
old_bar = "$('input').placeholder=m==='oral'?'把不舒服的地方，像跟大夫说话一样讲出来……':'十二问模式：请用上方选项作答，也可直接描述主诉';\n  $('barinfo').textContent=m==='oral'?'方药 '+F.length+' 首 · 医案 '+CASES.length+' 例':QKEYS.length+' 问辨证 · 方药 '+F.length+' 首';"
new_bar = "$('input').placeholder=T(m==='oral'?'把不舒服的地方，像跟大夫说话一样讲出来……':'十二问模式：请用上方选项作答，也可直接描述主诉');\n  $('barinfo').textContent=m==='oral'?T('方药')+' '+F_ALL.length+' · '+T('医案')+' '+CASES_ALL.length:T('十二问辨证')+' · '+T('方药')+' '+F_ALL.length;"
assert old_bar in html
html = html.replace(old_bar, new_bar, 1)

# 检索框 placeholder
html = html.replace("$('libsearch').placeholder=LIB_PH[k];", "$('libsearch').placeholder=T(LIB_PH[k]);", 1)

# ---------- 四诊引导与使用导览 ----------
GUIDE_JS = r"""
/* ---------- 四诊引导 ---------- */
const FV=[
 {k:'望诊 · 看神色形态',svg:'<svg width="240" height="180" viewBox="0 0 240 180" style="color:var(--ink2)">'
   +'<ellipse cx="120" cy="78" rx="60" ry="70" fill="none" stroke="currentColor" stroke-width="2" opacity=".75"/>'
   +'<circle cx="97" cy="62" r="7" fill="none" stroke="currentColor" stroke-width="2"/>'
   +'<circle cx="143" cy="62" r="7" fill="none" stroke="currentColor" stroke-width="2"/>'
   +'<circle cx="97" cy="62" r="2.5" fill="currentColor"/><circle cx="143" cy="62" r="2.5" fill="currentColor"/>'
   +'<path d="M84 48 Q97 42 110 48" fill="none" stroke="currentColor" stroke-width="2"/>'
   +'<path d="M130 48 Q143 42 156 48" fill="none" stroke="currentColor" stroke-width="2"/>'
   +'<path d="M120 66 L116 92 L124 92 Z" fill="none" stroke="currentColor" stroke-width="1.5"/>'
   +'<path d="M102 108 Q120 118 138 108" fill="none" stroke="currentColor" stroke-width="2"/>'
   +'<circle cx="90" cy="94" r="11" fill="var(--jade)" opacity=".3" class="fv-glow"/>'
   +'<circle cx="150" cy="94" r="11" fill="var(--jade)" opacity=".3" class="fv-glow" style="animation-delay:1.2s"/>'
   +'<rect x="62" y="34" width="116" height="6" rx="3" fill="var(--jade)" opacity=".35" class="fv-scan"/>'
   +'<ellipse cx="120" cy="150" rx="26" ry="14" fill="none" stroke="currentColor" stroke-width="2"/>'
   +'<ellipse cx="120" cy="152" rx="12" ry="6" fill="var(--jade)" opacity=".4" class="fv-glow"/>'
   +'<text x="70" y="26" font-size="11" fill="currentColor">'+T('望诊 · 看神色形态').split(' · ')[0]+'</text>'
   +'<text x="168" y="166" font-size="11" fill="currentColor">'+T('舌')+'</text>'
   +'</svg>',steps:['选自然光，正坐面对使用者。','先观神：目光、反应、精神状态。','再观色：面色青赤黄白黑与光泽。','最后看舌：伸舌自然，查舌质与舌苔。']},
 {k:'闻诊 · 听声嗅气',svg:'<svg width="240" height="180" viewBox="0 0 240 180" style="color:var(--ink2)">'
   +'<circle cx="150" cy="80" r="46" fill="none" stroke="currentColor" stroke-width="2" opacity=".75"/>'
   +'<circle cx="136" cy="66" r="6" fill="currentColor"/>'
   +'<path d="M128 96 Q150 112 172 96" fill="none" stroke="currentColor" stroke-width="2"/>'
   +'<path d="M196 62 Q206 80 196 98" fill="none" stroke="currentColor" stroke-width="2.5"/>'
   +'<path d="M204 54 Q218 80 204 106" fill="none" stroke="currentColor" stroke-width="2" opacity=".6"/>'
   +'<circle cx="104" cy="80" r="18" fill="none" stroke="var(--jade)" stroke-width="2" class="fv-wave"/>'
   +'<circle cx="104" cy="80" r="18" fill="none" stroke="var(--jade)" stroke-width="2" class="fv-wave" style="animation-delay:.6s"/>'
   +'<circle cx="104" cy="80" r="18" fill="none" stroke="var(--jade)" stroke-width="2" class="fv-wave" style="animation-delay:1.2s"/>'
   +'<text x="60" y="132" font-size="11" fill="currentColor">'+T('闻诊 · 听声嗅气').split(' · ')[0]+'</text>'
   +'</svg>',steps:['听语声高低强弱、呼吸快慢。','听咳嗽、呃逆、肠鸣等异常声音。','留意口气与分泌物气味，保持距离与礼貌。']},
 {k:'问诊 · 一问一答',svg:'<svg width="240" height="180" viewBox="0 0 240 180" style="color:var(--ink2)">'
   +'<rect x="36" y="46" width="118" height="34" rx="10" fill="none" stroke="currentColor" stroke-width="2" class="fv-chat"/>'
   +'<path d="M56 80 L52 92 L68 80" fill="currentColor" opacity=".5"/>'
   +'<line x1="52" y1="58" x2="138" y2="58" stroke="currentColor" stroke-width="2" opacity=".5"/>'
   +'<line x1="52" y1="66" x2="118" y2="66" stroke="currentColor" stroke-width="2" opacity=".5"/>'
   +'<rect x="106" y="104" width="100" height="32" rx="10" fill="var(--jade)" opacity=".85" class="fv-chat" style="animation-delay:1.1s"/>'
   +'<line x1="120" y1="116" x2="192" y2="116" stroke="#fff" stroke-width="2" opacity=".8"/>'
   +'<line x1="120" y1="124" x2="176" y2="124" stroke="#fff" stroke-width="2" opacity=".8"/>'
   +'<text x="52" y="160" font-size="11" fill="currentColor">'+T('问诊 · 一问一答').split(' · ')[0]+'</text>'
   +'</svg>',steps:['围绕主诉展开，先问起病与经过。','按寒热、汗、渴、二便、饮食、睡眠逐项确认。','复述要点请对方确认，不诱导作答。']},
 {k:'切诊 · 脉诊与按诊',svg:'<svg width="240" height="180" viewBox="0 0 240 180" style="color:var(--ink2)">'
   +'<rect x="20" y="66" width="200" height="44" rx="22" fill="none" stroke="currentColor" stroke-width="2" opacity=".75"/>'
   +'<path d="M60 66 L60 110" stroke="currentColor" stroke-width="1.5" opacity=".5"/>'
   +'<circle cx="146" cy="66" r="6" fill="var(--jade)" opacity=".8"/>'
   +'<text x="138" y="52" font-size="10" fill="currentColor">'+T('高骨')+'</text>'
   +'<circle cx="96" cy="88" r="7" fill="var(--jade)" class="fv-finger"/>'
   +'<circle cx="126" cy="88" r="7" fill="var(--jade)" class="fv-finger" style="animation-delay:.4s"/>'
   +'<circle cx="156" cy="88" r="7" fill="var(--jade)" class="fv-finger" style="animation-delay:.8s"/>'
   +'<text x="90" y="126" font-size="11" fill="currentColor">'+T('寸')+'</text>'
   +'<text x="121" y="126" font-size="11" fill="currentColor">'+T('关')+'</text>'
   +'<text x="151" y="126" font-size="11" fill="currentColor">'+T('尺')+'</text>'
   +'<text x="24" y="40" font-size="11" fill="currentColor">'+T('切诊 · 脉诊与按诊').split(' · ')[0]+'</text>'
   +'<path d="M220 66 Q232 88 220 110" fill="none" stroke="currentColor" stroke-width="1.5" opacity=".5"/>'
   +'</svg>',steps:['腕后高骨（桡骨茎突）内侧为「关」。','关前为寸，关后为尺，三指齐平同按。','轻取（浮）、中取、重按（沉）三种指力。','单部按脉不少于一分钟，静息十分钟后测为宜。']}
];
function renderFour(){
  const v=$('fourview');
  v.innerHTML='<div class="fvwrap"><div class="fvhead"><h2 style="margin:0;font-size:18px">'+T('四诊引导 · 望闻问切')+'</h2>'
    +'<button id="fvclose" style="border:1px solid var(--line);background:var(--paper2);color:var(--ink2);font-family:inherit;padding:6px 14px;border-radius:6px;cursor:pointer">'+T('关闭')+'</button></div>'
    +'<div class="fvgrid">'+FV.map(c=>'<div class="fvcard"><h4>'+T(c.k)+'</h4>'+c.svg+'<ol>'+c.steps.map(s=>'<li>'+T(s)+'</li>').join('')+'</ol></div>').join('')+'</div>'
    +'<div class="fvnote">'+T('四诊引导用于学习与自查参考，异常体征请及时就医。')+'</div></div>';
  $('fvclose').onclick=()=>{v.style.display='none';};
}

/* ---------- 使用导览 ---------- */
const OB=[
 {t:'欢迎使用经方辩症',d:'这是一款中医学习研究工具：像跟大夫聊天一样描述不适，系统按经典方证给出参考思路。真正用药请找执业医师。'},
 {t:'选择语言',d:'右上角可随时切换语言。方名、药名与症状指针保留中文原文，旁边附拼音与当前语言释义；医案与条文保留中文全文。'},
 {t:'口语辨证',d:'像跟大夫说话一样讲不舒服的地方；系统会追问、复述确认，再给出方证方向。'},
 {t:'十二问辨证',d:'按经典十二问逐项作答，答完自动收网，列出参考方与相似医案。'},
 {t:'四诊引导',d:'查看望、闻、问、切的规范部位与可模仿动作动画，学会自查与他查。'},
 {t:'全量数据库',d:'右侧可检索方剂、医案、官方名方、本草、穴位、治法、药典与古籍八库。'}
];
let obStep=0;
function renderOnboard(){
  const o=$('onboard');const s=OB[obStep];
  o.innerHTML='<div class="obcard"><div class="obtitle">'+T(s.t)+'</div><div class="obbody">'+T(s.d)+'</div>'
    +'<div class="obnav"><span class="obdots">'+OB.map((_,i)=>'<i class="'+(i===obStep?'on':'')+'"></i>').join('')+'</span>'
    +(obStep>0?'<button id="obprev">'+T('上一步')+'</button>':'')
    +'<button id="obskip">'+T('跳过')+'</button>'
    +(obStep<OB.length-1?'<button id="obnext" class="primary">'+T('下一步')+'</button>':'<button id="obdone" class="primary">'+T('开始使用')+'</button>')
    +'</div></div>';
  if($('obprev'))$('obprev').onclick=()=>{obStep--;renderOnboard();};
  if($('obnext'))$('obnext').onclick=()=>{obStep++;renderOnboard();};
  function closeOb(){localStorage.setItem('ni_onboard','1');$('onboard').style.display='none';}
  if($('obskip'))$('obskip').onclick=closeOb;
  if($('obdone'))$('obdone').onclick=closeOb;
}
function initGuides(){
  document.body.insertAdjacentHTML('beforeend','<div id="fourview"></div><div id="onboard"></div>');
  $('m-four').onclick=()=>{renderFour();$('fourview').style.display='block';};
  $('guidebtn').onclick=()=>{obStep=0;renderOnboard();$('onboard').style.display='flex';};
  if(!localStorage.getItem('ni_onboard')){obStep=0;renderOnboard();$('onboard').style.display='flex';}
}
"""
html = html.replace("$('m-oral').onclick=()=>setMode('oral');",
                    "$('m-oral').onclick=()=>setMode('oral');\n" + GUIDE_JS + "initGuides();", 1)

# 语言切换事件与初始化
old_init = "setMode('oral');\nrenderLib();\n</script>"
new_init = """applyStaticI18n();
$('lang').value=lang;
$('lang').onchange=e=>{
  lang=e.target.value;localStorage.setItem('ni_lang',lang);
  applyStaticI18n();setMode(mode);renderLib();
  if($('fourview')&&$('fourview').style.display==='block')renderFour();
  if($('onboard')&&$('onboard').style.display==='flex')renderOnboard();
};
setMode('oral');
renderLib();
</script>"""
assert old_init in html
html = html.replace(old_init, new_init, 1)

OUT.write_text(html, encoding="utf-8")
print("Wrote", OUT, OUT.stat().st_size)
