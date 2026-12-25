#!/usr/bin/env python3
"""Direct Answer v18 for Jarvis live /answer (25 Dec 2026 22:05 IST).
Theme: home wisdom + year-end + relationships (sankalp, mehmaan, padosi,
khana, safai, bill, diary, kitaab, dost, maa-papa, chai, namak).
Intents grep-checked uncovered by v4-v17 and live searchd 41027c14.
Order v18>v17>...>v12, fail-open. Money/send/delete = founder haan.
"""
import re
def _norm(s): return re.sub(r"\s+"," ",str(s).lower().strip().strip(" !.?"))
def _r(text,intent,conf=0.97): return {"text":text,"intent":intent,"confidence":conf}
def answer(q):
    ql=_norm(q)
    if re.search(r"\b(kholo|lagao|bajao|badhao|ghatao|chalao|bhejo|sunao|hasao|call karo|phone karo|order karo|mangao)\b",ql):
        return None
    if re.search(r"naya saal sankalp|sankalp kaise|new year resolution",ql):
        return _r("Iron Man, sankalp ek hi rakho, chhota aur roz wala - jaise roz 10 minute padhna. Bada sankalp ek hafte me toot-ta hai, chhota aadat ban jaata hai. Main roz yaad dila dunga.","yearend-resolution")
    if re.search(r"mehmaan aaye|mehman aaye|mehmaan ki khatir",ql):
        return _r("Iron Man, mehmaan ke liye sabse badi khatir hai waqt aur muskurahat. Paani pehle, chai baad me, phone side me. Khana saada ho to bhi dil se khilao.","home-guest")
    if re.search(r"padosi se sambandh|padosi se kaise|padosi naraz",ql):
        return _r("Iron Man, padosi se sambandh salaam-dua se banta hai. Chhoti madad, tyohar par mithaas, aur shor kam - bas itna kaafi hai. Mushkil me sabse pehle padosi hi aata hai.","social-neighbour")
    if re.search(r"khana banana seekhu|khana banana kaise|cooking seekh",ql):
        return _r("Iron Man, khana banana ek dish se seekho - pehle daal-chawal ya khichdi. Namak kam rakho, baad me badha sakte ho. Roz ek baar banao, ek mahine me haath saaf ho jayega.","home-cooking-learn")
    if re.search(r"ghar saaf kaise|ghar ki safai|safai kaise karu",ql):
        return _r("Iron Man, safai ka raaz hai roz 10 minute, ek din ki badi safai nahi. Har cheez ki ek jagah fix kar do, ghar apne aap saaf rehne lagega.","home-clean")
    if re.search(r"bijli bill kam|bill kam kaise|bijli bachao",ql):
        return _r("Iron Man, bill kam karne ka sabse bada tareeka hai jo kamra khaali ho wahan pankha-light band. Fridge baar-baar mat kholo, aur purane bulb ki jagah LED lagao.","home-bill-save")
    if re.search(r"diary likhna|diary kaise likhe|roz likhna",ql):
        return _r("Iron Man, diary me roz sirf 3 line likho - aaj kya achha hua, kya seekha, kal kya karna hai. Ek saal baad yahi diary tumhari sabse badi kitaab hogi.","learn-diary")
    if re.search(r"kitaab padhna|kitab padhna|padhne ki aadat",ql):
        return _r("Iron Man, padhne ki aadat 10 page roz se banti hai, zyada se nahi. Sone se pehle phone ki jagah kitaab rakho, neend bhi achhi aayegi.","learn-reading")
    if re.search(r"dost naraz|dost gussa hai|dost ko manau",ql):
        return _r("Iron Man, dost naraz ho to pehle suno, safai baad me do. Ek sachha sorry aur ek chai, aksar kaafi hota hai. Ego beech me laoge to dost door jayega.","social-friend-angry")
    if re.search(r"maa papa se baat|maa baap se baat|parents se baat",ql):
        return _r("Iron Man, maa-papa se roz 5 minute bina phone ke baat karo. Unhe salah se zyada tumhara waqt chahiye. Budhape me yahi waqt sabse badi daulat hai.","family-parents-talk")
    if re.search(r"chai kab peeye|chai kab piye|chai peena chahiye",ql):
        return _r("Iron Man, chai khana khane ke turant baad mat piyo, ek ghanta ruk jao. Shaam ke baad chai kam rakho, neend kharab hoti hai. Din me 2 cup kaafi hai.","body-tea")
    if re.search(r"namak kam|namak kitna|cheeni kam kaise",ql):
        return _r("Iron Man, namak aur cheeni dono dheere-dheere kam karo, ekdum band karne se khana bekaar lagega. Ek hafte me jeebh naye swaad ki aadi ho jaati hai.","body-salt-sugar")
    return None
if __name__=="__main__":
    cases=[("naya saal sankalp kya lu","yearend-resolution"),("mehmaan aaye to kya karu","home-guest"),
    ("padosi se sambandh kaise rakhu","social-neighbour"),("khana banana seekhu kaise","home-cooking-learn"),
    ("ghar saaf kaise rakhu","home-clean"),("bijli bill kam kaise karu","home-bill-save"),
    ("diary likhna kaise shuru karu","learn-diary"),("kitaab padhna ki aadat kaise","learn-reading"),
    ("dost naraz hai kya karu","social-friend-angry"),("maa papa se baat kaise karu","family-parents-talk"),
    ("chai kab peeye","body-tea"),("namak kam kaise karu","body-salt-sugar"),
    ("mera naam kya hai",None),("bhavishya batao",None),("sip kya hota hai",None),
    ("paise bhej do",None),("gaana bajao",None),("battery kitni hai",None),
    ("mujhe neend aa rahi hai",None),("khushi kaise mile",None),("angrezi kaise seekhu",None),
    ("aag lag jaye to kya karu",None),("faisla kaise lu",None),("tum sapne dekhte ho",None)]
    bad=0
    for q,want in cases:
        got=answer(q); intent=got["intent"] if got else None
        ok=intent==want; bad+=0 if ok else 1
        print(("ok  " if ok else "FAIL"),repr(q),"->",intent)
    print("SELF_TEST %d/%d PASS"%(len(cases)-bad,len(cases)))
    raise SystemExit(1 if bad else 0)
