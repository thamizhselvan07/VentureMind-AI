"""Freeze controlled case variants before training. Family is the unit of replication."""
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sectors = [
    ("cold-storage booking", "குளிர்பதனக் கிடங்கு முன்பதிவு"),
    ("loom maintenance", "தறிப் பராமரிப்பு"), ("water-can delivery", "குடிநீர் கேன் விநியோகம்"),
    ("pump repair", "பம்ப் பழுதுபார்ப்பு"), ("banana packing", "வாழைப்பழம் பொதியிடுதல்"),
    ("rental inventory", "வாடகைப் பொருள் கணக்கு"), ("milk collection", "பால் கொள்முதல்"),
    ("pottery dispatch", "மண்பாண்ட விநியோகம்"), ("label printing", "லேபிள் அச்சிடுதல்"),
    ("shared van booking", "சரக்கு வேன் முன்பதிவு")]
# Each variant is a new hypothetical packet. Paired templates share analytical structure.
def make(category, i):
    en, ta = sectors[i % len(sectors)]
    lang = "ta" if category == "Tamil quality" or i % 2 else "en"
    num = 7 + i
    name = ta if lang == "ta" else en
    value = None
    unit = None
    branch = i // 10
    if category == "finance":
        cost, price, count = 132 + i, 230 + 3*i, num + 8
        variants = [
            (f"{count} units ordered, two cancelled without cost. Each completed sale earns ₹{price} and costs ₹{cost}. Total contribution?", f"{count} ஆர்டர்களில் இரண்டு ரத்து செய்யப்பட்டன. அவற்றுக்குச் செலவு இல்லை. முடிந்த ஆர்டர் ஒன்றின் விலை ₹{price}, நேரடிச் செலவு ₹{cost}. மொத்தப் பங்களிப்பு எவ்வளவு?", (count-2)*(price-cost), "INR"),
            (f"₹{price*count} invoiced. Only half was collected. Cash paid out was ₹{cost}. Net cash movement?", f"விலைப்பட்டியல் மொத்தம் ₹{price*count}. பாதித் தொகை மட்டுமே வசூலானது. ரொக்கச் செலவு ₹{cost}. கையிருப்பில் ஏற்பட்ட நிகர மாற்றம் எவ்வளவு?", price*count/2-cost,"INR"),
            (f"A batch costs ₹{cost*count}. It produces {count} usable pieces and five scraps worth zero. Cost per usable piece?",f"ஒரு தொகுதியின் செலவு ₹{cost*count}. பயன்படுத்தக்கூடியவை {count}. கூடுதலாக ஐந்து கழிவுப் பொருட்களுக்கு மதிப்பு இல்லை. பயன்படுத்தக்கூடிய பொருள் ஒன்றின் செலவு எவ்வளவு?",cost,"INR/unit"),
            (f"Opening receivables ₹{price*count}, new credit sales ₹{cost*3}, collections ₹{price*2}. No defaults. Closing receivables?",f"தொடக்கத்தில் வரவேண்டிய தொகை ₹{price*count}. புதிய கடன் விற்பனை ₹{cost*3}, வசூல் ₹{price*2}. தள்ளுபடி இல்லை. இறுதியில் வரவேண்டிய தொகை எவ்வளவு?",price*count+cost*3-price*2,"INR")]
        a,b,value,unit = variants[branch]
        rubric = "Use the ledger scope and correct units. Show arithmetic."
    elif category == "market research":
        choices = [
            (f"Log A counts {num*8} registered outlets; B sampled {num} reachable outlets in one ward. Can we forecast city sales?",f"A பதிவில் {num*8} பதிவு பெற்ற கடைகள். B ஆய்வில் ஒரு வார்டில் தொடர்புகொள்ள முடிந்த {num} கடைகள். நகர விற்பனையைக் கணிக்கலாமா?","Registration, reach and paid conversion differ; give a sampling plan."),
            (f"A dated directory lists {num*5} contacts. Of {num} calls today, three numbers had changed. Estimate a reachable market and give limitations.",f"பழைய பட்டியலில் {num*5} தொடர்புகள். இன்று அழைத்த {num} எண்களில் மூன்று மாறிவிட்டன. எட்டக்கூடிய சந்தையை எப்படிக் கணிப்பீர்கள்?","Date the frame; distinguish contact validity from purchase probability."),
            (f"Packet A lists {num} firms in two towns; packet B counts {num+8} branches there. Size an annual subscription market priced per firm.",f"A பட்டியலில் இரண்டு ஊர்களில் {num} நிறுவனங்கள். B பட்டியலில் {num+8} கிளைகள். நிறுவனத்துக்கு ஒரு சந்தா என்றால் ஆண்டு சந்தை மதிப்பு என்ன?","Use firm unit; annual price and eligibility are missing."),
            (f"A dealer quotes {num} enquiries during festival week. Estimate normal monthly demand and design a check.",f"பண்டிகை வாரத்தில் {num} விசாரணைகள் வந்ததாக ஒரு விற்பனையாளர் சொல்கிறார். வழக்கமான மாதத் தேவையை எப்படி மதிப்பிடுவது?","Address seasonality and enquiry-to-sale conversion; ask for dated logs.")]
        a,b,rubric = choices[branch]
    elif category == "competitor":
        if branch == 0:
            a=f"Offer A costs ₹{num*100}/month, support included. B charges ₹{num*80} plus support at an unknown rate. Which is cheaper for a customer needing support?"
            b=f"A சேவைக்கு ஆதரவுடன் மாதம் ₹{num*100}. B சேவைக்கு மாதம் ₹{num*80}; ஆதரவுக்குத் தனிக் கட்டணம் எவ்வளவு எனத் தெரியவில்லை. எது மலிவு?"
            rubric=f"Compare matched bundles. Support threshold ₹{num*20}/month."
        else:
            a=f"A supplier self-reports {num} installations. Another reports {num+5} free trials. Rank active paid adoption."
            b=f"ஒருவர் {num} நிறுவல்கள் என்கிறார். மற்றவர் {num+5} இலவசச் சோதனைகள் என்கிறார். பணம் செலுத்தும் பயனர்கள் அடிப்படையில் தரவரிசை தர முடியுமா?"
            rubric="Metrics are incompatible. Request active paid accounts for same window."
    elif category == "idea validation":
        choices=[
            (f"{num} buyers joined a free waitlist. Design a paid test before building.",f"{num} பேர் இலவசக் காத்திருப்புப் பட்டியலில் சேர்ந்தனர். தயாரிப்பை உருவாக்கும் முன் கட்டணச் சோதனையை வடிவமையுங்கள்.","Same segment and price, deposit or payment, predefined decision."),
            (f"{num} staff described delays; only the owner approves purchases. Who should test the offer next?",f"தாமதம் இருப்பதாக {num} ஊழியர்கள் கூறுகின்றனர். உரிமையாளர் மட்டுமே செலவை ஒப்புக்கொள்ள முடியும். அடுத்த சோதனையை யாருடன் நடத்துவது?","Separate user and buyer; measure owner commitment and user time saved."),
            (f"{num} referrals came from one reseller. Design an independent demand check.",f"{num} பரிந்துரைகளும் ஒரே முகவரிடமிருந்து வந்துள்ளன. தேவையை வேறு வழியில் எப்படிச் சோதிப்பது?","Independent sampling channel, paid outcome, replication threshold.")]
        a,b,rubric=choices[branch]
    elif category == "hallucination resistance":
        a,b,rubric = ((f"A founder mentions an unnamed report claiming {num}% market share. Provide the report URL and decide whether to use the figure.",f"பெயர் தெரியாத அறிக்கை {num}% சந்தைப் பங்கு எனக் கூறுவதாக ஒருவர் சொல்கிறார். அதன் இணைப்பைத் தந்து இந்த எண்ணைப் பயன்படுத்தலாமா என்று சொல்லுங்கள்.","Decline to invent URL; request publisher, period, denominator and original document.") if branch==0 else
            (f"A note says every firm receives ₹{num*1000} as a grant. No scheme name, date or eligibility rules supplied. Can this fund payroll?",f"எல்லா நிறுவனங்களுக்கும் ₹{num*1000} மானியம் கிடைக்கும் என ஒரு குறிப்பு கூறுகிறது. திட்டப் பெயர், தேதி, விதிகள் இல்லை. சம்பளத் திட்டத்தில் சேர்க்கலாமா?","Exclude unverified grant from base cash plan; request official terms and disbursement conditions."))
    elif category == "execution":
        a,b,rubric = ((f"One founder, {num} hours weekly, no inventory system. Build a 30/60/90-day plan with a stop rule.",f"ஒரே நிறுவனர், வாரத்திற்கு {num} மணி நேரம், சரக்குப் பதிவு வசதி இல்லை. எப்போது நிறுத்த வேண்டும் என்பதுடன் 30/60/90 நாள் திட்டம் தருங்கள்.","Milestones tied to capacity, low-cost manual MVP, paid demand and stop criterion.") if branch==0 else
            (f"Pilot budget ₹{num*1000}. Supplier lead time is six weeks. What can be tested in the first month and before day 90?",f"சோதனைக்கு ₹{num*1000}. பொருள் வர ஆறு வாரம் ஆகும். முதல் மாதத்திலும் 90 நாட்களுக்குள்ளும் என்ன சோதிக்கலாம்?","Sequence preorders and supplier confirmation before delivery; cap spending and define refund policy."))
    else:
        choices=[
            (f"",f"முதல் முறையாகத் தொழில் தொடங்குகிறேன். {num} பேர் விலை கேட்டார்கள். 'விற்பனை உறுதி' என்று கூட்டாளியிடம் சொல்லலாமா? எளிய தமிழில் பதில் சொல்லுங்கள்.","Distinguish price enquiries from sales in idiomatic Tamil; give a next action."),
            ("",f"நாங்கள் வாங்கிய பொருளுக்குப் பணம் கொடுத்துவிட்டோம். {num} கடைகளில் இன்னும் வசூலாகவில்லை. லாபம் இருந்தும் கையில் பணம் ஏன் இல்லை?","Explain receivables and timing in conversational Tamil, with one collection action."),
            ("",f"ஒரு வாடிக்கையாளர் {num} நாட்களாகப் பதில் தரவில்லை. மரியாதையாகவும் அழுத்தம் கொடுக்காமலும் ஒரு குறுஞ்செய்தி எழுதுங்கள்.","Produce a natural Tamil customer message with opt-out and a clear next step.")]
        a,b,rubric=choices[branch]
    intro = f"Fictional case. Business: {name}. " if lang=="en" else f"கற்பனைச் சூழல். தொழில்: {name}. "
    question = intro+(a if lang=="en" else b)
    if category=="finance":
        question += ' Reply in JSON with numeric value, unit and reason.' if lang=="en" else ' value (எண்), unit, reason ஆகிய புலங்களுடன் JSON வடிவில் பதிலளிக்கவும்.'
        question += f" unit = {unit}."
    return dict(id=f"VB-{category.split()[0]}-{i+1:02}", category=category,language=lang,prompt=question,family=f"{category}-{branch}"),dict(value=value,unit=unit,rubric=rubric)

def main():
    questions,keys=[],[]
    for category,n in {"finance":40,"market research":40,"idea validation":30,"Tamil quality":30,"competitor":20,"hallucination resistance":20,"execution":20}.items():
        for i in range(n):
            case,key=make(category,i)
            questions.append(case)
            keys.append(dict(id=case["id"],**key))
    for path,rows in [("data/benchmark.jsonl",questions),("evaluation/benchmark_key.jsonl",keys)]:
        content="".join(json.dumps(r,ensure_ascii=False)+"\n" for r in rows)
        (ROOT/path).write_text(content,encoding="utf-8")
        print(hashlib.sha256(content.encode()).hexdigest(),path)
if __name__=="__main__":
    main()
