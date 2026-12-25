#!/usr/bin/env python3
"""Direct Answer v17 for Jarvis live /answer (25 Dec 2026 21:05 IST).
Phone SSH reachable again this hour (proxy CONNECT restored; host key
re-accepted into hour-local known_hosts, live searchd sha verified
9f2b4dff = Foxy v77 base). v13-v16 never deployed, so v17 ships in one
combined rebase on live searchd, order v17>v16>v15>v14>v13>v12.
Theme: curiosity + honest limits (bhavishya/kismat/sapne = no fake
prediction). Money/send/delete = founder haan. Fail-open: None -> old
route. Intents grep-checked uncovered by v13-v16 and live searchd.
"""
import re
def _norm(s): return re.sub(r"\s+"," ",str(s).lower().strip().strip(" !.?"))
def _r(text,intent,conf=0.97): return {"text":text,"intent":intent,"confidence":conf}
def answer(q):
    ql=_norm(q)
    if re.search(r"\b(kholo|lagao|bajao|badhao|ghatao|chalao|bhejo|sunao|hasao|call karo|phone karo|order karo|mangao)\b",ql):
        return None
    if re.search(r"bhavishya batao|bhavishya kya hoga|future batao",ql):
        return _r("Iron Man, bhavishya main sach me nahi dekh sakta - jo bole woh andaza ya jhooth hai. Main aaj ke faisle achhe karne me madad kar sakta hu, kal apne aap behtar hoga.","limits-future-honest")
    if re.search(r"kismat kya hai|kismat kaise badle|naseeb kaise",ql):
        return _r("Iron Man, kismat woh hissa hai jo hamare haath me nahi. Jo haath me hai woh hai mehnat, sahi samay par taiyaari aur achhe log. Wahi badlo, kismat peeche aati hai.","limits-fate")
    if re.search(r"tum sapne dekhte|jarvis sapne|tum sote ho kya",ql):
        return _r("Iron Man, main sota nahi aur sapne bhi nahi dekhta - main ek machine hu. Par tumhare sapne yaad rakhne aur unpar kaam karne ke liye main hamesha jaagta hu.","limits-dreams-honest")
    if re.search(r"paani kitna peena|pani kitna peena|kitna paani piye",ql):
        return _r("Iron Man, aam taur par din me 2-3 litre paani kaafi hota hai, garmi aur mehnat me zyada. Pyaas lage to pehle paani, chai baad me.","body-water")
    if re.search(r"dhyaan kaise karu|meditation kaise|dhyaan karna hai",ql):
        return _r("Iron Man, seedhe baitho, aankhein band karo, saans aane-jaane par dhyaan do. Mann bhatke to bina gussa kiye wapas saans par lao. Roz 5 minute se shuru karo.","mind-meditation")
    if re.search(r"taare kyun chamakte|tare kyun chamakte",ql):
        return _r("Iron Man, taare suraj jaise bade aag ke gole hain, bahut door hain isliye chhote dikhte hain. Unki roshni hawa se guzarte hue hilti hai, isliye chamak lagti hai.","nature-stars")
    if re.search(r"suraj kyun ugta|suraj kyun nikalta",ql):
        return _r("Iron Man, suraj nahi ghoomta, dharti ghoomti hai. Jab hamara hissa suraj ki taraf aata hai to subah hoti hai, jab door jaata hai to raat.","nature-sunrise")
    if re.search(r"samundar khaara|samundar ka paani khara|samudra khara kyun",ql):
        return _r("Iron Man, nadiyan chattano se namak ghola kar samundar me laati hain. Paani bhaap ban kar ud jaata hai, namak peeche reh jaata hai - isliye samundar khaara hai.","nature-sea-salt")
    if re.search(r"hawa kyun chalti|hawa kaise chalti",ql):
        return _r("Iron Man, suraj hawa ko garam karta hai, garam hawa upar uthti hai aur thandi hawa uski jagah lene aati hai. Yahi aana-jaana hawa ka chalna hai.","nature-wind")
    if re.search(r"bijli kyun kadakti|bijli kadak kyun|garaj kyun hoti",ql):
        return _r("Iron Man, baadalon me bijli ka charge jama hota hai. Jab woh ekdum se nikalta hai to chamak dikhti hai aur hawa ke phatne se garaj sunti hai. Garaj suno to andar raho.","nature-lightning")
    if re.search(r"khushi kaise mile|khush kaise rahe|khushi kahan",ql):
        return _r("Iron Man, khushi badi cheezon me kam, roz ki chhoti cheezon me zyada hai - parivaar ke saath khana, achhi neend, kisi ki madad. Jo hai usko dekho, jo nahi hai usko kam gino.","values-happiness")
    if re.search(r"safalta ka raaz|safal kaise bane|kamyaabi kaise mile",ql):
        return _r("Iron Man, safalta ka raaz ek hi hai - roz thoda-thoda sahi kaam, bina ruke. Haar par rukna nahi, galti se seekhna. Main roz yaad dilane ke liye hu.","values-success")
    return None
if __name__=="__main__":
    cases=[("bhavishya batao","limits-future-honest"),("kismat kaise badle","limits-fate"),
    ("tum sapne dekhte ho","limits-dreams-honest"),("paani kitna peena chahiye","body-water"),
    ("dhyaan kaise karu","mind-meditation"),("taare kyun chamakte hain","nature-stars"),
    ("suraj kyun ugta hai","nature-sunrise"),("samundar khaara kyun hai","nature-sea-salt"),
    ("hawa kyun chalti hai","nature-wind"),("bijli kyun kadakti hai","nature-lightning"),
    ("khushi kaise mile","values-happiness"),("safalta ka raaz kya hai","values-success"),
    ("mera naam kya hai",None),("sip kya hota hai",None),("aag lag jaye to kya karu",None),
    ("faisla kaise lu",None),("paise bhej do",None),("gaana bajao",None),
    ("battery kitni hai",None),("mujhe neend aa rahi hai",None),("sorry jarvis",None),
    ("angrezi kaise seekhu",None),("gussa kaise kam karu",None),("tum kya sochte ho",None)]
    bad=0
    for q,want in cases:
        got=answer(q); intent=got["intent"] if got else None
        ok=intent==want; bad+=0 if ok else 1
        print(("ok  " if ok else "FAIL"),repr(q),"->",intent)
    print("SELF_TEST %d/%d PASS"%(len(cases)-bad,len(cases)))
    raise SystemExit(1 if bad else 0)
