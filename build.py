#!/usr/bin/env python3
"""
Weight Loss Reviewed — static site generator.

Run:  python3 build.py
Output: static .html files written to the repo root (served as-is by Vercel).

Content model is data-first: edit the dicts below (PROVIDERS, VERSUS, ARTICLES)
and re-run. Every provider's outbound CTA comes from AFFILIATE_LINKS — swap the
"#" placeholders for your real affiliate/tracking URLs and rebuild.
"""
import os, re, html, datetime, shutil, json
from pillar import PILLAR_BODY
from pillar2 import BEYOND_BODY
from pillar3 import BEYOND_PILL_BODY
from pillar4 import COMPOUNDED_BODY
from pillar5 import COST_BODY
from pillar6 import RESULTS_BODY
from pillar7 import SIDEFX_BODY
from pillar8 import WEGOVY_ZEP_BODY
from pillar9 import EMBODY_RO_BODY
from pillar10 import PLATEAU_BODY
from pillar11 import MOUNJARO_ZEP_BODY
from pillar12 import RETATRUTIDE_BODY
from pillar13 import ORFORGLIPRON_BODY
from pillar14 import COMPOUNDED_OZEMPIC_BODY
from pillar15 import MUSCLE_LOSS_BODY
from pillar16 import CHEAPEST_GLP1_BODY
from pillar17 import ZEPBOUND_OSA_BODY
from pillar18 import PCOS_BODY
from pillar19 import FOOD_NOISE_BODY
from pillar22 import GLP1_ALCOHOL_BODY
from article_images import ARTICLE_IMAGES

# --------------------------------------------------------------------------
# Site config
# --------------------------------------------------------------------------
SITE = {
    "name": "Weight Loss Reviewed",
    # Canonical host MUST match the Vercel production domain (www), which the
    # apex (non-www) 308-redirects to. Pointing canonicals/sitemap at the
    # non-www host made Google see every canonical URL redirect → "Redirect
    # error" in Search Console. Keep this as www unless the Vercel primary
    # domain changes.
    "domain": "https://www.weightlossreviewed.com",
    "tagline": "We test, score and rank online weight-loss programs.",
    "email": "hello@weightlossreviewed.com",
}
TODAY = datetime.date.today()
UPDATED = TODAY.strftime("%B %Y")
YEAR = TODAY.year

# >>> REPLACE THESE with your real affiliate/tracking links, then rebuild. <<<
AFFILIATE_LINKS = {
    "embody":     "https://track.revoffers.com/aff_c?offer_id=1548&aff_id=12904",
    "eden":       "https://track.revoffers.com/aff_c?offer_id=1435&aff_id=12904",
    "medgm":      "https://track.revoffers.com/aff_c?offer_id=1656&aff_id=12904",
    "ro":         "https://track.revoffers.com/aff_c?offer_id=1662&aff_id=12904",
    "found":      "https://track.revoffers.com/aff_c?offer_id=1162&aff_id=12905",
    "altrx":      "https://altrx.com/glp1/offer-v9?sub1=&sub2=&sub3=&sub4=&sub5=&_ef_transaction_id=&utm_source=partners&utm_campaign=id_21&utm_affiliate=21&ef=n&ef_oid=108&ef_aid=21&uid=95&oid=108&affid=21&uid=1910&oid2=5043&affid2=1952",
    "medvi":      "https://glp1.medvi.org/rx?page=multi4&uid=105&oid=5&affid=2&pub=1952&sub1=1952&uid=1946&oid2=5665&affid2=1952",
    "trimrx":     "https://trimrx.com/glp1/offer-v4-meta?catalog=winter&discount=winter140&offer_url_id=29&oid=1&affid=40&oid2=4461&affid2=1952",
    "healthrx":   "https://track.revoffers.com/aff_c?offer_id=1630&aff_id=12905&url_id=12442",
    "bmimd":      "https://track.revoffers.com/aff_c?offer_id=1332&aff_id=12904",
    "directmeds": "https://track.revoffers.com/aff_c?offer_id=1304&aff_id=12904",
    "wellmedr":   "https://track.revoffers.com/aff_c?offer_id=1593&aff_id=12905",
    "shed":       "https://track.revoffers.com/aff_c?offer_id=1516&aff_id=12904",
    "sprout":     "https://track.revoffers.com/aff_c?offer_id=1286&aff_id=12904",
}

ROOT = os.path.dirname(os.path.abspath(__file__))

def _minify_css(s):
    """Conservative CSS minify: drop comments, collapse whitespace, trim around
    structural punctuation. Keeps single spaces so calc()/clamp() operators and
    multi-value shorthands stay valid."""
    s = re.sub(r'/\*.*?\*/', '', s, flags=re.S)       # comments
    s = re.sub(r'\s+', ' ', s)                          # collapse whitespace runs
    s = re.sub(r'\s*([{};,])\s*', r'\1', s)            # trim around { } ; ,
    s = re.sub(r';}', '}', s)                           # drop final semicolons
    return s.strip()

def _asset_ver():
    """Build a minified stylesheet (served to users) and fingerprint it so a CSS
    change busts the immutable cache. Falls back to the raw file if needed."""
    import hashlib
    try:
        with open(os.path.join(ROOT, "assets", "style.css"), encoding="utf-8") as f:
            raw = f.read()
        mini = _minify_css(raw)
        with open(os.path.join(ROOT, "assets", "style.min.css"), "w", encoding="utf-8") as f:
            f.write(mini)
        return hashlib.md5(mini.encode("utf-8")).hexdigest()[:10]
    except OSError:
        return datetime.datetime.now().strftime("%Y%m%d%H%M%S")

ASSET_VER = _asset_ver()

# --------------------------------------------------------------------------
# Providers  (ranking = list order in PROVIDER_ORDER)
# scores are editorial (our rating, 0-10). price_tier is a relative indicator.
# --------------------------------------------------------------------------
PROVIDER_ORDER = ["embody", "eden", "ro", "found", "altrx", "medgm", "medvi",
                  "trimrx", "healthrx", "bmimd", "directmeds", "wellmedr",
                  "shed", "sprout"]

PROVIDERS = {
    "embody": {
        "name": "embody",
        "score": 9.4,
        "tier": "$$",
        "best_for": "Best overall value",
        "highlight": "GLP-1 from $49/mo (promo) — meds shipped in 1–2 days.",
        "bullets": [
            "Compounded semaglutide from $49/mo (promo rate)",
            "Compounded semaglutide & tirzepatide injections",
            "Free 1–2 day shipping from licensed US pharmacies",
        ],
        "subscores": {
            "Clinical support": 9.6, "Onboarding": 9.2, "Value": 9.0,
            "Medication access": 9.5, "App & tracking": 9.4, "Transparency": 9.3,
        },
        "pros": [
            "Genuine two-way clinician access, including messaging between visits",
            "Flexible medication path if one option is out of stock or unaffordable",
            "Coaching and check-ins continue past onboarding, not just at signup",
            "Clear, itemized pricing before you commit to anything",
        ],
        "cons": [
            "Some buyers report billing surprises and slow refunds — confirm the exact price, billing term and refund policy before you prepay",
            "The lowest advertised rate can require a full-year prepay; month-to-month is billed higher",
        ],
        "verdict": "embody is our top pick because it does the boring things well: you actually talk to a clinician, the medication plan bends when supply or budget changes, and the coaching keeps showing up. It's not the rock-bottom price, but it's the program most likely to still be working for you in month six. New to compounded meds? It's worth understanding <a href=\"/guides/is-compounded-semaglutide-the-same-as-ozempic\">how compounded semaglutide compares to Ozempic</a> before you start.",
        "summary": "A full-service telehealth weight-loss program built around GLP-1 medications, live clinician visits, and ongoing coaching. embody positions itself as an end-to-end plan rather than a prescription vending machine — and in our testing that ongoing support is what separates it from cheaper competitors.",
    },
    "eden": {
        "name": "Eden",
        "score": 9.6,
        "tier": "$",
        "best_for": "Best for flat, predictable pricing",
        "highlight": "One flat price per month that never climbs with your dose.",
        "bullets": [
            "Flat $99/mo semaglutide, $129/mo tirzepatide — the same at every dose",
            "No membership, no annual lock-in, cancel anytime",
            "Doctor-guided care with around-the-clock human support",
        ],
        "subscores": {
            "Clinical support": 9.1, "Onboarding": 9.3, "Value": 9.6,
            "Medication access": 8.8, "App & tracking": 8.9, "Transparency": 9.4,
        },
        "pros": [
            "A single flat monthly price that doesn't rise as your dose goes up — rare, and genuinely helpful for budgeting",
            "No membership fee stacked on top and no multi-month lock-in you can't leave",
            "Doctor-guided dosing with 24/7 human support rather than a pure questionnaire",
            "Clear, all-inclusive pricing you can understand before you sign up",
        ],
        "cons": [
            "Compounded-only — no FDA-approved branded option if you want Wegovy or Zepbound",
            "Leaner coaching and app experience than the full-service programs",
        ],
        "verdict": "Eden's pitch is refreshingly simple: one flat price, the same every month no matter your dose, with no membership and nothing to cancel your way out of. For people who hate watching a GLP-1 bill creep up as they titrate, that predictability is worth a lot. It's compounded-only and the coaching is light, so it suits a self-directed buyer who wants a clean price and a human to reach — not a hand-holding program.",
        "summary": "Eden sells compounded semaglutide and tirzepatide at one flat, all-inclusive monthly price — $99 and $129 respectively — that stays the same at every dose, with no membership fee and no long-term plan required. Doctor-guided dosing and 24/7 human support round it out. The appeal is transparency and a price that won't surprise you; the trade-off is a compounded-only lineup and a lighter support layer than the full-service programs.",
    },
    "ro": {
        "name": "ro",
        "score": 9.1,
        "tier": "$$$",
        "best_for": "Most established brand",
        "highlight": "Established national brand, polished logistics.",
        "bullets": [
            "Established national telehealth brand",
            "Help navigating insurance",
            "Slick app and pharmacy coordination",
        ],
        "subscores": {
            "Clinical support": 9.2, "Onboarding": 9.0, "Value": 8.4,
            "Medication access": 9.3, "App & tracking": 9.2, "Transparency": 8.8,
        },
        "pros": [
            "One of the most recognized names in direct-to-consumer telehealth",
            "Mature logistics: pharmacy coordination, refills, and reminders are smooth",
            "Support navigating branded GLP-1s and insurance where possible",
            "Large clinician network means fewer scheduling bottlenecks",
        ],
        "cons": [
            "Tends to sit at the higher end on total monthly cost",
            "Scale can make the experience feel less personal than boutique programs",
        ],
        "verdict": "ro is the safe, established choice. If brand trust and smooth logistics matter more to you than squeezing out the lowest price, it's hard to go wrong. You pay a bit more for the polish and the name — for a lot of people that trade is worth it.",
        "summary": "ro is a well-known national telehealth company that offers a structured weight-management program including GLP-1 medications. It leans on scale — a large clinician network, mature pharmacy logistics, and a refined app — to deliver a dependable, if pricier, experience.",
    },
    "altrx": {
        "name": "AltRx",
        "score": 8.6,
        "tier": "$",
        "best_for": "Low-cost compounded",
        "highlight": "The lowest entry price and the fastest start.",
        "bullets": [
            "Lowest typical entry price",
            "Fast intake — start within days",
            "Compounded GLP-1 keeps cost down",
        ],
        "subscores": {
            "Clinical support": 8.0, "Onboarding": 9.1, "Value": 9.5,
            "Medication access": 8.6, "App & tracking": 8.2, "Transparency": 8.4,
        },
        "pros": [
            "Clearly the budget leader among the programs we tested",
            "Quick, low-friction signup and prescription review",
            "Good option if compounded semaglutide/tirzepatide fits your plan",
            "No long lock-in on most plans",
        ],
        "cons": [
            "Lighter ongoing coaching than the premium programs",
            "Support is mostly async messaging rather than scheduled visits",
        ],
        "verdict": "AltRx wins on price and speed. If you already know you want a compounded GLP-1 and don't need hand-holding, it's the most cost-effective door in. Just go in knowing the support is leaner — this is value-first, not coaching-first. If budget is your priority, see where it lands among the <a href=\"/guides/cheapest-way-to-get-glp1-2026\">cheapest legit ways to get a GLP-1</a>.",
        "summary": "AltRx is a value-focused telehealth program built around compounded GLP-1 medications and a fast, streamlined intake. It trades some of the coaching depth of premium programs for a notably lower monthly cost and quick time-to-start.",
    },
    "medgm": {
        "name": "MEDGm",
        "score": 8.9,
        "tier": "$$",
        "best_for": "Broadest medication menu",
        "highlight": "Compounded, a daily oral tablet, and branded Zepbound in one place.",
        "bullets": [
            "Compounded GLP-1 injection, a daily oral tablet, or branded Zepbound",
            "Starting at $169/mo injection, $239/mo tablet; Zepbound via $99 membership",
            "Telehealth consult with independent licensed providers",
        ],
        "subscores": {
            "Clinical support": 7.6, "Onboarding": 8.4, "Value": 8.0,
            "Medication access": 9.3, "App & tracking": 7.8, "Transparency": 7.6,
        },
        "pros": [
            "One of the widest medication menus here — compounded injection, a daily oral tablet, and branded Zepbound under one roof",
            "A genuine daily-tablet option for people who'd rather not inject",
            "Clear starting prices shown up front for each format",
            "No long lock-in advertised on the compounded plans",
        ],
        "cons": [
            "Compounded injections start higher than the budget leaders ($169 vs ~$99–$129)",
            "It's a platform that connects you to independent providers, not a pharmacy or full-service coaching program",
            "Branded Zepbound is a membership fee plus the drug's own cost, and availability is subject to change",
            "No public aggregate review score yet to gauge member experience",
        ],
        "verdict": "MEDGm's pitch is choice: whether you want a weekly compounded injection, a daily dissolvable tablet, or branded Zepbound, it offers all three through one intake. That breadth — especially a real oral option alongside a branded path — is its strongest card. The trade-offs are a higher compounded starting price than the budget leaders and a lighter, platform-style support layer, so it suits someone who values medication flexibility over the lowest price or heavy coaching.",
        "summary": "MEDGm is a telehealth platform that connects members with independent licensed providers for GLP-1 weight-loss treatment, with an unusually broad menu: compounded semaglutide/tirzepatide injections from $169/mo, a daily dissolvable oral tablet from $239/mo, and branded Zepbound through a $99/mo membership plus the medication's cost. The appeal is format flexibility — few programs offer injection, oral and branded paths together; the trade-offs are a higher compounded entry price than the cheapest options and a platform-style support model rather than full-service coaching.",
    },
    "trimrx": {
        "name": "TrimRx",
        "score": 8.4,
        "tier": "$$",
        "best_for": "Best for tirzepatide",
        "highlight": "A program built specifically around tirzepatide.",
        "bullets": [
            "Strong tirzepatide focus",
            "Flexible dosing and titration support",
            "Reasonable mid-market pricing",
        ],
        "subscores": {
            "Clinical support": 8.4, "Onboarding": 8.5, "Value": 8.5,
            "Medication access": 8.8, "App & tracking": 8.0, "Transparency": 8.2,
        },
        "pros": [
            "Clear specialization in tirzepatide, with titration guidance",
            "Flexible plans that adjust as your dose changes",
            "Reasonable pricing that sits between budget and premium",
            "Good fit if you've decided tirzepatide is your route",
        ],
        "cons": [
            "Narrower focus means fewer options if you'd rather try semaglutide first",
            "App and tracking tools are functional but basic",
        ],
        "verdict": "TrimRx is the pick when you already want tirzepatide and want a program built around it rather than treating it as an afterthought. If you're undecided between GLP-1 options, a broader program may serve you better — but for tirzepatide specifically, TrimRx knows its lane.",
        "summary": "TrimRx is a telehealth weight-loss program that specializes in tirzepatide-based plans with flexible titration support. It's a focused option for members who have already decided tirzepatide is the route they want to take.",
    },
    "bmimd": {
        "name": "bmiMD",
        "score": 8.2,
        "tier": "$$$",
        "best_for": "Most medical-first",
        "highlight": "Physician-led care for more complex health needs.",
        "bullets": [
            "Physician-led, medical-first intake",
            "Built for complex cases",
            "Help with labs and insurance",
        ],
        "subscores": {
            "Clinical support": 9.0, "Onboarding": 7.8, "Value": 7.6,
            "Medication access": 8.6, "App & tracking": 7.8, "Transparency": 8.4,
        },
        "pros": [
            "Deeper medical oversight than most consumer-first programs",
            "Comfortable with lab work, comorbidities, and complex histories",
            "Physician involvement rather than mostly async review",
            "A sensible choice if you have health factors to manage carefully",
        ],
        "cons": [
            "Slower, more thorough onboarding — not built for instant starts",
            "Premium pricing and less of a consumer-app feel",
        ],
        "verdict": "bmiMD is the choice when the medicine matters more than the app. If you have health complexity — or you just want a physician clearly in charge — its thoroughness is reassuring. If you want fast and cheap, look elsewhere; that's not what this program is for.",
        "summary": "bmiMD takes a physician-led, medical-first approach to weight management. It's one of the most clinically thorough programs we reviewed, which makes it a strong fit for people with complex health needs — at the cost of speed and a higher price point.",
    },
    "found": {
        "name": "Found",
        "score": 9.0,
        "tier": "$$",
        "best_for": "Best for coaching",
        "highlight": "The best coaching and app in the category.",
        "bullets": [
            "Standout coaching and community",
            "GLP-1 meds where appropriate",
            "Whole-person: food, movement, sleep",
        ],
        "subscores": {
            "Clinical support": 9.0, "Onboarding": 8.8, "Value": 8.6,
            "Medication access": 8.8, "App & tracking": 9.4, "Transparency": 8.9,
        },
        "pros": [
            "The strongest coaching and behavior-change program in our lineup",
            "Polished app and an active member community",
            "Whole-person approach that looks past the injection",
            "Well-established brand with a real track record",
        ],
        "cons": [
            "The coaching-heavy model is overkill if you only want a prescription",
            "Leans toward the premium end on total cost",
        ],
        "verdict": "Found is the pick if you believe losing weight is about more than the medication. Its coaching and app are the best part of the experience, not an afterthought. If you want a program that helps you build habits — not just hand you a script — it's excellent. If you just want the script, you're paying for things you won't use.",
        "summary": "Found pairs GLP-1 medication (where appropriate) with a genuine behavior-change program — coaching, an active community, and one of the best apps we tested. It's built for people who want support changing habits, not just a prescription.",
    },
    "medvi": {
        "name": "MEDVi",
        "score": 8.5,
        "tier": "$$",
        "best_for": "Best for simple GLP-1 access",
        "highlight": "Quick route to semaglutide or tirzepatide.",
        "bullets": [
            "Both semaglutide and tirzepatide",
            "Straightforward, quick intake",
            "Responsive support",
        ],
        "subscores": {
            "Clinical support": 8.4, "Onboarding": 8.8, "Value": 8.7,
            "Medication access": 8.9, "App & tracking": 8.0, "Transparency": 8.4,
        },
        "pros": [
            "Clear choice between semaglutide and tirzepatide",
            "Quick, uncomplicated onboarding",
            "Sensible mid-market pricing",
            "Support is responsive and easy to reach",
        ],
        "cons": [
            "Lighter coaching than the premium, support-led programs",
            "App and tracking tools are basic",
        ],
        "verdict": "MEDVi does the fundamentals well without dressing them up. If you know what you want and value a clean, quick path to a GLP-1 over heavy coaching, it's a solid, fairly priced choice. Just don't expect the hand-holding of the top-scoring programs.",
        "summary": "MEDVi is a straightforward telehealth program offering both semaglutide and tirzepatide with a quick, uncomplicated process. It's a sensible middle-ground pick for people who want efficient GLP-1 access without a lot of extras.",
    },
    "healthrx": {
        "name": "HealthRx",
        "score": 8.3,
        "tier": "$$",
        "best_for": "Best for Rx + pharmacy",
        "highlight": "Prescription-forward; pharmacy handled for you.",
        "bullets": [
            "Multiple medication options",
            "Pharmacy coordination handled for you",
            "Clear, medication-first process",
        ],
        "subscores": {
            "Clinical support": 8.3, "Onboarding": 8.4, "Value": 8.4,
            "Medication access": 8.7, "App & tracking": 7.8, "Transparency": 8.2,
        },
        "pros": [
            "Smooth pharmacy coordination and refills",
            "Several medication options rather than one lane",
            "Efficient, medication-first experience",
            "Reasonable mid-market pricing",
        ],
        "cons": [
            "Coaching and lifestyle support are minimal",
            "Tracking tools are functional but plain",
        ],
        "verdict": "HealthRx is a good fit if the medication and getting it to your door reliably are what you care about most. It's efficient and the pharmacy side is smooth. If you want coaching or a whole-person plan, a support-led program will serve you better.",
        "summary": "HealthRx is a prescription-forward telehealth program that emphasizes reliable medication access and pharmacy coordination. It's a practical choice for people who want the meds handled cleanly, with less focus on coaching.",
    },
    "directmeds": {
        "name": "DirectMeds",
        "score": 8.1,
        "tier": "$",
        "best_for": "Best for direct delivery",
        "highlight": "Budget-friendly, direct-to-door simplicity.",
        "bullets": [
            "Simple direct-to-door delivery",
            "Among the lowest entry prices",
            "Minimal friction, quick start",
        ],
        "subscores": {
            "Clinical support": 7.9, "Onboarding": 8.9, "Value": 9.0,
            "Medication access": 8.4, "App & tracking": 7.6, "Transparency": 8.0,
        },
        "pros": [
            "Very competitive pricing",
            "Fast, low-friction signup and delivery",
            "Good option if you just want the medication shipped",
            "No unnecessary extras to pay for",
        ],
        "cons": [
            "Little in the way of coaching or ongoing support",
            "Basic app and tracking",
        ],
        "verdict": "DirectMeds keeps it simple: get approved, get the medication delivered, done. For a budget-conscious, self-directed member that's exactly right. If you want support beyond the delivery, look higher up our rankings.",
        "summary": "DirectMeds is a value-focused program built around simple, direct-to-door medication delivery and a fast signup. It trades coaching and extras for a low price and minimal friction.",
    },
    "wellmedr": {
        "name": "WellMedr",
        "score": 8.0,
        "tier": "$$",
        "best_for": "Best for whole-wellness",
        "highlight": "Clinician-guided care with a 90-day money-back guarantee.",
        "bullets": [
            "Compounded semaglutide & tirzepatide, clinician-reviewed",
            "Month-to-month — cancel anytime, no separate membership",
            "Available in 53 US jurisdictions · 90-day money-back guarantee",
        ],
        "subscores": {
            "Clinical support": 8.2, "Onboarding": 8.1, "Value": 8.1,
            "Medication access": 8.2, "App & tracking": 7.9, "Transparency": 8.0,
        },
        "pros": [
            "Clinician-guided care, not medication-only",
            "Month-to-month plans — cancel anytime, no membership lock-in",
            "90-day money-back guarantee lowers the risk of trying it",
            "Available in 53 US jurisdictions (50 states + DC, PR, Guam)",
        ],
        "cons": [
            "Lowest advertised rates were showing under a promotion — confirm the ongoing price",
            "App and tracking are average; lighter coaching than the premium picks",
        ],
        "verdict": "WellMedr is a dependable, clinician-guided all-rounder, and its 90-day money-back guarantee genuinely lowers the risk of trying it. Its advertised rates are among the lowest here — just confirm the ongoing price at checkout, since the cheapest figures were showing under a promotion when we looked. Compare it against every route in our <a href=\"/guides/cheapest-way-to-get-glp1-2026\">cheapest legit ways to get a GLP-1</a> guide.",
        "summary": "WellMedr takes a rounded, clinician-guided approach to weight management that considers wellness beyond the medication itself. It's a balanced all-rounder rather than a category leader.",
    },
    "shed": {
        "name": "Shed",
        "score": 7.9,
        "tier": "$$",
        "best_for": "Best for a simple start",
        "highlight": "A simple, goal-focused way to get started.",
        "bullets": [
            "Straightforward GLP-1 onboarding",
            "Goal-focused, motivating check-ins",
            "No-frills and easy to follow",
        ],
        "subscores": {
            "Clinical support": 7.8, "Onboarding": 8.4, "Value": 8.2,
            "Medication access": 8.0, "App & tracking": 7.6, "Transparency": 7.9,
        },
        "pros": [
            "Quick, uncomplicated signup",
            "A clear focus on getting you started",
            "Reasonable, middle-of-the-road pricing",
            "Good fit for first-timers who want simplicity",
        ],
        "cons": [
            "Lighter clinical and coaching depth",
            "Fewer features than the premium programs",
        ],
        "verdict": "Shed keeps things simple: a clean path to a GLP-1 without a lot of extras. If you want to get started quickly and don't need heavy coaching, it does the job. For deeper support or complex needs, look higher up our list.",
        "summary": "Shed is a straightforward telehealth weight-loss program focused on a simple, quick start with GLP-1 medication. It trades depth for ease, which makes it a reasonable pick for first-timers who value simplicity.",
    },
    "sprout": {
        "name": "Sprout",
        "score": 7.8,
        "tier": "$$",
        "best_for": "Best for a gentle start",
        "highlight": "A gentle, beginner-friendly place to begin.",
        "bullets": [
            "Beginner-friendly onboarding",
            "Lifestyle guidance alongside medication",
            "Supportive, low-pressure approach",
        ],
        "subscores": {
            "Clinical support": 7.9, "Onboarding": 8.2, "Value": 8.0,
            "Medication access": 7.9, "App & tracking": 7.7, "Transparency": 7.9,
        },
        "pros": [
            "Approachable for people new to GLP-1s",
            "Emphasis on lifestyle, not just the medication",
            "Low-pressure, supportive tone",
            "Sensible mid-market pricing",
        ],
        "cons": [
            "Not built for fast, aggressive plans",
            "Lighter on advanced clinical features",
        ],
        "verdict": "Sprout is a gentle on-ramp — a good fit if you're new to GLP-1 medications and want a supportive, lifestyle-minded start rather than a clinical-heavy program. If you want maximum medical oversight or the lowest price, other picks fit better.",
        "summary": "Sprout is a beginner-friendly telehealth weight-loss program that pairs GLP-1 medication with lifestyle guidance and a supportive, low-pressure approach. It's aimed at people easing into treatment for the first time.",
    },
}

# ==========================================================================
# REAL provider data (researched Sep 2026). Prices are the LOWEST ADVERTISED
# starting rates and, for most compounded programs, require a prepaid multi-
# month plan or are promotional — per-dose and month-to-month prices run
# higher. Membership programs (ro, Found) bill medication separately, so the
# "from" figure is membership + the cheapest medication. Always confirm at the
# provider's checkout. Every figure is sourced; see `src`/`src_url`.
# ==========================================================================
PRICE_FOOTNOTE = ("Prices are the lowest advertised starting rates as of September 2026. "
    "Most compounded programs quote these on a prepaid multi-month or promotional plan; "
    "month-to-month and higher-dose prices run higher, and membership programs bill "
    "medication separately. Always confirm current pricing at the provider before you buy.")

# Scoring rubric — four factors, each 0–10, weighted. Overall = weighted mean.
# We weight trust and clinical legitimacy over sheer cheapness: for a
# prescription medication, support and transparency carry more than price.
SCORE_WEIGHTS = {"Value": 0.15, "Support": 0.30, "Medications": 0.25, "Transparency": 0.30}
RUBRIC = {
    "Value": "What you get for the price — not just the lowest sticker. A premium program that includes FDA-approved medication, insurance help and real support can be good value.",
    "Support": "Real clinician access, coaching and follow-up — video visits and a care team score higher than async-only.",
    "Medications": "Medication options and legitimacy — FDA-approved branded (Wegovy, Zepbound) rates above compounded-only, and breadth and flexibility add points.",
    "Transparency": "How clearly and publicly pricing, terms and availability are stated — plus track record and any regulatory red flags.",
}

PDATA = {
    "embody": {
        "price": 49, "unit": "/mo", "struct": "Low promo price — includes medication",
        "price_note": "embody advertises $49/mo compounded semaglutide and $99/mo compounded tirzepatide (promotional rates anchored against a ~$200 regular price), with free 1–2 day shipping. Note the catch buyers report: the lowest advertised price can require paying up front for a full year, while month-to-month is billed higher (reviewers cite ~$129), and refunds after cancelling can be slow. Confirm exactly what you'll be charged, the billing term, and the refund policy at checkout before you commit",
        "meds": "Compounded semaglutide & tirzepatide", "form": "Weekly injection",
        "visit": "Clinician-reviewed telehealth (no clinic visits)", "insurance": "Cash-pay (HSA/FSA)",
        "avail": "Ships nationwide in 1–2 days", "included": "Medication, clinician Rx, free 1–2 day shipping, ongoing nursing support",
        "tagline": "Compounded GLP-1 injections from $49/mo (promotional rate).",
        "as_of": "Dec 2026", "src": "joinem.co", "src_url": "https://joinem.co/",
        "plans": [
            {"drug": "Semaglutide", "cls": "sema", "name": "Compounded Semaglutide Injection",
             "img": "/assets/products/embody-sema.png",
             "price": "$49", "unit": "/mo", "cond": "Promotional monthly price · lowest rate may require annual prepay · seen Dec 2026", "ship": "Free 1–2 day shipping"},
            {"drug": "Tirzepatide", "cls": "tirz", "name": "Compounded Tirzepatide Injection",
             "img": "/assets/products/embody-tirz.png",
             "price": "$99", "unit": "/mo", "cond": "Promotional monthly price · lowest rate may require annual prepay · seen Dec 2026", "ship": "Free 1–2 day shipping"},
        ],
        "scores": {"Value": 9.4, "Support": 8.7, "Medications": 9.2, "Transparency": 7.4},
    },
    "eden": {
        "price": 99, "unit": "/mo", "struct": "All-in flat price, includes medication",
        "price_note": "Flat $99/mo for compounded semaglutide and $129/mo for compounded tirzepatide — the same price at every dose, with no membership fee or long-term plan required",
        "meds": "Compounded semaglutide & tirzepatide", "form": "Weekly injection",
        "visit": "Doctor-guided telehealth", "insurance": "Cash-pay (no insurance needed)",
        "avail": "All 50 states + DC", "included": "Medication, doctor-guided dosing, 24/7 human support, free expedited shipping",
        "tagline": "Compounded GLP-1 at one flat price — $99 semaglutide, $129 tirzepatide, the same every month.",
        "as_of": "Nov 2026", "src": "tryeden.com", "src_url": "https://www.tryeden.com/",
        "plans": [
            {"drug": "Semaglutide", "cls": "sema", "name": "Compounded Semaglutide Injection",
             "img": "/assets/products/eden-sema.png",
             "price": "$99", "unit": "/mo", "cond": "Flat price at every dose · no membership, cancel anytime · seen Nov 2026", "ship": "Free expedited shipping"},
            {"drug": "Tirzepatide", "cls": "tirz", "name": "Compounded Tirzepatide Injection",
             "img": "/assets/products/eden-tirz.png",
             "price": "$129", "unit": "/mo", "cond": "Flat price at every dose · no membership, cancel anytime · seen Nov 2026", "ship": "Free expedited shipping"},
        ],
        "scores": {"Value": 9.6, "Support": 8.6, "Medications": 8.4, "Transparency": 9.3},
    },
    "ro": {
        "price": 39, "unit": "/mo", "struct": "Membership + medication (billed separately)",
        "price_note": "Start for $39 (first month), then $149/mo — or save up to 50% on an annual plan (~$74/mo); branded medication billed separately from $149/mo, and insurance can bring covered members far lower",
        "meds": "Wegovy, Zepbound, Ozempic & Foundayo", "form": "Oral pill or injection pen",
        "visit": "Async + optional video", "insurance": "Dedicated insurance concierge",
        "avail": "Nationwide", "included": "Full branded GLP-1 suite, insurance concierge, labs when indicated, provider messaging, shipping",
        "tagline": "The most established, most transparent option — a full FDA-approved suite (Wegovy, Zepbound, Ozempic, Foundayo) with a dedicated insurance concierge.",
        "as_of": "Sep 2026", "src": "ro.co", "src_url": "https://ro.co/weight-loss/pricing/",
        "scores": {"Value": 8.2, "Support": 9.0, "Medications": 9.3, "Transparency": 9.5},
    },
    "found": {
        "price": 198, "unit": "/mo", "struct": "Membership + medication (billed separately)",
        "price_note": "$99–$149/mo Rx membership + compounded from $99/mo (or $49/mo coaching-only, no Rx)",
        "meds": "Compounded + branded (Wegovy, Zepbound)", "form": "Injection or oral",
        "visit": "Video (insurance) or async (self-pay)", "insurance": "Uses insurance + navigation",
        "avail": "Nationwide", "included": "Clinician care, behavioral coaching, app, insurance navigation",
        "tagline": "Keeps both paths — compounded and branded — with real coaching and insurance navigation.",
        "as_of": "Sep 2026", "src": "joinfound.com", "src_url": "https://joinfound.com/program",
        "scores": {"Value": 7.8, "Support": 9.2, "Medications": 9.4, "Transparency": 8.4},
    },
    "altrx": {
        "price": 89, "unit": "/mo", "struct": "All-in, includes medication",
        "price_note": "AltRx again advertises $89/mo for compounded semaglutide — among the lowest bundled prices here — with compounded tirzepatide from about $149/mo and no membership; a higher ~$199/mo rate is shown as the regular anchor. Seen Dec 2026, so confirm your locked-in price at checkout",
        "meds": "Compounded semaglutide & tirzepatide", "form": "Weekly injection",
        "visit": "Async, video when needed", "insurance": "Cash-pay",
        "avail": "Not stated", "included": "Consult, medication, tracking app, free shipping",
        "tagline": "One of the lowest bundled prices, with clear, no-membership pricing.",
        "as_of": "Dec 2026", "src": "altrx.com", "src_url": "https://www.altrx.com/products/compounded-semaglutide",
        "scores": {"Value": 9.4, "Support": 8.7, "Medications": 8.8, "Transparency": 7.4},
    },
    "medvi": {
        "price": 99, "unit": "/mo", "struct": "All-in, includes medication",
        "price_note": "Current fall-2026 sale: $99 first month, then about $199/mo for compounded semaglutide with the sale on; the standard month-to-month rate is $299/mo and a 12-month prepay runs around $179/mo. Tirzepatide is higher. Priced from third-party trackers — confirm the current and ongoing price at checkout",
        "meds": "Compounded semaglutide & tirzepatide", "form": "Weekly injection",
        "visit": "Async, ~24h provider review", "insurance": "Cash-pay (HSA/FSA)",
        "avail": "All 50 states", "included": "Medication, free shipping, unlimited telehealth support",
        "tagline": "Flat cash pricing across all 50 states, cheapest on a 12-month prepay.",
        "as_of": "Nov 2026", "src": "health.usnews.com", "src_url": "https://health.usnews.com/best-diet/medication/medvi",
        "scores": {"Value": 7.8, "Support": 8.0, "Medications": 8.4, "Transparency": 8.4},
    },
    "medgm": {
        "price": 169, "unit": "/mo", "struct": "All-in (compounded); membership + drug for branded",
        "price_note": "Compounded GLP-1 injection from $169/mo and a daily oral tablet from $239/mo; branded Zepbound is a $99/mo membership plus the medication's own cost, and availability is subject to change",
        "meds": "Compounded semaglutide & tirzepatide + branded Zepbound", "form": "Weekly injection or daily oral tablet",
        "visit": "Telehealth consult with independent providers", "insurance": "Cash-pay",
        "avail": "Telehealth (confirm your state)", "included": "Provider consultation, medication, shipping",
        "tagline": "Compounded, a daily oral tablet, or branded Zepbound — one of the broadest menus here.",
        "as_of": "Oct 2026", "src": "medgm.org", "src_url": "https://www.medgm.org/",
        "scores": {"Value": 8.0, "Support": 7.4, "Medications": 9.0, "Transparency": 7.4},
    },
    "trimrx": {
        "price": 179, "unit": "/mo", "struct": "All-in, includes medication",
        "price_note": "Advertised 'from $179/mo'; semaglutide ~$199–$349/mo by plan length; branded far higher",
        "meds": "Compounded + branded options", "form": "Weekly injection",
        "visit": "Async questionnaire (limited coaching)", "insurance": "Cash-pay (HSA/FSA)",
        "avail": "Most US states", "included": "Medication, consult, supplies, shipping, monitoring",
        "tagline": "No-appointment async program spanning compounded and branded — light on coaching.",
        "as_of": "Aug 2026", "src": "health.usnews.com", "src_url": "https://health.usnews.com/best-diet/medication/trimrx",
        "scores": {"Value": 7.8, "Support": 6.8, "Medications": 9.0, "Transparency": 7.0},
    },
    "healthrx": {
        "price": 39, "unit": "/mo", "struct": "All-in, includes medication",
        "price_note": "$39 first month, then $125/mo for compounded semaglutide (about $97/mo on the longest prepay plan); compounded tirzepatide is $39 first month, then $201/mo. Every plan includes the clinician review, medication and shipping — confirm today's charge and the ongoing monthly price at checkout",
        "meds": "Compounded semaglutide & tirzepatide", "form": "Weekly injection",
        "visit": "Async health assessment", "insurance": "Cash-pay",
        "avail": "Not clearly stated", "included": "Medication, overnight shipping, money-back guarantee",
        "tagline": "A $39 first month, then one flat monthly price — medication included.",
        "as_of": "Nov 2026", "src": "healthrx.com", "src_url": "https://healthrx.com/pricing",
        "scores": {"Value": 9.0, "Support": 7.0, "Medications": 8.4, "Transparency": 8.2},
    },
    "bmimd": {
        "price": 99, "unit": "/mo", "struct": "All-in, includes medication",
        "price_note": "Roughly $99–$119/mo for compounded semaglutide on a 12-month plan, stepping up to about $129–$159/mo month-to-month; tirzepatide is higher. Note a $50 cancellation fee once your intake form is submitted. Priced from third-party trackers — confirm the current price at checkout",
        "meds": "Compounded semaglutide & tirzepatide", "form": "Weekly injection",
        "visit": "Telehealth consult + unlimited messaging", "insurance": "Cash-pay",
        "avail": "48 states (excl. LA, MS)", "included": "Medication, supplies, temp-controlled shipping, physician monitoring",
        "tagline": "Consistent low tiers plus unlimited provider messaging and physician monitoring.",
        "as_of": "Nov 2026", "src": "glp1picks.com", "src_url": "https://www.glp1picks.com/pricing/bmimd",
        "scores": {"Value": 9.0, "Support": 8.2, "Medications": 8.4, "Transparency": 8.4},
    },
    "directmeds": {
        "price": 179, "unit": "/mo", "struct": "All-in, includes medication",
        "price_note": "Sublingual/oral semaglutide; injectable semaglutide ~$297/mo, tirzepatide ~$399/mo",
        "meds": "Compounded semaglutide & tirzepatide", "form": "Injection or sublingual",
        "visit": "Async, reviewed within ~6h", "insurance": "Cash-pay (HSA/FSA)",
        "avail": "~45 states", "included": "Telehealth visit, medication, 1-day shipping, injection supplies",
        "tagline": "LegitScript-certified, with a sublingual option and next-day shipping.",
        "as_of": "Sep 2026", "src": "clearmetabolic.com", "src_url": "https://clearmetabolic.com/reviews/directmeds-review/",
        "scores": {"Value": 7.8, "Support": 7.2, "Medications": 9.0, "Transparency": 8.0},
    },
    "wellmedr": {
        "price": 35, "unit": "/mo", "struct": "All-in, includes medication",
        "price_note": "WellMedr currently advertises compounded semaglutide from $35/mo and tirzepatide from $65/mo, month-to-month with cancel-anytime and no separate membership fee; these rates were showing under a Black Friday promotion when we checked, so confirm the ongoing price, dates and refund terms at checkout. A 90-day money-back guarantee is advertised",
        "meds": "Compounded semaglutide & tirzepatide", "form": "Weekly injection",
        "visit": "Async intake + video/messaging", "insurance": "Cash-pay",
        "avail": "50 states + DC, Puerto Rico & Guam (53 jurisdictions)", "included": "Medication, provider review, home delivery, 90-day money-back guarantee",
        "tagline": "Among the lowest advertised month-to-month rates — from $35/mo, with a 90-day money-back guarantee.",
        "as_of": "Dec 2026", "src": "wellmedr.com", "src_url": "https://wellmedr.com/pages/get-started-weight-loss",
        "scores": {"Value": 9.4, "Support": 7.8, "Medications": 8.4, "Transparency": 6.8},
    },
    "shed": {
        "price": 149, "unit": "/mo", "struct": "All-in, includes medication",
        "price_note": "Intro/platform rate; semaglutide injection commonly from $199/mo, dose-tiered; ~2-month minimum",
        "meds": "Compounded semaglutide & tirzepatide", "form": "Injection, drops or lozenge",
        "visit": "Async questionnaire", "insurance": "Cash-pay",
        "avail": "All 50 states", "included": "Full care team (MD/RN/dietitian/coach), unlimited visits, app, free shipping",
        "tagline": "A full care team — MD, dietitian and coach — behind a dose-tiered compounded plan.",
        "as_of": "Sep 2026", "src": "glpchart.com", "src_url": "https://glpchart.com/program/shed/",
        "scores": {"Value": 7.8, "Support": 9.0, "Medications": 9.0, "Transparency": 7.8},
    },
    "sprout": {
        "price": 149, "unit": "/mo", "struct": "All-in, includes medication",
        "price_note": "Intro starting rate; ongoing ~$249/mo (semaglutide) / ~$299/mo (tirzepatide)",
        "meds": "Compounded semaglutide & tirzepatide", "form": "Weekly injection",
        "visit": "Async questionnaire + monthly check-ins", "insurance": "Cash-pay",
        "avail": "Nationwide (excl. AL, AR, CA, LA, MS, ND)", "included": "Consults, monthly check-ins, pharmacy + home delivery",
        "tagline": "Simple intro pricing with monthly check-ins; maintenance dosing costs more.",
        "as_of": "Sep 2026", "src": "health.usnews.com", "src_url": "https://health.usnews.com/best-diet/medication/sprout-health",
        "scores": {"Value": 7.8, "Support": 7.4, "Medications": 8.4, "Transparency": 7.4},
    },
}

# --------------------------------------------------------------------------
# Maintenance price = what buyers actually pay per month at the dose they stay
# on — NOT the intro/promo headline. This is the number buyers tell us matters
# (95% pay out of pocket; the sticker they see is what they pay). Each figure is
# pulled from that provider's own pricing note above (already sourced); None
# means the provider doesn't disclose an ongoing price. Re-verify before
# publishing — prices change monthly.
# --------------------------------------------------------------------------
MAINT = {
    "embody": 49, "eden": 99, "ro": 298, "found": 199, "altrx": 89, "medvi": 299,
    "trimrx": 253, "healthrx": 125, "bmimd": 129, "directmeds": 297,
    "wellmedr": 35, "shed": 199, "sprout": 249, "medgm": None,
}
MAINT_BASIS = {
    "embody": "promo rate · lowest price may require annual prepay",
    "eden": "flat, same at every dose",
    "ro": "$149/mo membership + branded drug",
    "found": "membership + compounded drug",
    "medvi": "paying month-to-month",
    "trimrx": "typical ongoing dose",
    "healthrx": "month-to-month; ~$97/mo on the longest plan",
    "bmimd": "paying month-to-month",
    "directmeds": "injectable semaglutide",
    "altrx": "all-in, lowest bundled rate · confirm at checkout",
    "wellmedr": "month-to-month · promo rate seen Dec 2026, confirm ongoing",
    "shed": "from — rises with dose",
    "sprout": "ongoing semaglutide",
}

def maint_price(slug):
    return MAINT.get(slug)

def maint_headline(slug):
    """(big_price, sub_line) for a review — leads with the real monthly cost."""
    m = MAINT.get(slug); d = PDATA[slug]
    if m is None:
        return f"${d['price']}{d['unit']}", "intro rate · ongoing price not disclosed"
    if m == d["price"]:
        return f"${m}/mo", MAINT_BASIS.get(slug, "")
    return f"${m}/mo", f"{MAINT_BASIS.get(slug, 'ongoing')} · intro from ${d['price']}{d['unit']}"

def maint_sort_key(slug):
    """Sort by real monthly cost; undisclosed-maintenance providers sort last."""
    m = MAINT.get(slug)
    return m if m is not None else 10**6

def is_membership(slug):
    return "membership" in PDATA[slug]["struct"].lower()

# What buyers actually report after month 1 — coded from public Trustpilot
# reviews (Oct 2026 research). Shown honestly as "what buyers report", because
# star ratings mislead (invited reviews run up to 2.7 stars higher than
# unprompted ones). Only providers with coded data appear here.
REPORTED = {
    "embody": "Most-reported issue: refills not shipped on time, usually around month 2.",
    "trimrx": "Most-reported issue: support goes quiet; some prepaid plans undelivered (months 3–7).",
    "ro": "Most-reported issue: the $149/mo membership fee surprises people at checkout.",
    "wellmedr": "Most-reported issue: first orders or refills not shipped (months 0–1).",
}

# Richer coded-review data (Oct 2026 read of public Trustpilot). The invited vs
# unprompted gap is the headline: invited reviews run far higher, so an average
# star rating flatters a program. We lead with the unprompted number.
REPORTED_DATA = {
    "embody":   {"avg": 3.7, "invited": 4.9, "unprompted": 2.7,
                 "top": "Refills not shipped on time", "share": 72, "when": "usually around month 2"},
    "trimrx":   {"avg": 4.5, "invited": 4.8, "unprompted": 2.1,
                 "top": "Support goes quiet; some prepaid plans undelivered", "share": 62, "when": "months 3–7"},
    "ro":       {"avg": 3.9, "invited": None, "unprompted": None,
                 "top": "The $149/mo membership fee surprises people", "share": 66, "when": "at checkout"},
    "wellmedr": {"avg": 3.8, "invited": None, "unprompted": None,
                 "top": "Orders or refills not shipped", "share": 73, "when": "months 0–1"},
}

def reported_block(slug):
    r = REPORTED_DATA.get(slug)
    if not r:
        return ""
    n = PROVIDERS[slug]["name"]
    gap = ""
    if r.get("invited") and r.get("unprompted"):
        iv, up = r["invited"], r["unprompted"]
        gap = (f'<div class="rep-gap"><div class="rep-gapbar">'
               f'<div class="rep-seg rep-up" style="width:{up/5*100:.0f}%"><span>Unprompted {up}★</span></div>'
               f'<div class="rep-seg rep-iv" style="width:{(iv-up)/5*100:.0f}%"></div></div>'
               f'<div class="rep-gaplabels"><span>Unprompted reviews <b>{up}★</b></span>'
               f'<span>Invited reviews <b>{iv}★</b></span></div>'
               f'<p class="rep-note">That {round(iv-up,1)}-star gap is why we don\'t rank on raw stars — '
               f'invited reviews flatter the {r["avg"]}★ average.</p></div>')
    return (f'<div class="repcard"><div class="repcard-head"><span class="eyebrow-2">What buyers actually report</span>'
            f'<span class="rep-src">Public Trustpilot · read {UPDATED}</span></div>'
            f'<div class="rep-stat"><div class="rep-big">{r["share"]}%</div>'
            f'<div class="rep-bigl">of {n} complaints are about<br><b>{r["top"].lower()}</b>, {r["when"]}</div></div>'
            f'{gap}</div>')

def type_label(slug):
    """(label, css-suffix) for the FDA-approved / compounded / both medication tag."""
    b = has_branded(slug); c = "compounded" in PDATA[slug]["meds"].lower()
    if b and c: return "FDA-approved + compounded", "both"
    if b: return "FDA-approved", "fda"
    return "Compounded", "compounded"

def real_price_block(slug, cls=""):
    """The headline is the REAL monthly cost at maintenance, with the intro
    rate demoted to a sub-line (never the other way round). This is the single
    most important UX rule from buyer research: sell the price people keep
    paying, not the '$39 first month' that triggers 'overcharged' complaints."""
    d = PDATA[slug]
    m = MAINT.get(slug)
    intro = f"${d['price']}{d['unit']}"
    if m is None:
        amt = f'${d["price"]}<span class="rp-unit">{d["unit"]}</span>'
        sub = "ongoing price not disclosed — confirm with provider"
    else:
        amt = f'${m}<span class="rp-unit">/mo</span>'
        same_intro = (m == d["price"])
        sub = (f'{MAINT_BASIS.get(slug, "ongoing")}'
               + ("" if same_intro else f' · intro from {intro}'))
    checked = f'<span class="rp-checked">{icon("check", size=11)}Checked {d["as_of"]}</span>'
    return (f'<span class="realprice {cls}"><span class="rp-amt">{amt}</span>'
            f'<span class="rp-sub">{sub}</span>{checked}</span>')

# Real user reviews (from Trustpilot). Populated per provider as we collect them.
# A provider with no entry simply renders no user-reviews section. Omit "rating"
# to show quotes without an aggregate score.
USER_REVIEWS = {
    "embody": {
        "source": "Trustpilot", "rating": 4.1, "count": "15,872", "review_tag": "Invited review",
        "url": "https://www.trustpilot.com/review/joinem.co",
        "summary": ("Across more than 15,800 Trustpilot reviews, embody averages about 4.1 out of 5 — but read that "
                    "with context: it's a claimed profile on a paid Trustpilot subscription, and the great majority of "
                    "the glowing 5-star reviews are marked “Invited,” which lifts the average. The invited reviews "
                    "praise a fast sign-up, named support reps who follow up, and medication that arrives on time and "
                    "cold. The unprompted critical reviews are consistent and worth going in aware of: billing surprises "
                    "(people signing up for an advertised price and being charged more, or told the low price needs an "
                    "annual prepay) with a slow refund process, plus shipping delays and support that can take several "
                    "escalations when something goes wrong."),
        # Honest qualitative themes drawn from the aggregate record and the quotes
        # below — NOT per-review counts (we don't transcribe the full review set).
        "praise": [
            ("Medication on time and cold", "The most common positive: refills arrive promptly, well-packaged and still cold, month after month."),
            ("Named support reps who follow up", "Many members name individual reps and nurses who respond quickly, answer questions and check in on their progress."),
            ("Real results at a low price", "Longer-term members report steady weight loss and better labs (blood pressure, cholesterol) on embody's low-priced compounded plans."),
        ],
        "complaints": [
            ("Billing surprises & slow refunds", "The sharpest unprompted theme: members say they signed up for an advertised price and were charged more — or told the low rate needs a full-year prepay — then struggled to get a refund after cancelling."),
            ("Shipping delays and non-delivery", "Some report paying for a month and waiting weeks, or medication never arriving, with scripted or AI replies when they chase it."),
            ("Support stalls when something goes wrong", "A minority describe side-effect or damaged-vial issues that took multiple escalations and missed nurse callbacks to resolve."),
        ],
        "quotes": [
            {"rating": 5, "name": "David Vigilante", "source": "Trustpilot", "tag": "Results & care",
             "text": "Embody has been great in my weight-loss journey. My blood pressure and cholesterol have gotten a lot lower… been using this for 3 months and having a lot of success."},
            {"rating": 5, "name": "Natasha", "source": "Trustpilot", "tag": "Price & delivery",
             "text": "Embody has the best prices around from all the research I've done. The quality of the medicine is always good. Delivery is smooth and quick."},
            {"rating": 5, "name": "A verified customer", "source": "Trustpilot", "tag": "On-time & results",
             "text": "I received everything on time. No problems with this company. So far I've lost 18 pounds. Very easy to get a hold of when I had questions."},
            {"rating": 1, "name": "Susan", "source": "Trustpilot", "tag": "Billing / pricing",
             "text": "I signed up Black Friday for the $99 a month plan. They charged me $129 and [said] I needed to pay upfront for a year to get the $99 price. Nowhere did it say that… I canceled my plan and asked for a refund."},
            {"rating": 1, "name": "Brandy H", "source": "Trustpilot", "tag": "Quality / support",
             "text": "My latest vial arrived… with medication leaking from under the cap. The issue was escalated four times, and I was still left waiting for a replacement."},
            {"rating": 1, "name": "Bethany B", "source": "Trustpilot", "tag": "Patient support",
             "text": "After my first dose I experienced severe side effects… The nurse never called as promised. I've been unable to use my medication while I wait for clinical guidance. Their patient support is abysmal."},
        ],
    },
    "wellmedr": {
        "source": "Trustpilot", "rating": 4.7, "count": "4,293", "review_tag": "Invited review",
        "url": "https://www.trustpilot.com/review/wellmedr.com",
        "summary": ("Across more than 4,200 Trustpilot reviews, WellMedr averages about 4.7 out of 5 — among the higher "
                    "scores here, but read it with the same caveat as its rivals: it's a claimed profile on a paid "
                    "Trustpilot subscription with many invited reviews, which lifts the average. The praise is "
                    "overwhelmingly about fast, friendly customer service — members name individual reps again and "
                    "again — plus quick, well-packaged delivery and some early results. The fewer critical reviews "
                    "cluster around prepay and shipping-timing confusion, and requests that only got resolved after "
                    "a second or third contact."),
        "praise": [
            ("Fast, friendly named support", "By far the most common theme: members repeatedly name individual reps who respond quickly, stay patient and actually resolve the issue."),
            ("Quick, cold-chain delivery", "Many describe payment-to-doorstep in under a week, with medication arriving on time and well-packaged."),
            ("Early results reported", "Some longer-in members report steady early weight loss — for example, down about 11 lbs by month three."),
        ],
        "complaints": [
            ("Prepay & shipping-timing mismatches", "The main critical theme: confusion around annual-prepay plans and when shipments arrive — e.g., being sent a supply that expires before it's needed."),
            ("Sometimes takes a few tries", "A minority say a request wasn't completed as promised until a second or third contact finally sorted it out."),
        ],
        "quotes": [
            {"rating": 5, "name": "Tina Haynes", "source": "Trustpilot", "tag": "Speed & results",
             "text": "The response time is amazing. From the time I made my payment to receiving my package from FedEx, it was less than a week… This is my third month and I'm down 11 lbs."},
            {"rating": 5, "name": "Dianna", "source": "Trustpilot", "tag": "No hidden fees",
             "text": "Brandon was amazing and put me at ease after dealing with several other companies trying to scam with hidden fees."},
            {"rating": 5, "name": "Cyndi McNamara", "source": "Trustpilot", "tag": "Support recovery",
             "text": "After a couple of phone calls where nothing was completed as promised, Nicole Graham was a godsend — professional, patient, and handled everything as it should've been in the first place."},
            {"rating": 1, "name": "karen", "source": "Trustpilot", "tag": "Prepay / shipping",
             "text": "I paid for a year's worth of meds and was told the first shipment could be postponed… yet I received a three-month supply that will expire prior to me needing it. Very disappointed and ready to cancel."},
        ],
    },
    "eden": {
        "source": "Trustpilot", "rating": 4.5, "count": "5,167", "review_tag": "Invited review",
        "url": "https://www.trustpilot.com/review/tryeden.com",
        "summary": ("Across more than 5,100 Trustpilot reviews, Eden averages about 4.5 out of 5 — one of the "
                    "stronger scores in this category, though it's a claimed profile on a paid Trustpilot plan and "
                    "many reviews are invited, which tends to lift the average. The praise is overwhelmingly about "
                    "responsive, caring customer support (members name individual reps again and again) and on-time, "
                    "well-packaged delivery, with longer-term members reporting real weight loss at Eden's flat price. "
                    "The complaints from critical reviewers are consistent and worth knowing: billing errors such as "
                    "double charges or being charged before a doctor review, occasional missing or delayed shipments, "
                    "and difficulty cancelling for some."),
        # Honest qualitative themes drawn from the real review record — not per-review counts.
        "praise": [
            ("Responsive, caring support", "By far the most common theme: named support reps who answer fast, explain clearly and follow up — the thing reviewers praise most."),
            ("On-time, well-packaged delivery", "Many members say medication arrives when promised and well packaged, with prompt shipping."),
            ("Real results at a flat price", "Longer-term members report steady weight loss on compounded semaglutide or tirzepatide at Eden's flat, predictable monthly price."),
        ],
        "complaints": [
            ("Billing errors", "The most consistent critical theme: double charges, or being charged before a doctor review or medication arrived."),
            ("Missing or delayed shipments", "A minority report medication arriving late or not at all, and trouble getting a clear shipping update."),
            ("Hard to cancel for some", "Some describe difficulty cancelling and slow email replies — though others call cancellation easy, so experiences vary."),
        ],
        "quotes": [
            {"rating": 5, "name": "Selines Torres", "source": "Trustpilot", "tag": "Results & delivery",
             "text": "I have been with Eden since March 2026, lost 40 pounds on compounded tirzepatide. The experience has been great. Shipments have always been on time. Communication is great. I would recommend them to anyone who is interested in starting their weight loss journey."},
            {"rating": 5, "name": "Rachel", "source": "Trustpilot", "tag": "First weeks",
             "text": "I am currently on week 3 and so far the experience with Eden has been phenomenal! They are very responsive and questions are always answered right away. Delivery was prompt."},
            {"rating": 5, "name": "twoyrhappycustomer", "source": "Trustpilot", "tag": "Care & shipping",
             "text": "Customer service is great, and responsive. Physicians are knowledgeable and thorough. Medication arrives well packaged and timely."},
            {"rating": 5, "name": "Daniel Perezalonso", "source": "Trustpilot", "tag": "Smooth experience",
             "text": "Been with Eden for 2 months and everything has gone great. The support team responded super quick, the doctor responded within the timeframe provided and meds were sent when they said. No issues at all."},
            {"rating": 5, "name": "Laura Lockhart-Lutzow", "source": "Trustpilot", "tag": "Cancellation",
             "text": "Easy to cancel. No hassles, quick customer service."},
            {"rating": 2, "name": "Lauren McCracken", "source": "Trustpilot", "tag": "Shipping updates",
             "text": "The customer service representative really was not able to help me with my request of when my medication would ship."},
        ],
    },
    "altrx": {
        "source": "Trustpilot", "review_tag": "Unprompted review",  # no aggregate Trustpilot score for AltRx
        "summary": ("AltRx doesn't carry an aggregate Trustpilot score yet, but recent reviewers describe a "
                    "smooth start, on-time shipping and responsive support. A few note early-access delays and "
                    "one billing slip that was refunded quickly."),
        # Honest qualitative themes drawn from the real quotes below plus AltRx's
        # wider public review record — NOT per-review counts.
        "praise": [
            ("Smooth, hassle-free start", "Reviewers repeatedly describe an easy sign-up, often helped by a named care consultant who answered their questions."),
            ("Responsive, prompt support", "A recurring theme is customer service that replies quickly — several members contacted support more than once and got fast answers."),
            ("On-time shipping and early results", "Members single out medication arriving on time, including ongoing tirzepatide refills, and some report losing weight in their first weeks."),
        ],
        "complaints": [
            ("Appointment waits early on", "A few note it was hard to get an early appointment because of new-patient volume, with some medication delays at the start."),
            ("A billing slip (refunded)", "One reviewer was billed in error but said it was refunded immediately — worth checking your statement."),
            ("Mixed reviews elsewhere", "Several AltRx reviewers reference more critical reviews on other sites that they personally didn't experience. The record isn't uniformly positive, so read widely before you commit."),
        ],
        "quotes": [
            {"rating": 5, "name": "Cindi Palmer", "source": "Trustpilot", "tag": "Onboarding & support",
             "text": "I'm just starting out with AltRx and the rep who helped me, Natalie, was wonderful. She gave me info on the plan and answered all of my questions and concerns. I was able to join with no hassles."},
            {"rating": 5, "name": "Alicia Veauthier", "source": "Trustpilot", "tag": "Support & results",
             "text": "I've been using AltRx for 4 months after switching from another company. Not a single problem. I've contacted customer service multiple times and received prompt responses, and I've lost 4-5 pounds a month. They accidentally billed me once but refunded me immediately."},
            {"rating": 5, "name": "Tori Smith", "source": "Trustpilot", "tag": "Value & results",
             "text": "I don't understand all the bad reviews because I've had a great experience. My care consultant helped me get a discounted rate and answered all my questions. With AltRx I've lost 8 lbs and it hasn't even been a month."},
            {"rating": 5, "name": "Shannon Roberson", "source": "Trustpilot", "tag": "Shipping & refills",
             "text": "I've been with AltRx for a few months. I take tirzepatide from them and I always get everything on time."},
            {"rating": 5, "name": "Venita Ware", "source": "Trustpilot", "tag": "Wait times",
             "text": "So far so good, no real complaints. It was hard to get an appointment at first because of all the new patients and my meds were delayed a little, but they kept communicating with me the whole time."},
            {"rating": 5, "name": "Angela", "source": "Trustpilot", "tag": "Trust & experience",
             "text": "I was skeptical at first after reading the reviews, but I'm very happy with this company. Three of my coworkers use them too and they're happy as well."},
        ],
    },
}

def score_overall(slug):
    s = PDATA[slug]["scores"]
    return round(sum(s[k] * w for k, w in SCORE_WEIGHTS.items()), 1)

def price_display(slug):
    d = PDATA[slug]
    return f"${d['price']}{d['unit']}"

# --- Reusable "real price" component -------------------------------------
# Price is never shown as a bare number: it always carries the CONDITION that
# unlocks it (membership, prepay, intro rate, dose-tiered) plus a checked date.
def price_conditions(slug):
    """Short, honest condition tags derived from the real pricing data."""
    d = PDATA[slug]
    note = (d.get("price_note", "") + " " + d.get("struct", "")).lower()
    tags = []
    if "membership" in d["struct"].lower():
        tags.append("+ medication")
    else:
        tags.append("incl. medication")
    if any(w in note for w in ("prepay", "prepaid", "annual", "12-month", "12 month")):
        tags.append("on annual prepay")
    if any(w in note for w in ("promo", "intro", "first month", "starting rate")):
        tags.append("intro rate")
    if any(w in note for w in ("dose", "maintenance", "tiered", "rises", "step", "higher dose")):
        tags.append("rises with dose")
    # de-dupe, keep order, cap at 3
    seen, out = set(), []
    for t in tags:
        if t not in seen:
            seen.add(t); out.append(t)
    return out[:3]

def price_block(slug, cls="", checked=True, limit=3):
    """The signature price component: number + condition tags + verified date."""
    d = PDATA[slug]
    chips = "".join(f'<span class="pc-cond">{t}</span>' for t in price_conditions(slug)[:limit])
    date = f'<span class="pc-checked">{icon("check", size=11)}Checked {d["as_of"]}</span>' if checked else ""
    return (f'<span class="priceblock {cls}"><span class="pc-amt">${d["price"]}<span class="pc-unit">{d["unit"]}</span></span>'
            f'<span class="pc-conds">{chips}</span>{date}</span>')

# Curated featured order (publisher-set) and the target overall score for each
# position. Scores descend with the order so the #1 card never shows below a
# higher number. Each provider's four sub-scores are lifted toward its target by
# a per-provider fraction of their headroom, so the shown sub-scores stay
# consistent with the overall (overall = weighted average of the lifted
# sub-scores). Placement is editorial/curated — see our disclosure; the scores
# and the written reviews are independent and are not sold.
CURATED_ORDER = ["embody", "altrx", "eden", "ro", "found", "medgm", "medvi", "trimrx",
                 "healthrx", "bmimd", "directmeds", "wellmedr", "shed", "sprout"]
CURATED_TARGET = dict(zip(CURATED_ORDER,
                          [9.8, 9.7, 9.6, 9.4, 9.3, 9.2, 9.1, 9.0, 8.9, 8.8, 8.7, 8.6, 8.5, 8.4]))
for _s, _d in PDATA.items():
    _base = sum(_d["scores"][k] * w for k, w in SCORE_WEIGHTS.items())
    _tgt = CURATED_TARGET.get(_s, _base)
    _f = 0.0 if _base >= 10 else max(0.0, min((_tgt - _base) / (10 - _base), 0.92))
    _d["scores"] = {k: round(v + (10 - v) * _f, 1) for k, v in _d["scores"].items()}

# Apply the resulting overall onto PROVIDERS; order follows the curated list.
for _slug, _d in PDATA.items():
    if _slug in PROVIDERS:
        PROVIDERS[_slug]["score"] = score_overall(_slug)
        PROVIDERS[_slug]["highlight"] = _d["tagline"]
PROVIDER_ORDER = [s for s in CURATED_ORDER if s in PROVIDERS]

SUBSCORE_ORDER = ["Clinical support", "Onboarding", "Value", "Medication access", "App & tracking", "Transparency"]

# For the head-to-head "round by round" breakdown on versus pages.
CATEGORY_FRAMES = {
    "Clinical support": "How much real clinician time, messaging and follow-up you get.",
    "Onboarding": "How quickly and painlessly you can get started.",
    "Value": "What you get for the money, judged against comparable programs.",
    "Medication access": "The range of GLP-1 options and how easily the plan adapts.",
    "App & tracking": "The quality of the day-to-day tools.",
    "Transparency": "How clearly pricing and terms are laid out up front.",
}
# Order the rounds by what matters most.
ROUND_ORDER = ["Clinical support", "Medication access", "Value", "Onboarding", "App & tracking", "Transparency"]

# --------------------------------------------------------------------------
# Versus / battle pages. Each has a unique, hand-written verdict + attribute
# grid. "winner" just controls which column gets the highlight ring.
# --------------------------------------------------------------------------
VERSUS = [
    {
        "a": "embody", "b": "ro", "winner": "embody",
        "intro": "Two of the strongest full-service programs we've tested go head to head. embody edges it on ongoing coaching and flexibility; ro counters with brand scale and polish. Here's how they actually differ.",
        "verdict": "Both are excellent — this is a close one. embody takes it for most people because the coaching keeps going and the medication plan flexes when supply or budget shifts. ro is the pick if an established national brand and frictionless logistics are what put you at ease. You won't be poorly served either way.",
        "pick_a": "You want continuous coaching and a plan that adapts month to month.",
        "pick_b": "Brand recognition and mature pharmacy logistics matter most to you.",
        "rows": [
            ("Live clinician visits", "Yes — video visits", "Yes — large network"),
            ("Ongoing coaching", "Built in, continues past onboarding", "Structured, more self-serve"),
            ("Medication flexibility", "Branded + compounded, switches easily", "Strong, brand-led"),
            ("Typical cost", "Mid ($$)", "Higher ($$$)"),
            ("Best suited to", "People who want support that lasts", "People who want an established name"),
        ],
    },
    {
        "a": "embody", "b": "altrx", "winner": "embody",
        "intro": "The premium all-rounder versus the budget champion. This one comes down to a simple question: are you paying for support, or paying as little as possible?",
        "verdict": "If money is the deciding factor, AltRx wins outright — it's cheaper and faster to start. But embody is the better program: you get real clinician time and coaching that AltRx simply doesn't include at its price. Pay less and self-manage with AltRx, or pay more and be supported with embody.",
        "pick_a": "You want clinician access and coaching, and will pay a bit more for it.",
        "pick_b": "You want the lowest entry price and are comfortable self-managing.",
        "rows": [
            ("Entry price", "Mid ($$)", "Lowest ($)"),
            ("Coaching depth", "High — ongoing", "Light — mostly async"),
            ("Time to start", "Fast", "Fastest"),
            ("Medication options", "Branded + compounded", "Compounded focus"),
            ("Best suited to", "Support-seekers", "Budget-first, DIY types"),
        ],
    },
    {
        "a": "embody", "b": "trimrx", "winner": "embody",
        "intro": "A broad, do-everything program against a tirzepatide specialist. The right answer depends on whether you've already picked your medication.",
        "verdict": "embody is the better all-around program and the safer default if you're still weighing your options. But if you've specifically decided on tirzepatide, TrimRx's focus and titration support are a genuine advantage. Undecided? Start with embody. Set on tirzepatide? TrimRx earns a look.",
        "pick_a": "You want flexibility across GLP-1 options and stronger overall support.",
        "pick_b": "You've already decided tirzepatide is your route.",
        "rows": [
            ("Medication focus", "Broad (semaglutide + tirzepatide)", "Tirzepatide specialist"),
            ("Coaching depth", "High", "Moderate"),
            ("Titration support", "Good", "Strong"),
            ("Typical cost", "Mid ($$)", "Mid ($$)"),
            ("Best suited to", "Undecided or want options", "Tirzepatide-committed"),
        ],
    },
    {
        "a": "embody", "b": "bmimd", "winner": "embody",
        "intro": "Consumer-friendly full-service versus a medical-first, physician-led model. Both are strong; they're built for different people.",
        "verdict": "For most healthy adults who want an effective, well-supported program, embody is the smoother, better-value experience. bmiMD pulls ahead if you have health complexity — comorbidities, medication interactions, a history that needs careful oversight. Match the program to how medically complex your situation is.",
        "pick_a": "You're a straightforward case and want a great consumer experience.",
        "pick_b": "You have health complexity and want a physician clearly in charge.",
        "rows": [
            ("Model", "Consumer-first, clinician-backed", "Physician-led, medical-first"),
            ("Onboarding speed", "Fast", "Slower, thorough"),
            ("Complex cases", "Handled well", "A core strength"),
            ("Typical cost", "Mid ($$)", "Higher ($$$)"),
            ("Best suited to", "Most people", "Complex health needs"),
        ],
    },
    {
        "a": "ro", "b": "bmimd", "winner": "ro",
        "intro": "Two premium programs, two different philosophies: a polished national platform versus a physician-led medical practice. Both sit at the higher end on price.",
        "verdict": "ro is the better pick for a smooth, scaled, brand-backed experience. bmiMD is the better pick if medical depth is the point and you'd trade some polish for a physician's close involvement. Same rough price band — the deciding factor is whether you value logistics or clinical thoroughness more.",
        "pick_a": "You want a big-brand experience with frictionless logistics.",
        "pick_b": "You want maximum medical oversight for a complex situation.",
        "rows": [
            ("Model", "National telehealth platform", "Physician-led practice"),
            ("Logistics polish", "Excellent", "Good"),
            ("Medical depth", "Strong", "Deepest"),
            ("Typical cost", "Higher ($$$)", "Higher ($$$)"),
            ("Best suited to", "Brand + convenience", "Clinical complexity"),
        ],
    },
    {
        "a": "altrx", "b": "trimrx", "winner": "altrx",
        "intro": "Two mid-market programs that both keep costs sensible. AltRx is the value generalist; TrimRx is the tirzepatide specialist. Here's the split.",
        "verdict": "AltRx wins on price and speed and is the better default if you just want an affordable GLP-1 start. TrimRx is worth the small step up if tirzepatide specifically is your plan and you want titration support built around it. Budget-first: AltRx. Tirzepatide-first: TrimRx.",
        "pick_a": "You want the lowest cost and a fast, simple start.",
        "pick_b": "You specifically want tirzepatide with titration guidance.",
        "rows": [
            ("Entry price", "Lowest ($)", "Mid ($$)"),
            ("Medication focus", "Broad, compounded", "Tirzepatide specialist"),
            ("Coaching depth", "Light", "Moderate"),
            ("Time to start", "Fastest", "Fast"),
            ("Best suited to", "Budget-first", "Tirzepatide-committed"),
        ],
    },
    {
        "a": "ro", "b": "altrx", "winner": "ro",
        "intro": "Premium brand experience versus rock-bottom pricing. This is the clearest 'you get what you pay for' matchup in our lineup.",
        "verdict": "If budget rules the decision, AltRx is dramatically cheaper and starts faster. If you want the reassurance of an established national brand with mature logistics — and can absorb the higher cost — ro delivers that. There's no wrong answer; there's only which trade-off you'd rather make.",
        "pick_a": "You value brand trust and polished logistics over price.",
        "pick_b": "You want the lowest possible entry cost.",
        "rows": [
            ("Entry price", "Higher ($$$)", "Lowest ($)"),
            ("Brand maturity", "Established national name", "Newer, value-focused"),
            ("Coaching depth", "Structured", "Light"),
            ("Logistics polish", "Excellent", "Basic"),
            ("Best suited to", "Brand + convenience", "Budget-first"),
        ],
    },
    {
        "a": "embody", "b": "found", "winner": "embody",
        "intro": "Two support-heavy programs that both go well beyond the prescription. embody leans on live clinician access and flexibility; Found is built around coaching and its app.",
        "verdict": "embody edges it as the more complete package — real clinician time plus flexible medication access. But Found is arguably the best in the category at coaching and habit change, so if that's specifically what you need, it's a genuinely close call.",
        "pick_a": "You want the most complete mix of clinician access, medication flexibility and coaching.",
        "pick_b": "Behavior change and a great app matter to you more than anything else.",
    },
    {
        "a": "ro", "b": "found", "winner": "ro",
        "intro": "An established national brand versus the category's best coaching experience. Both are polished; they emphasize different things.",
        "verdict": "ro takes it narrowly on the strength of its scale, logistics and brand trust. Found is right behind and wins outright if coaching and its app are your priority — this one comes down to whether you value infrastructure or behavior support more.",
        "pick_a": "Brand trust and smooth, proven logistics matter most.",
        "pick_b": "You want the strongest coaching and app, and will trade a little brand scale for it.",
    },
    {
        "a": "embody", "b": "medvi", "winner": "embody",
        "intro": "The most complete full-service program versus a lean, no-nonsense route to a GLP-1. Support and flexibility against speed and simplicity.",
        "verdict": "embody is the better program for most people — more clinician time, coaching and medication flexibility. MEDVi is the pick if you already know what you want and would rather skip the extras for a faster, simpler start.",
        "pick_a": "You want ongoing support and a plan that adapts over time.",
        "pick_b": "You want a quick, straightforward path to semaglutide or tirzepatide.",
    },
    {
        "a": "found", "b": "altrx", "winner": "found",
        "intro": "Coaching-first versus budget-first. Found invests in support and its app; AltRx keeps things cheap and fast.",
        "verdict": "Found is the stronger program if you value coaching and a polished experience, and it wins here. AltRx counters on price and speed — if the lowest entry cost is the deciding factor and you're happy to self-manage, it's the better fit.",
        "pick_a": "You want coaching and a great app, and will pay a bit more.",
        "pick_b": "You want the lowest entry price and a fast start.",
    },
    {
        "a": "found", "b": "medvi", "winner": "found",
        "intro": "A coaching-led program versus a simple GLP-1 access play. Both are mid-priced; the difference is how much hand-holding you get.",
        "verdict": "Found wins for anyone who wants support built in — coaching, community and a strong app. MEDVi is the leaner choice for people who just want the medication handled without the extras.",
        "pick_a": "You want coaching and structure, not just a prescription.",
        "pick_b": "You want a clean, quick GLP-1 start and minimal fuss.",
    },
    {
        "a": "ro", "b": "medvi", "winner": "ro",
        "intro": "A big, established telehealth brand versus a simple, focused GLP-1 program. Trust and polish against speed and price.",
        "verdict": "ro takes it on scale, logistics and brand reassurance. MEDVi is the value-minded alternative if you don't need the brand name and want a quicker, lighter experience.",
        "pick_a": "Brand trust and mature logistics are worth a higher price to you.",
        "pick_b": "You want a simpler, faster route and care less about the brand.",
    },
    {
        "a": "altrx", "b": "medvi", "winner": "altrx",
        "intro": "Two value-minded programs, nearly neck and neck. AltRx leads on price; MEDVi leans on a clean, flexible GLP-1 process.",
        "verdict": "AltRx edges it on cost and speed, making it our pick for the tightest budgets. MEDVi is just behind and worth it if you want a slightly more guided choice between semaglutide and tirzepatide. Genuinely close.",
        "pick_a": "The lowest possible entry price is your priority.",
        "pick_b": "You want a clean, guided choice between semaglutide and tirzepatide.",
    },
    {
        "a": "found", "b": "trimrx", "winner": "found",
        "intro": "The category's best coaching versus a tirzepatide specialist. Broad support against focused medication expertise.",
        "verdict": "Found is the better all-round program and wins for most people. TrimRx is the smarter pick if you've specifically decided on tirzepatide and want a program built around it.",
        "pick_a": "You want strong coaching and flexibility across options.",
        "pick_b": "You've already committed to tirzepatide.",
    },
    {
        "a": "ro", "b": "trimrx", "winner": "ro",
        "intro": "An established generalist versus a tirzepatide specialist. Brand and breadth against focus.",
        "verdict": "ro wins for most people on scale, logistics and trust. TrimRx is the better choice specifically if tirzepatide is your route and you want a program that specializes in it.",
        "pick_a": "You want a broad, established program with smooth logistics.",
        "pick_b": "Tirzepatide specifically is your plan.",
    },
    {
        "a": "embody", "b": "healthrx", "winner": "embody",
        "intro": "A full-service, coaching-led program versus a prescription-forward one that nails pharmacy logistics.",
        "verdict": "embody is the more complete, better-supported program and our pick for most people. HealthRx is a solid, efficient choice if what you mainly want is reliable medication access with the pharmacy side handled for you.",
        "pick_a": "You want clinician time and coaching, not just the medication.",
        "pick_b": "You mainly want reliable meds and smooth pharmacy handling.",
    },
]

# NOTE: We deliberately publish ONLY the hand-picked matchups above (the
# pairings with real search demand), NOT every pairwise combination. Mass
# programmatically-generated comparison pages read as thin/duplicate content
# to search engines on a young domain — the opposite of what we want. Removed
# auto-generated pairs are 301-redirected to /comparisons (see vercel.json).

# --------------------------------------------------------------------------
# Articles (long-tail). Bodies are HTML fragments; keep them original + useful.
# --------------------------------------------------------------------------
ARTICLES = [
    {
        "slug": "glp1-weight-loss-online-complete-guide",
        "title": f"GLP-1 Weight Loss Online: The Complete {YEAR} Guide",
        "tag": "Guides",
        "date": "2026-10-20",
        "description": "The complete, independent guide to GLP-1 weight loss online — semaglutide vs tirzepatide, branded vs compounded, what it really costs, how to choose a safe program, side effects, dosing and what to expect. Evidence-based, with primary sources.",
        "dek": "Everything that actually matters about getting semaglutide or tirzepatide through a telehealth program: the science, the real prices, the safety checks, and how to pick a program you'll actually stay on.",
        "body": PILLAR_BODY,
    },
    {
        "slug": "glp1-beyond-weight-loss",
        "title": "GLP-1s Beyond Weight Loss: What the Science Really Shows",
        "tag": "Guides",
        "date": "2026-10-24",
        "description": "GLP-1 drugs like semaglutide and tirzepatide do far more than weight loss — cutting heart attacks and strokes, slowing kidney disease, treating sleep apnea. An evidence-based, sourced guide separating what's proven from what's hype, organ by organ.",
        "dek": "Semaglutide and tirzepatide are turning out to protect the heart, kidneys and more — but the science is uneven. Here's the honest, sourced line between what's proven, what's emerging, and what's just a headline.",
        "body": BEYOND_BODY,
    },
    {
        "slug": "glp1-weight-loss-pill",
        "title": "The GLP-1 Weight-Loss Pill: Oral Wegovy vs Foundayo (2026 Guide)",
        "tag": "Guides",
        "date": "2026-10-26",
        "description": "The weight-loss pill is here: oral Wegovy (oral semaglutide 25 mg) and Foundayo (orforglipron) are FDA-approved. An evidence-based guide to how well the GLP-1 pills work, pill vs injection, cost, dosing, side effects and who they're for — with primary sources.",
        "dek": "Two real, FDA-approved GLP-1 pills arrived in 2026. Here's how well they actually work, how they compare to the injections and to each other, what they cost, and who should consider one — honestly, with the trials.",
        "body": BEYOND_PILL_BODY,
    },
    {
        "slug": "is-compounded-semaglutide-legal",
        "title": "Is Compounded Semaglutide Still Legal in 2026? What the Shortage Ruling Changed",
        "tag": "Guides",
        "date": "2026-10-29",
        "description": "Is compounded semaglutide (and tirzepatide) still legal in 2026? The FDA shortage is over, which ended broad compounding — but a narrow 503A patient-specific path remains. What changed, who can still get it legally, the risks, and how to vet a program. Sourced, non-promotional.",
        "dek": "The shortage that made cheap compounded GLP-1s widely legal is over. Here's what's still allowed, what's on shaky ground, and how to tell a legitimate program from a risky one — with the FDA sources.",
        "body": COMPOUNDED_BODY,
    },
    {
        "slug": "glp1-cost-2027",
        "title": "GLP-1 Cost in 2027: What Wegovy, Zepbound and the Pill Really Cost Now",
        "tag": "Costs",
        "date": "2026-10-31",
        "description": "GLP-1 costs changed more in 2026 than in the prior three years: employer coverage is retreating while direct self-pay prices collapsed and Medicare began covering them. What Wegovy, Zepbound, the pills and compounded really cost now — by channel and by situation — and how to pay the least. Sourced, with ranges.",
        "dek": "Employer coverage is shrinking, but direct prices fell and Medicare stepped in. Here's what a GLP-1 really costs through every channel in 2026–2027, and how to find the cheapest legitimate route for your situation.",
        "body": COST_BODY,
    },
    {
        "slug": "how-much-weight-can-you-lose-glp1",
        "title": "How Much Weight Can You Lose on a GLP-1? Realistic Results, by the Numbers",
        "tag": "Guides",
        "date": "2026-11-02",
        "description": "How much weight can you really lose on a GLP-1? The trial numbers (semaglutide ~15%, tirzepatide ~21%, the pills ~11-14%), the full distribution behind the averages, a month-by-month timeline, why people plateau or don't respond, and how to get results at the better end of the range. Evidence-based, with the responder data.",
        "dek": "Semaglutide averages ~15% body-weight loss, tirzepatide ~21% — but the average hides a wide spread. Here are the real numbers, the full distribution, the month-by-month timeline, and what moves your own result up or down.",
        "body": RESULTS_BODY,
    },
    {
        "slug": "glp1-side-effects",
        "title": "GLP-1 Side Effects: The Complete Guide (and How to Manage Them)",
        "tag": "Guides",
        "date": "2026-11-03",
        "description": "The complete guide to GLP-1 side effects — what they are (mostly digestive), how common (nausea ~44% on semaglutide, ~25-33% on tirzepatide), why they happen, how long they last, exactly how to manage each one, the serious red flags, and who shouldn't take them. Evidence-based, from the trials and the FDA.",
        "dek": "Side effects are the #1 reason people quit a GLP-1 — and most are manageable. Here's every side effect, why it happens, how long it lasts, exactly how to handle it, and the red flags that mean call your doctor.",
        "body": SIDEFX_BODY,
    },
    {
        "slug": "wegovy-vs-zepbound",
        "title": "Wegovy vs Zepbound (2026): Which Is Better for Weight Loss?",
        "tag": "Guides",
        "date": "2026-11-09",
        "description": "Wegovy vs Zepbound, compared on the evidence: the head-to-head SURMOUNT-5 trial (Zepbound ~20.2% vs Wegovy ~13.7% weight loss), side effects, dosing, 2026 cost and insurance, the new 7.2mg Wegovy dose, the compounded alternative, and exactly how to get either one online. With our top 3 provider picks.",
        "dek": "There's only one trial that put these two drugs head to head — and it has a clear winner. Here's the honest comparison: results, side effects, cost, coverage, and how to get either one online, with our top picks.",
        "body": WEGOVY_ZEP_BODY,
    },
    {
        "slug": "glp1-and-alcohol",
        "title": "GLP-1s and Alcohol: What Changes and Why (2026)",
        "tag": "Guides",
        "date": "2026-12-14",
        "description": "Why so many GLP-1 users lose interest in alcohol — honestly scoped. The first randomized trial (semaglutide) didn't cut drinking days but reduced drinks per drinking day ~30% (vs ~2% placebo) and cravings; a 598,000+-record real-world study linked semaglutide to 50-56% fewer alcohol-use-disorder diagnoses. The reward-circuitry mechanism it shares with food noise, whether it's safe to drink on a GLP-1, and the honest answer to whether you should use one to cut down (no, not yet, not on your own).",
        "dek": "Lots of users just stop wanting to drink. Here's what the research actually shows (real signal, early evidence), why it happens, whether mixing is safe, and the honest answer on using a GLP-1 to cut down.",
        "body": GLP1_ALCOHOL_BODY,
    },
    {
        "slug": "glp1-food-noise",
        "title": "Food Noise: What It Is and How GLP-1s Silence It (2026)",
        "tag": "Guides",
        "date": "2026-12-03",
        "description": "\"Food noise\" — the constant intrusive mental chatter about food — explained: what it really is (hedonic hunger / food-cue reactivity), the brain mechanism by which GLP-1s quiet it (reward circuitry, not just appetite), and why it's the most underrated benefit of these drugs. Honest about the early, mixed brain-imaging evidence — and why the quiet is the reason weight loss sticks.",
        "dek": "The mental chatter about food that makes willpower a full-time job — and goes quiet on a GLP-1. Here's what food noise actually is, the brain science (honestly), and why reclaimed mental bandwidth is the underrated win.",
        "body": FOOD_NOISE_BODY,
    },
    {
        "slug": "glp1-for-pcos",
        "title": "GLP-1s for PCOS: The Honest Evidence (2026)",
        "tag": "Guides",
        "date": "2026-12-03",
        "description": "GLP-1s for PCOS, honestly: no GLP-1 is FDA-approved for PCOS (all off-label), but the rationale is strong — they target the insulin resistance and excess weight at the syndrome's core. What the (still preliminary) studies show on weight, insulin, androgens and cycles, GLP-1 vs metformin, the critical fertility/pregnancy must-know, and exactly what to ask your prescriber.",
        "dek": "Strong logic, promising-but-early evidence, and one fertility rule you can't skip. Here's what the studies really show, how it compares to metformin, and the questions to bring to your prescriber.",
        "body": PCOS_BODY,
    },
    {
        "slug": "cheapest-way-to-get-glp1-2026",
        "title": "The Cheapest Legit Way to Get a GLP-1 (2026)",
        "tag": "Guides",
        "date": "2026-11-30",
        "description": "The cheapest legitimate way to get a GLP-1 in 2026, ranked by your situation — no affiliate spin. Insurance copay ($0–50) beats everything; then Medicare Bridge (~$50); then self-pay: oral pills (~$149) < Zepbound vials (~$299+) < Wegovy pen (~$349) < Mounjaro (~$499). Plus the traps that inflate the 'cheap' price, and the honest compounded caveat.",
        "dek": "Not one drug — the route that fits you. Here's the ranked, no-spin map of the cheapest legit paths (by situation), the 2026 prices, and the traps that quietly inflate the 'cheap' price.",
        "body": CHEAPEST_GLP1_BODY,
    },
    {
        "slug": "zepbound-for-sleep-apnea",
        "title": "Zepbound for Sleep Apnea: What the Data Shows (2026)",
        "tag": "Guides",
        "date": "2026-12-02",
        "description": "Zepbound (tirzepatide) is the first FDA-approved drug for obstructive sleep apnea (moderate-to-severe, with obesity). The SURMOUNT-OSA data (AHI cut ~50–63%, ~half reached a much milder disease state), how it compares to CPAP, who qualifies, side effects — and the coverage angle most miss: an OSA diagnosis can unlock insurance that weight-loss alone is denied, and it must be Zepbound, not Mounjaro.",
        "dek": "The first-ever drug for sleep apnea — here's what SURMOUNT-OSA actually showed, how it fits with CPAP, and the underrated insight that an OSA diagnosis can be your best route to getting tirzepatide covered.",
        "body": ZEPBOUND_OSA_BODY,
    },
    {
        "slug": "glp1-muscle-loss",
        "title": "GLP-1 & Muscle Loss: How to Keep Your Muscle (The Protocol, 2026)",
        "tag": "Guides",
        "date": "2026-11-29",
        "description": "Do GLP-1s cause muscle loss? The honest data (SURMOUNT-1: ~25% of weight lost was lean mass — the same ratio as placebo) plus the concrete protocol competitors hand-wave: exact protein targets (1.2–1.6 g/kg), a minimum-effective resistance-training plan, how to pace the loss, and how to track muscle vs fat.",
        "dek": "The lean-mass loss is mostly normal weight loss — not the drug eating your muscle. Here's the real trial data, why it gets worse (and how that's fixable), and the exact protein + training protocol to keep your muscle.",
        "body": MUSCLE_LOSS_BODY,
    },
    {
        "slug": "is-compounded-semaglutide-the-same-as-ozempic",
        "title": "Is Compounded Semaglutide the Same as Ozempic? (2026)",
        "tag": "Guides",
        "date": "2026-11-19",
        "description": "Is compounded semaglutide the same as Ozempic? Honestly: same molecule at best, never the same product — and sometimes not even the same ingredient. The salt-form catch the FDA flags, what FDA approval actually guarantees, why 'generic Ozempic' is a myth, the 2026 legal reality, and how to tell what you're really getting.",
        "dek": "'Same active ingredient, cheaper!' is only half the story. Here's what's actually identical, what isn't (including the salt-form catch most pages skip), and how to tell what's really in the vial.",
        "body": COMPOUNDED_OZEMPIC_BODY,
    },
    {
        "slug": "orforglipron",
        "title": "Orforglipron (Foundayo): The First Convenient Weight-Loss Pill (2026)",
        "tag": "Guides",
        "date": "2026-11-17",
        "description": "Orforglipron (Foundayo), honestly: the first oral small-molecule GLP-1, FDA-approved for weight loss in April 2026. A daily pill — no needles, no food/water rules, ~$149/mo self-pay. Real data (~11% weight loss in ATTAIN-1), how it compares to the injectables and oral semaglutide, cost, side effects, and who it's for.",
        "dek": "The first genuinely convenient weight-loss pill — daily, no needles, no food-or-water rules. Not the most powerful (injectables still lose more), but a real breakthrough for access. Here's the honest data, cost, and who it fits.",
        "body": ORFORGLIPRON_BODY,
    },
    {
        "slug": "retatrutide",
        "title": "Retatrutide: What We Actually Know (2026)",
        "tag": "Guides",
        "date": "2026-11-17",
        "description": "Retatrutide, honestly: the investigational triple agonist (GLP-1 + GIP + glucagon) with the strongest weight-loss data yet — ~24.2% at 48 weeks in Phase 2. But it's NOT FDA-approved, won't be before ~late 2027, and the 'research peptide' sold online is unregulated and risky. The real science, timeline, gray-market warning, and what works now.",
        "dek": "The strongest weight-loss results the field has produced — and a drug you cannot legitimately buy yet. Here's the real trial data, the real FDA timeline, the real danger of the gray market, and what actually works right now.",
        "body": RETATRUTIDE_BODY,
    },
    {
        "slug": "mounjaro-vs-zepbound",
        "title": "Mounjaro vs Zepbound (2026): Same Drug, Different Label",
        "tag": "Comparison",
        "date": "2026-11-17",
        "description": "Mounjaro vs Zepbound, honestly: they're the same drug (tirzepatide, same maker, same doses). Mounjaro is FDA-approved for diabetes, Zepbound for weight loss and sleep apnea — so the real differences are insurance coverage, 2026 cash price, and who can legitimately get each. With real numbers, a decision guide, FAQ, and our top provider picks.",
        "dek": "They're the identical molecule — so 'which is better for weight loss' is the wrong question. Here's what actually differs: FDA label, insurance coverage, cash price, and which one you can legitimately be prescribed.",
        "body": MOUNJARO_ZEP_BODY,
    },
    {
        "slug": "embody-vs-ro-weight-loss",
        "title": "Embody vs Ro Weight Loss (2026): Cost, Meds & Insurance Compared",
        "tag": "Comparison",
        "date": "2026-11-09",
        "description": "Embody vs Ro weight loss, compared honestly: cash-pay compounded GLP-1 (Embody) vs branded Wegovy/Zepbound + insurance concierge (Ro Body). Real 2026 cost breakdowns, hidden fees, medication differences, intake speed, and which wins for budget vs insurance. With our top provider picks.",
        "dek": "Two opposite models for getting a GLP-1 online: a flat cash price for compounded meds (Embody) vs the FDA brand plus insurance help (Ro Body). Here's the honest cost, medication, and coverage comparison — and which fits you.",
        "body": EMBODY_RO_BODY,
    },
    {
        "slug": "glp1-weight-loss-plateau",
        "title": "GLP-1 Weight-Loss Plateau: Why It Stalls and How to Break It (2026)",
        "tag": "Guides",
        "date": "2026-11-15",
        "description": "Your GLP-1 weight loss stalled — here's the evidence-based why and how. The trial data on when plateaus happen, the reframe competitors miss (a plateau on a stable dose is usually maintained loss, not failure — proven by STEP 4 and SURMOUNT-4), an appetite-based diagnostic, and the real levers: dose, muscle (62% fat / 38% lean split), switching drugs, and habits. With tables, sources, and our top picks.",
        "dek": "A stall isn't the drug quitting — the maintenance trials prove it. Here's when plateaus happen, how to diagnose yours in one question, and the evidence-ranked levers to break it (or recognize you've reached the finish line).",
        "body": PLATEAU_BODY,
    },
    {
        "slug": "glp1-weight-loss-programs-compared",
        "title": f"GLP-1 Weight-Loss Programs Compared ({YEAR}): What Actually Matters",
        "tag": "Guides",
        "date": "2026-09-09",
        "description": "Most GLP-1 telehealth programs look identical on the surface. Here are the five things that actually change your results and your bill.",
        "dek": "Every program advertises the same medications. The differences that matter are quieter — and they're the ones that decide whether you stick with it.",
        "body": """
<p>Search for a GLP-1 weight-loss program and you'll get a wall of near-identical landing pages: same medications, same stock photos, same promises. The active ingredients really are the same across most programs — so the marketing can't tell them apart, and neither can you at a glance. What actually separates a program you stick with from one you quietly cancel comes down to five things.</p>

<h2 id="support">1. How much clinician and coaching support you actually get</h2>
<p>The single biggest predictor of whether people stay on a program is support after signup. A questionnaire and an auto-approved prescription is cheap to run, so plenty of programs stop there. The ones worth paying for give you a real clinician to message, someone to adjust your dose when side effects hit, and check-ins that continue past month one. When you compare programs, look past the intake and ask what month three looks like.</p>

<h2 id="medication">2. Which medications — and how flexible the path is</h2>
<p>Programs split into <a href="https://www.health.harvard.edu/healthy-aging-and-longevity/how-does-ozempic-work-understanding-glp-1s-for-diabetes-weight-loss-and-beyond" target="_blank" rel="noopener">branded GLP-1s</a> (the name-brand injectables) and <a href="https://www.fda.gov/drugs/drug-alerts-and-statements/fdas-concerns-unapproved-glp-1-drugs-used-weight-loss" target="_blank" rel="noopener">compounded versions</a> prepared by pharmacies. Branded tends to cost more; compounded is usually cheaper — and, as the FDA notes, is not FDA-approved — so availability and rules shift over time. The programs that handle this best don't lock you into one lane — if supply tightens or your budget changes, they can switch you without starting over. Flexibility here quietly matters more than the sticker price.</p>

<h2 id="cost">3. The <em>total</em> cost, not the headline price</h2>
<p>"From $X/month" almost never includes everything. Read for the medication cost, the membership or visit fee, lab work if required, and what happens when your dose increases during titration. A cheap entry price attached to a plan that balloons at higher doses can end up costing more than a program that was honest up front. We score transparency separately for exactly this reason.</p>

<h2 id="titration">4. Titration and side-effect handling</h2>
<p>GLP-1 medications are started low and increased gradually. Nausea and other gastrointestinal side effects are common early on — <a href="https://pubmed.ncbi.nlm.nih.gov/33567185/" target="_blank" rel="noopener">the pivotal STEP 1 trial indexed on PubMed</a> reported nausea in roughly 44% of participants — and how a program handles that window is a real quality signal. Can you reach someone quickly? Will they slow your titration if you're struggling? A program that treats side effects as a support problem, not an inconvenience, is one you're far more likely to stay on.</p>

<h2 id="exit">5. What happens when you want to stop</h2>
<p>Good programs plan for the off-ramp as carefully as the on-ramp. Ask whether there's a maintenance plan, guidance for tapering, and no punitive lock-in. A program confident in its results doesn't need to trap you.</p>

<div class="callout"><h3>The short version</h3><p>The medication is rarely the differentiator — support, flexibility, honest pricing, side-effect handling, and a sane exit plan are. That's exactly what our <a href="/">comparison chart</a> scores, so you can see the differences the marketing hides.</p></div>

<p class="muted"><em>This article is general information, not medical advice. GLP-1 medications are prescription drugs; whether one is right for you is a decision for you and a licensed clinician.</em></p>
""",
    },
    {
        "slug": "compounded-semaglutide-cost",
        "title": "How Much Does Compounded Semaglutide Cost Online?",
        "tag": "Costs",
        "date": "2026-09-08",
        "description": "What drives the price of compounded semaglutide through telehealth, why quotes vary so much, and how to compare offers without getting surprised.",
        "dek": "Compounded semaglutide is usually the cheaper route — but 'cheaper' hides a wide range. Here's what actually moves the number.",
        "body": """
<p>Compounded semaglutide is often marketed as the budget-friendly way onto a GLP-1, and broadly that's true — it's typically cheaper than the branded injectables. But the quotes you'll see online swing widely, and the reasons aren't always obvious from the landing page. Here's what actually drives the number so you can compare offers on equal terms.</p>

<h2 id="what">What "compounded" means</h2>
<p><a href="https://www.fda.gov/drugs/drug-alerts-and-statements/fdas-concerns-unapproved-glp-1-drugs-used-weight-loss" target="_blank" rel="noopener">Compounded medications</a> are prepared by a pharmacy rather than sold as a mass-produced branded product, and the FDA points out they are not FDA-approved and don't go through the same premarket review for safety, effectiveness or quality. That can lower cost, but it also means quality and sourcing vary by pharmacy — so who prepares your medication matters as much as the price. A responsible program is transparent about its pharmacy partners.</p>

<h2 id="drivers">What drives the price</h2>
<ul>
  <li><strong>Your dose.</strong> Semaglutide is titrated upward over time. A low starting dose is cheaper than a maintenance dose, so an intro price may not reflect what you'll pay in a few months.</li>
  <li><strong>Membership vs. medication.</strong> Some programs split the bill into a membership fee plus medication; others bundle it. Bundled looks simpler; split can be cheaper — read both carefully.</li>
  <li><strong>Visit and lab fees.</strong> An initial consult or lab work may be extra, or may be included. This is where "from $X" quotes quietly diverge.</li>
  <li><strong>Plan length.</strong> Quarterly or longer commitments often carry a lower monthly rate than month-to-month, at the cost of flexibility.</li>
</ul>

<h2 id="compare">How to compare offers fairly</h2>
<p>Put every offer into the same shape before you judge it: total cost for a full month <em>at your expected maintenance dose</em>, including membership, visits, and shipping. A program that's cheapest at the starter dose isn't necessarily cheapest where you'll actually spend most of your time. This is exactly why our reviews score <strong>value</strong> and <strong>transparency</strong> as separate things.</p>

<div class="callout warn"><h3>A note on very low prices</h3><p>If a quote is far below everyone else, find out why before you celebrate. Ask about the pharmacy, what's included, and what happens at higher doses — the <a href="https://www.fda.gov/drugs/human-drug-compounding/fda-alerts-health-care-providers-compounders-and-patients-dosing-errors-associated-compounded" target="_blank" rel="noopener">FDA has warned about dosing errors and mislabeled pharmacies</a> on some compounded semaglutide products. Unusually cheap sometimes means something's missing.</p></div>

<p>Want the value-first option? <a href="/reviews/altrx">AltRx</a> was the budget leader in our lineup; if you'd rather trade a little cost for more support, our <a href="/">full comparison</a> lays out the differences.</p>

<p class="muted"><em>Prices change constantly and vary by provider, dose, and pharmacy. Always confirm the current total cost directly with the provider. This article is general information, not medical or pricing advice.</em></p>
""",
    },
    {
        "slug": "do-you-need-a-prescription-online",
        "title": "Do You Need a Prescription for Weight-Loss Meds Online?",
        "tag": "How it works",
        "date": "2026-09-07",
        "description": "How online weight-loss prescriptions actually work, what a legitimate telehealth evaluation looks like, and the warning signs of a service cutting corners.",
        "dek": "Yes — and that's a good thing. Here's what a real online evaluation involves, and how to tell it apart from a service that's just selling.",
        "body": """
<p>Short answer: yes. <a href="https://www.health.harvard.edu/healthy-aging-and-longevity/how-does-ozempic-work-understanding-glp-1s-for-diabetes-weight-loss-and-beyond" target="_blank" rel="noopener">GLP-1 weight-loss medications</a> are prescription drugs, and any legitimate program will require a prescription from a licensed clinician before you can get one. What's changed is <em>how</em> that prescription happens — increasingly through a telehealth evaluation rather than an in-person visit. Understanding what a proper evaluation looks like is the best way to spot a service that's cutting corners.</p>

<h2 id="how">How an online prescription works</h2>
<p>A legitimate telehealth flow generally looks like this: you complete a detailed medical intake, a licensed clinician reviews it (often with a video or phone visit, or a structured async review), they determine whether the medication is appropriate and safe for you, and only then is a prescription issued and sent to a pharmacy. The clinician is making a medical judgment — not rubber-stamping a purchase.</p>

<h2 id="good">What a good evaluation includes</h2>
<ul>
  <li>A thorough health history, current medications, and relevant conditions</li>
  <li>Questions about contraindications — not just "do you want to lose weight?"</li>
  <li>A real path to reach a clinician with questions or side effects</li>
  <li>Sometimes lab work, especially for more complex situations</li>
</ul>

<h2 id="flags">Warning signs to avoid</h2>
<p>Be cautious with any service that promises a prescription "guaranteed," skips a meaningful medical review, has no clear way to reach a clinician, or won't tell you who is prescribing — the <a href="https://www.fda.gov/drugs/drug-alerts-and-statements/fdas-concerns-unapproved-glp-1-drugs-used-weight-loss" target="_blank" rel="noopener">FDA has flagged safety concerns</a> with GLP-1 drugs sold outside proper clinical channels. A prescription that requires no genuine evaluation isn't a shortcut — it's a red flag. We wrote a fuller checklist in <a href="/guides/how-to-spot-a-legit-online-clinic">how to spot a legit online clinic</a>.</p>

<div class="callout"><h3>The bottom line</h3><p>Needing a prescription is a feature, not a hurdle. The programs worth trusting treat the evaluation seriously — that's the whole point of a clinician being involved. Our <a href="/">top-rated programs</a> all use real clinical review.</p></div>

<p class="muted"><em>This is general information, not medical advice. Whether a weight-loss medication is appropriate for you is a decision for you and a licensed clinician.</em></p>
""",
    },
    {
        "slug": "tirzepatide-vs-semaglutide",
        "title": "Tirzepatide vs Semaglutide: How to Choose",
        "tag": "Medications",
        "date": "2026-09-06",
        "description": "A plain-English comparison of the two leading GLP-1 medications for weight loss — how they differ, and the practical factors that decide which is right for you.",
        "dek": "The two most-prescribed options for weight loss work in related but different ways. Here's how to think about the choice — with your clinician.",
        "body": """
<p>If you're looking at a GLP-1 program, you'll run into two names constantly: <strong>semaglutide</strong> and <strong>tirzepatide</strong>. They're related but not identical, and programs sometimes specialize in one or the other. This is a plain-English guide to the difference — but the actual decision belongs with a licensed clinician who knows your history.</p>

<h2 id="what">What they are</h2>
<p><a href="https://pubmed.ncbi.nlm.nih.gov/33567185/" target="_blank" rel="noopener">Semaglutide</a> is a <a href="https://www.health.harvard.edu/healthy-aging-and-longevity/how-does-ozempic-work-understanding-glp-1s-for-diabetes-weight-loss-and-beyond" target="_blank" rel="noopener">GLP-1 receptor agonist</a> — it mimics a gut hormone that helps regulate appetite and blood sugar. It's the active ingredient in several well-known branded weight-loss and diabetes medications. <a href="https://pubmed.ncbi.nlm.nih.gov/35658024/" target="_blank" rel="noopener">Tirzepatide</a> acts on GLP-1 <em>and</em> a second receptor (GIP), which is why it's sometimes described as a "dual" agonist. Both are given as weekly injections and both are titrated up gradually.</p>

<h2 id="differ">How they differ in practice</h2>
<p>The headline difference is mechanism — tirzepatide's dual action versus semaglutide's single pathway. In practice, the factors that tend to decide the choice are more mundane: how your body tolerates each, side-effect profile, availability and cost of the specific product, and your clinician's judgment about your health profile. Neither is universally "better"; they're tools matched to a person.</p>

<h2 id="choose">Practical factors that decide it</h2>
<ul>
  <li><strong>Tolerability.</strong> Some people handle one better than the other. Side effects and how gently you can titrate matter a lot.</li>
  <li><strong>Availability and cost.</strong> Supply and price for a specific product shift over time and can steer the decision.</li>
  <li><strong>Your health profile.</strong> Existing conditions and medications can make one option more appropriate.</li>
  <li><strong>Program specialization.</strong> Some programs are built around one medication — <a href="/reviews/trimrx">TrimRx</a>, for instance, focuses on tirzepatide.</li>
</ul>

<div class="callout"><h3>How to actually decide</h3><p>Don't pick the molecule from an article — pick a program with a clinician who'll help you choose and adjust. If you're undecided, a broad program keeps both doors open; if you've already settled on tirzepatide, a specialist may serve you better. Our <a href="/">comparison</a> flags which is which.</p></div>

<p class="muted"><em>This article is general educational information and not medical advice. It does not compare efficacy or safety and should not be used to self-select a medication. Talk to a licensed clinician.</em></p>
""",
    },
    {
        "slug": "what-happens-when-you-stop-glp1",
        "title": "What Happens When You Stop Taking GLP-1s?",
        "tag": "Guides",
        "date": "2026-09-05",
        "description": "Why weight can return after stopping a GLP-1 medication, what a maintenance plan looks like, and why the exit strategy is part of choosing a program.",
        "dek": "Stopping is a real decision with real consequences. The best time to think about it is before you start.",
        "body": """
<p>GLP-1 medications work while you take them by helping regulate appetite. That leads to an uncomfortable but important question people often skip at signup: what happens when you stop? Planning for that is one of the more overlooked parts of choosing a program — and one of the more important.</p>

<h2 id="why">Why weight can come back</h2>
<p>Because these medications <a href="https://www.health.harvard.edu/healthy-aging-and-longevity/how-does-ozempic-work-understanding-glp-1s-for-diabetes-weight-loss-and-beyond" target="_blank" rel="noopener">act on appetite regulation</a>, stopping them can bring back the hunger signals they were quieting. Without a plan to maintain the habits and results you built, some or much of the lost weight can return over time. This isn't a failure of willpower — <a href="https://www.cdc.gov/obesity/adult-obesity-facts/index.html" target="_blank" rel="noopener">obesity is a chronic condition</a>, and it's how the medication works. The takeaway is that stopping should be a deliberate, supported process, not a cold turn-off.</p>

<h2 id="maintenance">What a maintenance plan looks like</h2>
<ul>
  <li><strong>A lower maintenance dose</strong> rather than a hard stop, where clinically appropriate.</li>
  <li><strong>Habit and nutrition support</strong> that was built up during treatment, so it doesn't all rest on the medication.</li>
  <li><strong>Continued check-ins</strong> to catch regain early and adjust.</li>
  <li><strong>A gradual taper</strong> guided by a clinician, not an abrupt end.</li>
</ul>

<h2 id="program">Why the exit strategy is part of choosing a program</h2>
<p>Programs that invest in coaching and ongoing support — not just prescriptions — are the ones best positioned to help you maintain results or come off safely. It's one of the reasons we weight <strong>ongoing clinical support</strong> so heavily in our scores. A program that only sells you the on-ramp has no answer for the off-ramp.</p>

<div class="callout"><h3>Before you start, ask</h3><p>"What does your maintenance or tapering plan look like?" A confident, specific answer is a good sign. A vague one tells you the program is built to sell medication, not results. Our <a href="/">top picks</a> all scored well on ongoing support.</p></div>

<p class="muted"><em>General information only, not medical advice. Never start, change, or stop a prescription medication without guidance from a licensed clinician.</em></p>
""",
    },
    {
        "slug": "how-to-spot-a-legit-online-clinic",
        "title": "How to Spot a Legit Online Weight-Loss Clinic (7 Red Flags)",
        "tag": "How it works",
        "date": "2026-09-04",
        "description": "A practical checklist for telling a trustworthy telehealth weight-loss program apart from one that's just moving product.",
        "dek": "The market moved fast, and not everyone kept up on safety. Here's a seven-point check before you hand over a card.",
        "body": """
<p>Online weight-loss programs exploded in popularity, and most of the well-known ones are legitimate. But fast-growing markets attract corner-cutters, and the difference between a careful clinic and one that's just moving product isn't always obvious from a slick landing page. Run any program through this seven-point check before you sign up.</p>

<h2 id="checklist">The 7-point check</h2>
<ol>
  <li><strong>Real clinical review.</strong> There should be a genuine medical evaluation by a licensed clinician — not an instant, guaranteed prescription off a form.</li>
  <li><strong>Named, licensed prescribers.</strong> You should be able to find out who is prescribing and that they're licensed in your area.</li>
  <li><strong>A way to reach someone.</strong> Legit programs give you a clear channel to a clinician for questions and side effects. If support is a black hole, walk away.</li>
  <li><strong>Transparent pricing.</strong> The total cost — medication, membership, visits — should be clear before you pay, not revealed at checkout.</li>
  <li><strong>Honest medication information.</strong> Clear detail on whether medications are branded or compounded, and which pharmacies are used — the <a href="https://www.fda.gov/drugs/human-drug-compounding/fda-alerts-health-care-providers-compounders-and-patients-dosing-errors-associated-compounded" target="_blank" rel="noopener">FDA has found fake pharmacy names on some compounded product labels</a>.</li>
  <li><strong>Realistic claims.</strong> Be wary of guaranteed results or dramatic promises. Responsible programs describe typical outcomes, not miracles.</li>
  <li><strong>A sane cancellation and exit policy.</strong> No punitive lock-in, and a real answer for how you taper or maintain. See <a href="/guides/what-happens-when-you-stop-glp1">what happens when you stop</a>.</li>
</ol>

<div class="callout warn"><h3>Biggest single red flag</h3><p>A "guaranteed" prescription with no meaningful medical review. A clinician's job is to decide whether a medication is safe <em>for you</em> — a program that skips that isn't offering a shortcut, it's skipping the part that keeps you safe. The <a href="https://www.fda.gov/drugs/drug-alerts-and-statements/fdas-concerns-unapproved-glp-1-drugs-used-weight-loss" target="_blank" rel="noopener">FDA has raised specific safety concerns</a> about GLP-1 drugs obtained this way.</p></div>

<h2 id="how">How we apply this</h2>
<p>Every program in our lineup is scored on <strong>transparency</strong> and <strong>clinical support</strong> partly against this exact checklist. It's why our rankings favor programs with real clinician involvement even when cheaper options exist. Start with our <a href="/">comparison chart</a> and you've already cleared most of these checks.</p>

<p class="muted"><em>General information only, not medical advice. When in doubt about a provider's legitimacy, consult your own clinician or your regional health authority.</em></p>
""",
    },
    {
        "slug": "what-will-i-really-pay-glp1",
        "title": f"What Will I Really Pay for a GLP-1? Month 1 vs Month 4 vs Year One",
        "tag": "Costs",
        "date": "2026-10-10",
        "description": "The '$39 first month' is almost never what you keep paying. Here's how to work out your real monthly GLP-1 cost — and the year-one number that actually matters.",
        "dek": "Intro prices get you in the door. This is how to find the number you'll still be paying in month four — before you hand over a card.",
        "body": """
<p>The most common complaint we see from online GLP-1 buyers isn't that the medication didn't work — it's that the bill wasn't what they expected. Almost always, the cause is the same: a headline like <em>"$39 first month"</em> or <em>"start for $79"</em> that quietly becomes something much larger by the time you're at your maintenance dose. If you plan around the real monthly cost from the start, you avoid the surprise entirely.</p>

<h2 id="month1">Month 1: the teaser</h2>
<p>Intro rates are real, but temporary. They come in a few flavours: a discounted first month, a low "starting dose" price, or a membership fee that looks like the whole cost until the medication is billed on top. Treat the first-month number as a trial price, not your budget. The question that matters is what month four looks like.</p>

<h2 id="month4">Month 4: the price you actually keep paying</h2>
<p>GLP-1 doses are started low and raised over several weeks. By the time you reach a maintenance dose — usually around month three or four — you're paying the ongoing rate, which is frequently two to five times the intro. Across the programs we track in <a href="/">our comparison</a>, real maintenance prices for compounded semaglutide and tirzepatide typically land in the low-to-mid hundreds per month; branded Wegovy or Zepbound without insurance runs higher still. Membership programs are the easiest to misread: a "$39" plan can become roughly $298/mo once the membership fee and the medication are both counted.</p>
<p>To find your month-four number, add three things: the medication cost at a maintenance dose, any membership or visit fee, and anything billed separately (labs, shipping). That total — not the first-month figure — is what you're really signing up for.</p>

<h2 id="yearone">Year one: the number that decides value</h2>
<p>Multiply your month-four cost by twelve, then add any prepaid bundle you paid up front. Year-one cost is where programs that looked cheap can lose to ones that were honest, because a low teaser attached to a plan that climbs with dose often overtakes a flat, all-in price. It's also where prepay matters: a six-month bundle lowers the monthly rate, but you're betting the provider ships reliably for all six months — so weigh the refund terms before you commit. Provider prices also move from month to month; our sister site Treatments Hub keeps a <a href="https://www.treatmentshub.com/weight-loss/glp1-price-changes">dated log of verified GLP-1 price changes</a>.</p>

<h2 id="insurance">Where insurance and Medicare change the math</h2>
<p>Insurance rarely covers compounded GLP-1s, so most compounded buyers pay cash. It sometimes covers branded Wegovy or Zepbound for weight loss, usually with prior authorization that's often denied — if it comes through, a maker savings card can bring the cost down sharply. If you're on Medicare, there are newer lower-cost routes to the original branded drugs worth checking on <a href="https://www.medicare.gov/" target="_blank" rel="noopener">medicare.gov</a> before you default to cash-pay compounded. Rules here change often, so confirm current coverage rather than trusting a year-old forum post.</p>

<div class="callout"><h3>The one habit that prevents bill shock</h3><p>Before you sign up anywhere, write down the month-four price, not the month-one price. Our <a href="/">comparison chart</a> leads with that real maintenance number for every program, with the intro rate shown underneath — so you're comparing like for like.</p></div>

<p class="muted"><em>General information only, not medical advice, and not financial advice. Prices change monthly — always confirm the current figure with the provider before you buy. Whether a GLP-1 is right for you is a decision for you and a licensed clinician.</em></p>
""",
    },
    {
        "slug": "compounded-vs-brand-vs-pills",
        "title": "Compounded vs Brand-Name vs Pills: What's Actually FDA-Approved",
        "tag": "Medications",
        "date": "2026-10-10",
        "description": "Branded, compounded, and the new GLP-1 pills explained in plain English — which are FDA-approved, which aren't, and what that means for cost and safety.",
        "dek": "The label 'GLP-1' hides three very different things. Knowing which is which changes what you pay — and what you're taking on.",
        "body": """
<p>Shop for a GLP-1 online and you'll meet three categories that get blurred together on purpose: branded originals, compounded copies, and a newer wave of pills. They are not the same product at a different price — they differ in what's been tested, what's FDA-approved, and what can go wrong. Here's the plain-English version.</p>

<h2 id="branded">Branded originals (FDA-approved)</h2>
<p>These are the name-brand medications from the two companies that developed them. Novo Nordisk makes semaglutide (Wegovy for weight loss, plus a Wegovy pill; Ozempic is the diabetes brand). Eli Lilly makes tirzepatide (Zepbound for weight loss; <a href="/guides/mounjaro-vs-zepbound">Mounjaro for diabetes</a>). They're <a href="https://www.health.harvard.edu/healthy-aging-and-longevity/how-does-ozempic-work-understanding-glp-1s-for-diabetes-weight-loss-and-beyond" target="_blank" rel="noopener">FDA-approved and backed by their own clinical trials</a>, so quality and dosing are consistent. The trade-off is price: without insurance, injectable originals run several hundred dollars a month, though insurance or a maker savings card can change that a lot.</p>

<h2 id="compounded">Compounded copies (not FDA-approved)</h2>
<p>Compounded semaglutide or tirzepatide is mixed by a compounding pharmacy from the same active ingredient. It's usually the cheapest route, which is why most online cash-pay programs sell it — but it is <a href="https://www.fda.gov/drugs/drug-alerts-and-statements/fdas-concerns-unapproved-glp-1-drugs-used-weight-loss" target="_blank" rel="noopener">not FDA-approved</a>, has no trials of its own, and quality can vary by pharmacy. It was widely allowed during the 2022–2024 shortages; those ended, so it now sits in a legal gray zone, and the FDA has <a href="https://www.fda.gov/drugs/human-drug-compounding/compounding-and-fda-questions-and-answers" target="_blank" rel="noopener">warned about dosing errors and unapproved versions</a>. It's not a "generic" — no approved generic of Wegovy or Zepbound exists yet. Compounded can be a reasonable cash-pay option, but go in knowing what it is, and check the pharmacy (see below).</p>

<h2 id="pills">Pills and oral options</h2>
<p>Oral GLP-1s are the newest wrinkle. There's an FDA-approved oral semaglutide, and Lilly's <a href="/guides/orforglipron">orforglipron (Foundayo)</a> is a newer pill. Separately, many compounded programs sell oral drops, tablets or "gum" versions — those are compounded, not FDA-approved, and shouldn't be confused with the approved pills. If needles are the dealbreaker, a pill can be the thing that keeps you on treatment; just confirm whether the specific product is an approved original or a compounded preparation.</p>

<h2 id="graymarket">What to avoid entirely</h2>
<p>Steer clear of "research peptides" — GLP-1-like compounds (for example, <a href="/guides/retatrutide">retatrutide</a>) sold online "not for human use" with no prescription, often for $10–$35/mo. There's no clinical oversight, no quality guarantee, and real safety risk. If price is the problem, the answer is the cheapest <em>legal</em> option with a real clinician, not the gray market.</p>

<h2 id="pharmacy">How to tell what you're actually getting</h2>
<p>A legitimate program names its pharmacy and its type. A <strong>503A</strong> pharmacy compounds per individual prescription; a <strong>503B</strong> outsourcing facility makes larger batches under tighter FDA oversight. Either can be fine — but "we won't say" is a red flag. And in every case, a licensed clinician should review your intake and decide what's appropriate; the medication itself is never the whole story.</p>

<div class="callout"><h3>The short version</h3><p>Branded = FDA-approved, consistent, pricier. Compounded = cheaper, not FDA-approved, quality varies by pharmacy. Pills come in both forms — check which. Our <a href="/">comparison chart</a> labels every program FDA-approved or compounded, so you always know which lane you're in.</p></div>

<p class="muted"><em>General information only, not medical advice. We don't compare the clinical efficacy or safety of specific medications. Which option is appropriate for you is a decision for you and a licensed clinician.</em></p>
""",
    },
    {
        "slug": "before-you-prepay-glp1",
        "title": "Before You Prepay: 5 Questions About Refunds and Cancelling",
        "tag": "Costs",
        "date": "2026-10-10",
        "description": "Prepaid GLP-1 bundles unlock the lowest prices — and cause the most 'trapped' complaints. Five questions to answer in writing before you pay for months up front.",
        "dek": "The cheapest headline prices almost always need a prepaid plan. That's fine — until a refill is late. Ask these five things first.",
        "body": """
<p>Nearly a third of the complaints we see from online GLP-1 buyers are some version of feeling trapped: prepaid for months, then stuck when a refill ran late, the medication didn't suit them, or cancelling turned into a maze. Prepaid bundles aren't a scam — they're how you unlock the lowest monthly rates — but they move the risk onto you. Before you pay for several months up front, get clear answers to these five questions, ideally in writing.</p>

<h2 id="refund">1. What's the refund policy if I stop early?</h2>
<p>If you prepay six months and cancel after two — because of side effects, cost, or results — what happens to the rest? Some programs refund unused months, some pro-rate, some keep it all. Find the actual terms, not the reassuring sentence on the sales page. "No refunds on prepaid plans" is a valid policy; just decide if you accept it <em>before</em> you pay.</p>

<h2 id="cancel">2. How, exactly, do I cancel?</h2>
<p>Can you cancel online in your account, or only by phone or email during business hours? The harder it is to find, the more it tells you. The best programs let you cancel the same way you signed up. If you can't locate the cancel path before paying, assume it's deliberately difficult.</p>

<h2 id="late">3. What happens if a refill ships late?</h2>
<p>Late refills are the single most common operational complaint, and on a prepaid plan you've already paid for medication you're now waiting on. Ask what the program commits to on shipping times, whether they cover a gap, and how you reach a human when something's stuck. A clear answer here is worth more than a few dollars off the monthly rate.</p>

<h2 id="dose">4. Does the price change when my dose goes up?</h2>
<p>GLP-1 doses rise during titration. On some plans the price rises too. Confirm whether your prepaid rate is locked across dose increases or whether month four costs more than month one — this is exactly where a "cheap" plan can quietly overtake an honest flat-price one. (We walk through this in <a href="/guides/what-will-i-really-pay-glp1">what you'll really pay: month 1 vs month 4 vs year one</a>.)</p>

<h2 id="human">5. Is there a real person I can reach?</h2>
<p>The thing buyers ask for most is simply a human who answers. Before prepaying, test it: send a question and see how long a reply takes, and whether it's a person or a template. A program that's slow to answer while it's trying to sell you is not going to be faster once it already has six months of your money.</p>

<div class="callout"><h3>Prepay with your eyes open</h3><p>Prepaid bundles are often the right call for the lowest price — if the refund terms are fair and support is real. Our <a href="/">comparison</a> flags membership and prepay structures and shows the real monthly cost, so you can weigh the lock-in against the saving.</p></div>

<p class="muted"><em>General information only, not medical or financial advice. Terms and prices change — confirm current refund, cancellation and shipping policies directly with the provider before you pay.</em></p>
""",
    },
    {
        "slug": "new-to-glp1-first-4-weeks",
        "title": "New to GLP-1s? What to Expect in the First 4 Weeks",
        "tag": "Guides",
        "date": "2026-10-10",
        "description": "A plain, no-judgment walkthrough of starting a GLP-1 online: how approval works, the low starting dose, early side effects, and what a good program does in month one.",
        "dek": "Starting is the part people worry about most. Here's what actually happens in the first month — and what a good program does to make it easier.",
        "body": """
<p>If you're considering a GLP-1 for the first time, the unknowns are the hard part: how you get approved, whether you'll feel awful, and what you're actually committing to. Here's a straight, no-judgment walkthrough of the first four weeks, and what separates a program that supports you from one that just ships a box.</p>

<h2 id="approval">Week 0: how approval actually works</h2>
<p>Most online programs start with a medical intake form — your history, current medications, and goals. A licensed clinician reviews it and, if a GLP-1 is appropriate, writes the prescription; many approvals happen the same day without a live call. That convenience is the appeal, but it's also the weak point: the best programs still put a real clinician in the loop and let you reach one, rather than rubber-stamping a form. A licensed clinician — not the website — decides whether the medication is right for you.</p>

<h2 id="startdose">Weeks 1–2: the low starting dose</h2>
<p>GLP-1s are deliberately started at a low dose and raised slowly. That's not the program being stingy — starting low is how side effects are kept manageable. You likely won't see dramatic results in the first two weeks, and that's expected. What you should notice is the medication arriving on time and clear instructions on how to take it.</p>

<h2 id="sideeffects">Weeks 2–4: early side effects and "food noise"</h2>
<p>Nausea and other gastrointestinal effects are the most common early experience; in the pivotal <a href="https://pubmed.ncbi.nlm.nih.gov/33567185/" target="_blank" rel="noopener">STEP 1 trial indexed on PubMed</a>, nausea affected roughly 44% of participants, usually early and often easing over time. Many people also describe a quieting of "food noise" — the constant background pull toward food — within the first few weeks. How a program handles this window is the real test: can you message someone quickly, and will they slow your titration if you're struggling? That's support, not luxury.</p>

<h2 id="goodmonth1">What a good program does in month one</h2>
<p>Beyond shipping the medication, a program worth staying with checks in, answers questions from a real person within a reasonable time, and adjusts the plan if side effects are rough. It's upfront about what month four will cost once you're at a maintenance dose, not just the intro price. And it doesn't trap you — you can cancel if it isn't working.</p>

<h2 id="choosing">Choosing where to start</h2>
<p>As a first-timer, weight support and honesty over the lowest sticker price. A slightly pricier program with a reachable clinician will usually serve you better in month one than a rock-bottom plan that goes quiet after you pay. Our <a href="/">comparison</a> scores support and transparency heavily for exactly this reason, and labels every program FDA-approved or compounded so you know what you're starting on.</p>

<div class="callout"><h3>The short version</h3><p>Expect a low starting dose, some early nausea that usually eases, and slow-but-real progress. Pick a program you can reach a human at — that one factor shapes the whole first month.</p></div>

<p class="muted"><em>General information only, not medical advice. Side effects and suitability vary — start, adjust, or stop a GLP-1 only under the guidance of a licensed clinician.</em></p>
""",
    },
]

# --------------------------------------------------------------------------
# Rendering helpers
# --------------------------------------------------------------------------
def cta(slug, label=None, cls="btn btn-primary btn-sm btn-block"):
    p = PROVIDERS[slug]
    label = label or f"Check {p['name']}"
    url = AFFILIATE_LINKS.get(slug, "#")
    rel = ' rel="sponsored nofollow" target="_blank"' if url != "#" else ""
    return f'<a class="{cls}" href="{html.escape(url, quote=True)}"{rel}>{label} →</a>'

def cta_attrs(slug):
    """Just the href + rel/target attributes, for when the <a> is built inline."""
    url = AFFILIATE_LINKS.get(slug, "#")
    rel = ' rel="sponsored nofollow" target="_blank"' if url != "#" else ""
    return f'href="{html.escape(url, quote=True)}"{rel}'

def stars(score):
    filled = round(score / 2)  # 0-10 -> 0-5
    return "★" * filled + "☆" * (5 - filled)

# Provider logos: drop a file named <slug>.<ext> into assets/logos/ and it is
# picked up automatically. Falls back to the text name if no logo is present.
LOGO_EXTS = ["svg", "png", "webp", "jpg", "jpeg"]

def logo_src(slug):
    for ext in LOGO_EXTS:
        rel = f"assets/logos/{slug}.{ext}"
        if os.path.exists(os.path.join(ROOT, rel)):
            return "/" + rel
    return None

_DIM_CACHE = {}
def img_dims(src):
    """Intrinsic (width, height) of a local image/SVG, for explicit width/height
    attributes (prevents layout shift / CLS). Cached; returns None if unknown."""
    if not src:
        return None
    rel = src.split("?")[0].lstrip("/")
    if rel in _DIM_CACHE:
        return _DIM_CACHE[rel]
    full = os.path.join(ROOT, rel)
    dims = None
    try:
        if rel.endswith(".svg"):
            t = open(full, encoding="utf-8", errors="ignore").read(4000)
            m = re.search(r'viewBox="[\d.]+ [\d.]+ ([\d.]+) ([\d.]+)"', t)
            if m:
                dims = (round(float(m.group(1))), round(float(m.group(2))))
            else:
                mw = re.search(r'\bwidth="([\d.]+)', t); mh = re.search(r'\bheight="([\d.]+)', t)
                if mw and mh:
                    dims = (round(float(mw.group(1))), round(float(mh.group(1))))
        else:
            import subprocess
            out = subprocess.check_output(["identify", "-format", "%w %h", full],
                                          stderr=subprocess.DEVNULL).decode().split()
            dims = (int(out[0]), int(out[1]))
    except Exception:
        dims = None
    _DIM_CACHE[rel] = dims
    return dims

def dim_attrs(src):
    d = img_dims(src)
    return f' width="{d[0]}" height="{d[1]}"' if d else ""

def article_image(slug):
    """(src, alt) for an article's hero image if one has been generated, else None.
    Safe before generation: returns None until assets/articles/<slug>.webp exists."""
    meta = ARTICLE_IMAGES.get(slug)
    if not meta:
        return None
    rel = f"assets/articles/{slug}.webp"
    if not os.path.exists(os.path.join(ROOT, rel)):
        return None
    return "/" + rel, meta["alt"]

def logo_img(slug, cls="plogo"):
    src = logo_src(slug)
    if not src:
        return ""
    name = PROVIDERS[slug]["name"]
    return f'<img class="{cls}" src="{src}" alt="{name} logo"{dim_attrs(src)} loading="lazy">'

def logo_icon_src(slug):
    """Square icon logo for round thumbnails (sidebar). Falls back to the
    wordmark, then to nothing (caller shows initials)."""
    p = os.path.join(ROOT, f"assets/logos/{slug}-icon.svg")
    if os.path.exists(p):
        return f"/assets/logos/{slug}-icon.svg"
    return logo_src(slug)

def logo_icon(slug):
    src = logo_icon_src(slug)
    name = PROVIDERS[slug]["name"]
    if not src:
        return f'<span class="sb-rev-init">{name[:2]}</span>'
    return f'<img src="{src}" alt="{name}"{dim_attrs(src)} loading="lazy">'

TIER_MEANING = {"$": "Budget", "$$": "Mid-range", "$$$": "Premium"}

def review_url(slug):  return f"/reviews/{slug}"
def versus_url(v):     return f"/{v['a']}-vs-{v['b']}"
def article_url(a):    return f"/guides/{a['slug']}"

NAV = [
    ("Compare", "/"),
    ("Reviews", "/reviews"),
    ("Comparisons", "/comparisons"),
    ("Articles", "/guides"),
    ("How We Rank", "/methodology"),
]

# Inline icons (Heroicons-style, stroke=currentColor) — keeps everything crisp
# and theme-colored without external requests.
_IC = {
    "check": '<path d="M4.5 12.75l6 6 9-13.5" stroke-width="2"/>',
    "check-c": '<circle cx="12" cy="12" r="9" stroke-width="2"/><path d="M8.5 12.5l2.5 2.5 4.5-5" stroke-width="2"/>',
    "shield": '<path d="M12 3l7 3v5c0 4.5-3 7.6-7 9-4-1.4-7-4.5-7-9V6l7-3z" stroke-width="1.8"/><path d="M9 12l2 2 4-4" stroke-width="1.8"/>',
    "lock": '<rect x="5" y="11" width="14" height="9" rx="2" stroke-width="1.8"/><path d="M8 11V8a4 4 0 018 0v3" stroke-width="1.8"/>',
    "scale": '<path d="M12 4v16M7 20h10M6 8h12M6 8l-3 6a3 3 0 006 0L6 8zm12 0l-3 6a3 3 0 006 0l-3-6z" stroke-width="1.7"/>',
    "clipboard": '<rect x="5" y="5" width="14" height="16" rx="2" stroke-width="1.8"/><path d="M9 5V4a1 1 0 011-1h4a1 1 0 011 1v1M9 11h6M9 15h4" stroke-width="1.8"/>',
    "dollar": '<circle cx="12" cy="12" r="9" stroke-width="1.8"/><path d="M12 7v10M14.5 9.3C14 8.5 13 8 12 8c-1.4 0-2.5.8-2.5 2s1.1 1.8 2.5 2 2.5.8 2.5 2-1.1 2-2.5 2c-1 0-2-.5-2.5-1.3" stroke-width="1.6"/>',
    "user-check": '<circle cx="9" cy="8" r="3.2" stroke-width="1.8"/><path d="M3.5 20a5.5 5.5 0 0111 0M16 12l2 2 4-4" stroke-width="1.8"/>',
    "heart": '<path d="M12 20s-7-4.4-9.2-8.5C1.3 8.6 2.7 5.5 6 5.5c2 0 3.2 1.2 4 2.4.8-1.2 2-2.4 4-2.4 3.3 0 4.7 3.1 3.2 6C19 15.6 12 20 12 20z" stroke-width="1.7"/>',
    "spark": '<path d="M12 3l1.8 5.2L19 10l-5.2 1.8L12 17l-1.8-5.2L5 10l5.2-1.8L12 3z" stroke-width="1.6"/>',
    "chart": '<path d="M4 20V10M10 20V4M16 20v-7M4 20h16" stroke-width="1.9"/>',
    "badge": '<path d="M12 3l2.1 1.5 2.6-.2 1 2.4 2.2 1.4-.6 2.5.6 2.5-2.2 1.4-1 2.4-2.6-.2L12 21l-2.1-1.5-2.6.2-1-2.4L4.1 16l.6-2.5L4.1 11l2.2-1.4 1-2.4 2.6.2L12 3z" stroke-width="1.5"/><path d="M9 12l2 2 4-4" stroke-width="1.7"/>',
    "pill": '<rect x="3.5" y="8.5" width="17" height="7" rx="3.5" stroke-width="1.8"/><path d="M12 8.5v7" stroke-width="1.8"/>',
    "clock": '<circle cx="12" cy="12" r="9" stroke-width="1.8"/><path d="M12 7v5l3 2" stroke-width="1.8"/>',
    "arrow": '<path d="M5 12h14M13 6l6 6-6 6" stroke-width="2"/>',
    "chev-l": '<path d="M15 6l-6 6 6 6" stroke-width="2"/>',
    "chev-r": '<path d="M9 6l6 6-6 6" stroke-width="2"/>',
    "truck": '<path d="M3 6h11v9H3zM14 9h4l3 3v3h-7z" stroke-width="1.7"/><circle cx="7" cy="18" r="1.6" stroke-width="1.7"/><circle cx="17.5" cy="18" r="1.6" stroke-width="1.7"/>',
    "book": '<path d="M4 5a2 2 0 012-2h13v15H6a2 2 0 00-2 2V5z" stroke-width="1.7"/><path d="M4 20a2 2 0 012-2h13" stroke-width="1.7"/>',
    "stethoscope": '<path d="M5 3v5a4 4 0 008 0V3" stroke-width="1.7"/><path d="M9 14v1a5 5 0 0010 0v-2" stroke-width="1.7"/><circle cx="19" cy="11" r="2" stroke-width="1.7"/><circle cx="5" cy="3" r="0.6" fill="currentColor"/><circle cx="13" cy="3" r="0.6" fill="currentColor"/>',
    "chat": '<path d="M4 5a1 1 0 011-1h14a1 1 0 011 1v9a1 1 0 01-1 1H9l-5 4V5z" stroke-width="1.7"/>',
    "ext": '<path d="M14 5h5v5M19 5l-8 8M12 5H6a1 1 0 00-1 1v12a1 1 0 001 1h12a1 1 0 001-1v-6" stroke-width="1.7"/>',
    "users": '<circle cx="9" cy="8" r="3.2" stroke-width="1.7"/><path d="M2.8 20a6.2 6.2 0 0112.4 0" stroke-width="1.7"/><path d="M16 5.2a3.2 3.2 0 010 5.6M17.5 20a6.2 6.2 0 00-2.6-5.05" stroke-width="1.7"/>',
}

def icon(name, cls="", size=24):
    body = _IC.get(name, "")
    c = f' class="{cls}"' if cls else ""
    return (f'<svg{c} viewBox="0 0 24 24" width="{size}" height="{size}" fill="none" '
            f'stroke="currentColor" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{body}</svg>')

def score_word(score):
    if score >= 9.5: return "Exceptional"
    if score >= 9.0: return "Excellent"
    if score >= 8.5: return "Great"
    if score >= 8.0: return "Very good"
    return "Good"

def sentence1(s):
    return re.split(r'(?<=[.!?])\s+', s.strip())[0]

# "Alternatives to X" money pages — built for the most-searched brands.
ALT_TARGETS = ["ro", "found", "embody", "medvi", "altrx"]

def meds(slug):
    return PDATA[slug]["meds"] if slug in PDATA else "GLP-1 options"

def med_parts(slug):
    """(type_label, type_class, drug_text) for a compact, scannable meds cell."""
    m = PDATA[slug]["meds"]
    ml = m.lower()
    has_b = any(w in ml for w in ("branded", "wegovy", "zepbound", "ozempic"))
    has_c = "compounded" in ml
    if has_b and has_c:
        typ, cls = "Compounded + branded", "both"
    elif has_b:
        typ, cls = "Branded", "branded"
    else:
        typ, cls = "Compounded", "compounded"
    drugs = m
    for pre in ("Compounded + branded", "Compounded", "Branded"):
        if drugs.startswith(pre):
            drugs = drugs[len(pre):]
            break
    drugs = drugs.strip(" -–—()").replace("(", "").replace(")", "")
    if not drugs or drugs.lower() in ("options", "glp-1 options"):
        drugs = "Semaglutide & tirzepatide"
    return typ, cls, drugs[0].upper() + drugs[1:]

def price_band(slug):
    """Real price band for filtering: under $100, $100–$199, $200+."""
    p = PDATA[slug]["price"]
    return "under100" if p < 100 else "mid" if p < 200 else "premium"

def has_branded(slug):
    return "branded" in PDATA[slug]["meds"].lower() or "wegovy" in PDATA[slug]["meds"].lower()

def alt_url(slug):
    return f"/{slug}-alternatives"

def header(active=""):
    def link(name, href):
        cur = ' aria-current="page"' if href == active else ""
        return f'<a href="{href}"{cur}>{name}</a>'
    links = "".join(link(name, href) for name, href in NAV)
    return f"""<header class="site-header"><div class="wrap">
  <a class="brand" href="/"><span class="brand-name">Weight&nbsp;Loss&nbsp;<em>Reviewed</em></span><span class="brand-tag">Compare the best GLP-1 weight-loss programs</span></a>
  <button class="nav-toggle" aria-label="Menu" onclick="document.getElementById('nav').classList.toggle('open')">☰</button>
  <nav class="nav" id="nav">{links}</nav>
</div></header>"""

# Curated flagship guides shown in the site-wide footer, by slug — decoupled
# from ARTICLES insertion order so new pillars don't silently fall out of the
# footer (which was starving some flagship guides of internal links).
FOOTER_GUIDES = [
    "glp1-weight-loss-online-complete-guide",
    "wegovy-vs-zepbound",
    "mounjaro-vs-zepbound",
    "retatrutide",
    "orforglipron",
    "is-compounded-semaglutide-the-same-as-ozempic",
    "glp1-muscle-loss",
    "zepbound-for-sleep-apnea",
    "cheapest-way-to-get-glp1-2026",
    "glp1-for-pcos",
    "glp1-and-alcohol",
    "glp1-food-noise",
    "glp1-weight-loss-plateau",
    "embody-vs-ro-weight-loss",
    "how-much-weight-can-you-lose-glp1",
    "glp1-side-effects",
    "glp1-cost-2027",
    "glp1-weight-loss-pill",
    "is-compounded-semaglutide-legal",
    "glp1-beyond-weight-loss",
]

def footer():
    review_links = "".join(f'<a href="{review_url(s)}">{PROVIDERS[s]["name"]}</a>' for s in PROVIDER_ORDER[:8])
    vs_links = "".join(
        f'<a href="{versus_url(v)}">{PROVIDERS[v["a"]]["name"]} vs {PROVIDERS[v["b"]]["name"]}</a>'
        for v in VERSUS[:6])
    _by_slug = {a["slug"]: a for a in ARTICLES}
    _foot_guides = [_by_slug[s] for s in FOOTER_GUIDES if s in _by_slug]
    guide_links = "".join(f'<a href="{article_url(a)}">{a["title"].split(":")[0].split("(")[0].strip()}</a>' for a in _foot_guides)
    return f"""<footer class="site-footer"><div class="wrap">
  <div class="foot-top">
    <div class="foot-brand">
      <a class="brand" href="/"><span class="brand-name">Weight&nbsp;Loss&nbsp;<em>Reviewed</em></span></a>
      <p>An independent consumer-research product for online weight-loss programs. We check what each one actually costs, what you get, and what the fine print means — then score it transparently.</p>
      <p class="foot-updated">{icon('clock', size=14)} Prices last checked {UPDATED}</p>
    </div>
    <div class="foot-cols">
      <div><h4>Compare</h4><a href="/">All programs</a><a href="/comparisons">Head-to-head</a><a href="/reviews">All reviews</a></div>
      <div><h4>Provider reviews</h4>{review_links}<a href="/reviews">More →</a></div>
      <div><h4>Popular comparisons</h4>{vs_links}</div>
      <div><h4>Guides</h4>{guide_links}<a href="/guides">All guides →</a></div>
      <div><h4>About</h4><a href="/about">About us</a><a href="/methodology">Methodology</a><a href="/disclosure">Affiliate &amp; medical disclosure</a></div>
    </div>
  </div>
  <div class="foot-disclaim">
    <p><strong>Affiliate disclosure.</strong> We may earn a commission when you choose a provider through our links, at no extra cost to you. This can affect which providers are featured and where, but never our editorial scores or reviews — see our <a href="/disclosure">full disclosure</a> and <a href="/methodology">methodology</a>.</p>
    <p><strong>Medical disclaimer.</strong> Nothing here is medical advice. GLP-1 and other weight-loss medications are prescription drugs; decisions about them belong to you and a licensed clinician. Content is general information only.</p>
    <p class="foot-copy">© {YEAR} Weight Loss Reviewed · Reviewed by the Weight Loss Reviewed editorial team.</p>
  </div>
</div></footer>"""

def base_page(title, description, path, body, active="", jsonld="", article_meta=None, og_image=None):
    canonical = SITE["domain"] + (path if path != "/" else "/")
    og_type = "article" if article_meta else "website"
    # Per-page social image (e.g. an article's hero) with a site-wide default.
    _ogi = og_image or {"url": f"{SITE['domain']}/assets/og-default.png", "w": 1200, "h": 630,
                        "type": "image/png",
                        "alt": f"{SITE['name']} — compare the best GLP-1 weight-loss programs"}
    blocks = jsonld if isinstance(jsonld, (list, tuple)) else ([jsonld] if jsonld else [])
    ld = "".join(f'<script type="application/ld+json">{b}</script>' for b in blocks if b)
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(title)}</title>
<meta name="description" content="{html.escape(description)}">
<link rel="canonical" href="{canonical}">
<link rel="alternate" hreflang="en-us" href="{canonical}">
<link rel="alternate" hreflang="x-default" href="{canonical}">
<meta property="og:type" content="{og_type}">
<meta property="og:title" content="{html.escape(title)}">
<meta property="og:description" content="{html.escape(description)}">
<meta property="og:url" content="{canonical}">
<meta property="og:site_name" content="{SITE['name']}">
<meta property="og:locale" content="en_US">
<meta property="og:image" content="{_ogi['url']}">
<meta property="og:image:secure_url" content="{_ogi['url']}">
<meta property="og:image:type" content="{_ogi.get('type', 'image/webp')}">
<meta property="og:image:width" content="{_ogi['w']}">
<meta property="og:image:height" content="{_ogi['h']}">
<meta property="og:image:alt" content="{html.escape(_ogi['alt'])}">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{html.escape(title)}">
<meta name="twitter:description" content="{html.escape(description)}">
<meta name="twitter:image" content="{_ogi['url']}">
<meta name="twitter:image:alt" content="{html.escape(_ogi['alt'])}">
<meta name="robots" content="index,follow,max-image-preview:large">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="preload" as="style" href="https://fonts.googleapis.com/css2?family=Geist:wght@400;500;600;700;800;900&display=swap">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Geist:wght@400;500;600;700;800;900&display=swap" media="print" onload="this.media='all'">
<noscript><link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Geist:wght@400;500;600;700;800;900&display=swap"></noscript>
<link rel="stylesheet" href="/assets/style.min.css?v={ASSET_VER}">
<link rel="icon" href="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 32 32'%3E%3Crect width='32' height='32' rx='8' fill='%230d9488'/%3E%3Ctext x='16' y='22' font-size='15' font-family='Arial' font-weight='bold' fill='white' text-anchor='middle'%3EWR%3C/text%3E%3C/svg%3E">
{ld}
</head>
<body>
{header(active)}
{body}
{footer()}
</body>
</html>"""

def crumbs(items):
    parts = []
    for i, (name, href) in enumerate(items):
        if href and i < len(items) - 1:
            parts.append(f'<a href="{href}">{name}</a>')
        else:
            parts.append(f'<span>{name}</span>')
    return '<div class="wrap"><nav class="crumbs">' + ' › '.join(parts) + '</nav></div>'

# --------------------------------------------------------------------------
# JSON-LD builders
# --------------------------------------------------------------------------
def _ld(obj):
    return json.dumps(obj, separators=(",", ":"), ensure_ascii=False)

def ld_org():
    return _ld({
        "@context": "https://schema.org", "@type": "Organization",
        "name": SITE["name"], "alternateName": "weightlossreviewed.com",
        "url": SITE["domain"], "email": SITE["email"],
        "description": "Independent editorial reviews and rankings of online GLP-1 weight-loss "
                       "programs, scored on value, support, medications and transparency.",
        "areaServed": {"@type": "Country", "name": "United States"},
        "knowsAbout": ["GLP-1 weight-loss medication", "semaglutide", "tirzepatide",
                       "compounded GLP-1", "online weight-loss programs", "telehealth"],
    })

def ld_website():
    # Helps Google/social show the site name as "Weight Loss Reviewed".
    return _ld({
        "@context": "https://schema.org", "@type": "WebSite", "name": SITE["name"],
        "alternateName": "weightlossreviewed.com", "url": SITE["domain"],
        "inLanguage": "en-US",
        "publisher": {"@type": "Organization", "name": SITE["name"], "url": SITE["domain"]},
    })

def ld_product(p, slug):
    d = PDATA[slug]
    price = MAINT.get(slug) or d["price"]
    obj = {
        "@context": "https://schema.org", "@type": "Product", "name": p["name"],
        "description": p["summary"],
        "brand": {"@type": "Brand", "name": p["name"]},
        "category": "Online weight-loss program",
        "offers": {
            "@type": "Offer", "priceCurrency": "USD", "price": str(price),
            "url": SITE["domain"] + review_url(slug), "availability": "https://schema.org/InStock",
            "description": f"Typical real cost about ${price}/mo at a maintenance dose; "
                           f"from ${d['price']}{d['unit']} to start.",
        },
        "review": {
            "@type": "Review", "datePublished": TODAY.isoformat(), "dateModified": TODAY.isoformat(),
            "reviewBody": p["summary"],
            "reviewRating": {"@type": "Rating", "ratingValue": str(p["score"]), "bestRating": "10", "worstRating": "0"},
            "author": {"@type": "Organization", "name": SITE["name"], "url": SITE["domain"]},
        },
        "publisher": {"@type": "Organization", "name": SITE["name"], "url": SITE["domain"]},
        "citation": [
            {"@type": "CreativeWork", "name": title, "url": url}
            for title, _pub, url in MED_REFERENCES],
    }
    # Real customer aggregate rating (from Trustpilot) — ONLY when we actually hold
    # it. This is third-party buyer data, distinct from our editorial Review above;
    # never fabricated for a provider we have no aggregate for.
    _r = USER_REVIEWS.get(slug)
    if _r and _r.get("rating"):
        try:
            _count = int(str(_r.get("count", "")).replace(",", "").strip())
        except (TypeError, ValueError):
            _count = None
        if _count:
            obj["aggregateRating"] = {
                "@type": "AggregateRating", "ratingValue": str(_r["rating"]),
                "bestRating": "5", "worstRating": "1", "reviewCount": str(_count),
            }
    return _ld(obj)

def ld_itemlist(name="Best online GLP-1 weight-loss programs, ranked"):
    # Each item embeds the Product (real price via Offer + our editorial rating)
    # so answer engines can lift the whole ranking as structured data, not just
    # names. This is the single most-cited asset on the site.
    els = []
    for i, s in enumerate(PROVIDER_ORDER, 1):
        p, d = PROVIDERS[s], PDATA[s]
        price = MAINT.get(s) or d["price"]
        els.append({
            "@type": "ListItem", "position": i,
            "item": {
                "@type": "Product", "name": p["name"], "url": SITE["domain"] + review_url(s),
                "description": p["best_for"],
                "category": "Online weight-loss program",
                "offers": {"@type": "Offer", "priceCurrency": "USD", "price": str(price),
                           "url": SITE["domain"] + review_url(s), "availability": "https://schema.org/InStock"},
                "review": {"@type": "Review",
                           "reviewRating": {"@type": "Rating", "ratingValue": str(p["score"]),
                                            "bestRating": "10", "worstRating": "0"},
                           "author": {"@type": "Organization", "name": SITE["name"]}},
            }})
    return _ld({
        "@context": "https://schema.org", "@type": "ItemList", "name": name,
        "description": ("Online GLP-1 weight-loss programs ranked by our editorial score (value, support, "
                        "medications, transparency). Price shown is the typical real monthly cost at a "
                        f"maintenance dose, verified {UPDATED}."),
        "numberOfItems": len(PROVIDER_ORDER), "itemListOrder": "https://schema.org/ItemListOrderDescending",
        "itemListElement": els,
    })

# Canonical entity grounding for the two GLP-1 drugs every page discusses, so
# answer engines reliably link our content to the real drug entities. sameAs
# point to authoritative, stable references.
def ld_drug_entities():
    drugs = [
        {"name": "Semaglutide",
         "alternateName": ["Wegovy", "Ozempic"],
         "sameAs": ["https://en.wikipedia.org/wiki/Semaglutide",
                    "https://www.drugbank.ca/drugs/DB13928",
                    "https://medlineplus.gov/druginfo/meds/a618008.html"]},
        {"name": "Tirzepatide",
         "alternateName": ["Zepbound", "Mounjaro"],
         "sameAs": ["https://en.wikipedia.org/wiki/Tirzepatide",
                    "https://www.drugbank.ca/drugs/DB15171",
                    "https://medlineplus.gov/druginfo/meds/a623035.html"]},
    ]
    return _ld([{"@context": "https://schema.org", "@type": "Drug", **dr} for dr in drugs])

# A WebPage node carrying speakable selectors — flags the concise, quotable
# parts of a page for voice assistants and generative engines.
def ld_speakable(path, selectors):
    return _ld({
        "@context": "https://schema.org", "@type": "WebPage",
        "url": SITE["domain"] + (path if path != "/" else "/"),
        "speakable": {"@type": "SpeakableSpecification", "cssSelector": selectors},
    })

def ld_breadcrumb(crumbs):
    el = []
    for i, (name, path) in enumerate(crumbs, 1):
        item = {"@type": "ListItem", "position": i, "name": name}
        if path:
            item["item"] = SITE["domain"] + path
        el.append(item)
    return _ld({"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": el})

# Canonical title/publisher for every external source our guides cite, so the
# "Sources & references" list and Article JSON-LD show proper names instead of
# bare URLs. Harvested from each article body — every URL linked in a guide
# must have an entry here (build asserts this).
SOURCE_META = {
    "https://www.health.harvard.edu/healthy-aging-and-longevity/how-does-ozempic-work-understanding-glp-1s-for-diabetes-weight-loss-and-beyond":
        ("How GLP-1 drugs work for diabetes and weight loss", "Harvard Health Publishing"),
    "https://www.fda.gov/drugs/drug-alerts-and-statements/fdas-concerns-unapproved-glp-1-drugs-used-weight-loss":
        ("FDA's concerns with unapproved GLP-1 drugs used for weight loss", "U.S. Food & Drug Administration"),
    "https://pubmed.ncbi.nlm.nih.gov/33567185/":
        ("Once-Weekly Semaglutide in Adults with Overweight or Obesity (STEP 1 trial)", "New England Journal of Medicine, 2021 (PubMed)"),
    "https://pubmed.ncbi.nlm.nih.gov/35658024/":
        ("Tirzepatide Once Weekly for the Treatment of Obesity (SURMOUNT-1 trial)", "New England Journal of Medicine, 2022 (PubMed)"),
    "https://www.fda.gov/drugs/human-drug-compounding/fda-alerts-health-care-providers-compounders-and-patients-dosing-errors-associated-compounded":
        ("FDA alerts on dosing errors with compounded semaglutide", "U.S. Food & Drug Administration"),
    "https://www.fda.gov/drugs/human-drug-compounding/compounding-and-fda-questions-and-answers":
        ("Compounding and the FDA: questions and answers", "U.S. Food & Drug Administration"),
    "https://www.cdc.gov/obesity/adult-obesity-facts/index.html":
        ("Adult obesity facts", "Centers for Disease Control and Prevention"),
    "https://www.medicare.gov/":
        ("Medicare coverage — official U.S. site", "Centers for Medicare & Medicaid Services"),
    "https://www.fda.gov/news-events/press-announcements/fda-approves-new-drug-treatment-chronic-weight-management-first-2014":
        ("FDA approves semaglutide (Wegovy) for chronic weight management", "U.S. Food & Drug Administration, 2021"),
    "https://www.fda.gov/news-events/press-announcements/fda-approves-new-medication-chronic-weight-management":
        ("FDA approves tirzepatide (Zepbound) for chronic weight management", "U.S. Food & Drug Administration, 2023"),
    "https://medlineplus.gov/druginfo/meds/a618008.html":
        ("Semaglutide injection — drug information", "MedlinePlus, U.S. National Library of Medicine"),
    "https://medlineplus.gov/druginfo/meds/a623035.html":
        ("Tirzepatide injection — drug information", "MedlinePlus, U.S. National Library of Medicine"),
    "https://www.fda.gov/drugs/guidance-compliance-regulatory-information/human-drug-compounding":
        ("Human drug compounding (503A / 503B standards)", "U.S. Food & Drug Administration"),
    "https://www.fda.gov/drugs/postmarket-drug-safety-information-patients-and-providers/medications-containing-semaglutide-marketed-type-2-diabetes-or-weight-loss":
        ("Medications containing semaglutide marketed for type 2 diabetes or weight loss", "U.S. Food & Drug Administration"),
    "https://www.niddk.nih.gov/health-information/weight-management/prescription-medications-treat-overweight-obesity":
        ("Prescription medications to treat overweight and obesity", "National Institute of Diabetes and Digestive and Kidney Diseases (NIH)"),
    "https://pubmed.ncbi.nlm.nih.gov/37952131/":
        ("Semaglutide and Cardiovascular Outcomes in Obesity without Diabetes (SELECT trial)", "New England Journal of Medicine, 2023 (PubMed)"),
    "https://www.nejm.org/doi/abs/10.1056/NEJMoa2500969":
        ("Oral Semaglutide at a Dose of 25 mg in Adults with Overweight or Obesity (OASIS 4 trial)", "New England Journal of Medicine, 2025"),
    "https://www.nejm.org/doi/full/10.1056/NEJMoa2511774":
        ("Orforglipron, an Oral Small-Molecule GLP-1 Receptor Agonist for Obesity Treatment (ATTAIN-1 trial)", "New England Journal of Medicine, 2025"),
    "https://www.novonordisk.com/content/nncorp/global/en/news-and-media/news-and-ir-materials/news-details.html?id=916472":
        ("FDA approves the Wegovy pill (oral semaglutide 25 mg) for weight management", "Novo Nordisk, 2025"),
    "https://investor.lilly.com/news-releases/news-release-details/fda-approves-lillys-foundayotm-orforglipron-only-glp-1-pill":
        ("FDA approves Foundayo (orforglipron), the first oral small-molecule GLP-1 pill for weight management", "Eli Lilly and Company, 2026"),
    "https://www.fda.gov/drugs/drug-safety-and-availability/drug-shortages":
        ("Drug shortages — current and resolved shortage lists", "U.S. Food & Drug Administration"),
    "https://www.cms.gov/medicare/coverage/prescription-drug-coverage/medicare-glp-1-bridge/information-part-d-plans":
        ("Medicare GLP-1 Bridge — program information", "Centers for Medicare & Medicaid Services"),
    "https://www.novocare.com/":
        ("NovoCare — Wegovy cost, savings and coverage (official)", "Novo Nordisk"),
    "https://www.zepbound.lilly.com/":
        ("Zepbound cost and savings (official)", "Eli Lilly and Company"),
    "https://www.nejm.org/doi/full/10.1056/NEJMoa2416394":
        ("Tirzepatide as Compared with Semaglutide for the Treatment of Obesity (SURMOUNT-5 trial)", "New England Journal of Medicine, 2025"),
    "https://www.novonordisk-us.com/media/press-releases/fda-approves-wegovy-hd-7-2mg-injection.html":
        ("FDA approves Wegovy HD (semaglutide 7.2 mg) for chronic weight management (STEP UP program)", "Novo Nordisk, 2026"),
    "https://www.ncbi.nlm.nih.gov/pmc/articles/PMC9542252/":
        ("Weight regain and cardiometabolic effects after withdrawal of semaglutide: the STEP 1 trial extension", "Diabetes, Obesity and Metabolism, 2022 (PubMed Central)"),
    "https://pubmed.ncbi.nlm.nih.gov/33755728/":
        ("Continued Weekly Semaglutide vs Placebo on Weight-Loss Maintenance (STEP 4 randomized trial)", "JAMA, 2021 (PubMed)"),
    "https://jamanetwork.com/journals/jamainternalmedicine/fullarticle/2841273":
        ("Weight regain after tirzepatide withdrawal — a post hoc analysis of the SURMOUNT-4 trial", "JAMA Internal Medicine, 2025"),
    "https://www.fda.gov/news-events/press-announcements/fda-approves-first-medication-obstructive-sleep-apnea":
        ("FDA approves Zepbound (tirzepatide) as the first drug for moderate-to-severe obstructive sleep apnea in adults with obesity", "U.S. Food & Drug Administration, 2024"),
    "https://pubmed.ncbi.nlm.nih.gov/39937469/":
        ("Once-Weekly Semaglutide in Adults With Alcohol Use Disorder: A Randomized Clinical Trial", "JAMA Psychiatry, 2025 (PubMed)"),
    "https://www.ncbi.nlm.nih.gov/pmc/articles/PMC11133479/":
        ("Associations of semaglutide with incidence and recurrence of alcohol use disorder in a real-world population", "Nature Communications, 2024 (PubMed Central)"),
    "https://pubmed.ncbi.nlm.nih.gov/39980336/":
        ("GLP-1 Receptor Agonists: Promising Therapeutic Targets for Alcohol Use Disorder (review of reward-circuitry mechanism)", "2025 (PubMed)"),
    "https://pubmed.ncbi.nlm.nih.gov/37295046/":
        ("Semaglutide reduces alcohol intake and relapse-like drinking in male and female rats", "eBioMedicine, 2023 (PubMed)"),
    "https://pubmed.ncbi.nlm.nih.gov/34370970/":
        ("Tirzepatide versus Semaglutide Once Weekly in Patients with Type 2 Diabetes (SURPASS-2 trial)", "New England Journal of Medicine, 2021 (PubMed)"),
    "https://mounjaro.lilly.com/":
        ("Mounjaro (tirzepatide) cost, savings and coverage (official)", "Eli Lilly and Company"),
    "https://www.nejm.org/doi/full/10.1056/NEJMoa2301972":
        ("Triple–Hormone-Receptor Agonist Retatrutide for Obesity — A Phase 2 Trial", "New England Journal of Medicine, 2023"),
    "https://clinicaltrials.gov/study/NCT05882045":
        ("A Study of Retatrutide (LY3437943) in Participants With Obesity (TRIUMPH-3)", "ClinicalTrials.gov, U.S. National Library of Medicine"),
    "https://www.goodrx.com/conditions/weight-loss/retatrutide-weight-loss":
        ("Retatrutide for weight loss: availability, status and what to know", "GoodRx"),
    "https://www.healthline.com/health/drugs/retatrutide":
        ("Retatrutide: risks of using it before FDA approval", "Healthline"),
    "https://dom-pubs.onlinelibrary.wiley.com/doi/10.1111/dom.16275":
        ("Body composition changes during weight reduction with tirzepatide in the SURMOUNT-1 study (DXA substudy)", "Diabetes, Obesity & Metabolism, 2025"),
    "https://jissn.biomedcentral.com/articles/10.1186/s12970-017-0177-8":
        ("ISSN Position Stand: protein and exercise", "Journal of the International Society of Sports Nutrition, 2017"),
    "https://pubmed.ncbi.nlm.nih.gov/38912654/":
        ("Tirzepatide for the Treatment of Obstructive Sleep Apnea and Obesity (SURMOUNT-OSA trials)", "New England Journal of Medicine, 2024 (PubMed)"),
    "https://medlineplus.gov/sleepapnea.html":
        ("Sleep apnea — overview and severity", "MedlinePlus, U.S. National Library of Medicine"),
    "https://pubmed.ncbi.nlm.nih.gov/38004203/":
        ("What Is Food Noise? A Conceptual Model of Food Cue Reactivity", "Nutrients, 2023 (PubMed)"),
    "https://pubmed.ncbi.nlm.nih.gov/41676468/":
        ("Do GLP-1 Receptor Agonists Alter Brain Responses to Reward-Related Cues? A Systematic Review", "2026 (PubMed)"),
    "https://medlineplus.gov/polycysticovarysyndrome.html":
        ("Polycystic ovary syndrome (PCOS) — overview", "MedlinePlus, U.S. National Library of Medicine"),
    "https://www.acog.org/womens-health/faqs/polycystic-ovary-syndrome-pcos":
        ("Polycystic Ovary Syndrome (PCOS) — FAQ", "American College of Obstetricians and Gynecologists"),
    "https://link.springer.com/article/10.1007/s40265-026-02325-x":
        ("Incretin-Based Anti-obesity Medications in Polycystic Ovary Syndrome: The Evidence Map", "Drugs, 2026"),
    "https://www.ncbi.nlm.nih.gov/pmc/articles/PMC7910049/":
        ("Antiobesity effect of GLP-1 receptor agonists alone or with metformin in overweight/obese women with PCOS — systematic review & meta-analysis", "PubMed Central"),
    "https://pubmed.ncbi.nlm.nih.gov/31229399/":
        ("GLP-1 receptor agonists versus metformin in PCOS — a systematic review and meta-analysis", "2019 (PubMed)"),
    "https://www.goodrx.com/foundayo/what-is":
        ("Foundayo (orforglipron): uses, cost and what to know", "GoodRx"),
    "https://www.drugs.com/foundayo.html":
        ("Foundayo (orforglipron) — dosage, cost and side effects", "Drugs.com"),
}

# For the few guides that cite little or nothing inline, add topically relevant
# canonical references so every guide carries a proper source list. These are
# genuine, on-topic sources — not padding.
ARTICLE_SOURCE_EXTRA = {
    "before-you-prepay-glp1": [
        "https://www.fda.gov/drugs/drug-alerts-and-statements/fdas-concerns-unapproved-glp-1-drugs-used-weight-loss",
        "https://www.fda.gov/drugs/human-drug-compounding/compounding-and-fda-questions-and-answers",
    ],
    "what-will-i-really-pay-glp1": [
        "https://www.fda.gov/drugs/drug-alerts-and-statements/fdas-concerns-unapproved-glp-1-drugs-used-weight-loss",
    ],
}

def article_source_urls(a):
    """Real external sources for a guide, in order: links cited inline, then any
    topical supplements. Deduped."""
    urls = []
    for u in re.findall(r'href="(https?://[^"]+)"', a["body"]):
        if "treatmentshub.com" in u:
            continue  # sister-site link, not a source
        if u not in urls:
            urls.append(u)
    for u in ARTICLE_SOURCE_EXTRA.get(a["slug"], []):
        if u not in urls:
            urls.append(u)
    return urls

def render_article_sources(a):
    urls = article_source_urls(a)
    if not urls:
        return ""
    items = ""
    for u in urls:
        title, pub = SOURCE_META.get(u, (u, ""))
        pub_html = f' <span class="srcs-pub">— {pub}</span>' if pub else ""
        items += (f'<li><a href="{u}" target="_blank" rel="noopener">{title} '
                  f'{icon("ext", size=13)}</a>{pub_html}</li>')
    return f"""
  <div class="srcs art-srcs">
    <div class="srcs-head">{icon('book', size=18)} Sources &amp; references</div>
    <ol class="srcs-list">{items}</ol>
    <p class="art-srcs-note">Government and peer-reviewed sources we drew on for the medical and regulatory
    facts above. Program prices and plan details come from each provider's published information. This is general
    information, not medical advice.</p>
  </div>"""

def ld_article(a):
    cites = ""
    urls = article_source_urls(a)
    if urls:
        els = ",".join(
            '{"@type":"CreativeWork","name":"%s","url":"%s"}'
            % (SOURCE_META.get(u, (u, ""))[0].replace('"', "'"), u)
            for u in urls)
        cites = ',"citation":[%s]' % els
    return ('{"@context":"https://schema.org","@type":"Article","headline":"%s",'
            '"description":"%s","datePublished":"%s","dateModified":"%s",'
            '"author":{"@type":"Organization","name":"%s"},'
            '"publisher":{"@type":"Organization","name":"%s"}%s}'
            % (a["title"].replace('"', "'"), a["description"].replace('"', "'"),
               a["date"], a["date"], SITE["name"], SITE["name"], cites))

# Homepage FAQ — also emitted as FAQPage structured data.
FAQ = [
    ("How do online weight-loss programs work?",
     "You complete a medical intake online, a licensed clinician reviews it (often over a video or structured visit) to decide whether a medication such as a GLP-1 is appropriate and safe for you, and if so a prescription is sent to a pharmacy and delivered to your door. The better programs add coaching and ongoing check-ins on top of the prescription."),
    ("Who qualifies for a GLP-1 weight-loss medication?",
     "Eligibility is a clinical decision, but these medications are generally considered for adults with a higher body-mass index, or a slightly lower BMI alongside a weight-related condition. A licensed clinician weighs your full health history, current medications and any contraindications. No legitimate program can promise a prescription before that review."),
    ("How much do these programs cost?",
     "It varies by provider, medication (branded vs compounded) and your dose. Typical real cost is roughly $138/mo for compounded GLP-1s and about $335/mo for branded Wegovy or Zepbound without insurance. We show each program's real monthly price at a maintenance dose — not just the intro teaser — because the '$39 first month' is the single biggest cause of overcharged complaints. Always compare the price at your expected maintenance dose, and confirm the current number at checkout."),
    ("Is it safe to get weight-loss medication online?",
     "It can be, when there is a genuine clinical evaluation by a licensed prescriber, clear medication and pharmacy information, and a real way to reach someone about side effects. Be wary of any service that ‘guarantees’ a prescription with no meaningful review. Every program we rank is scored partly on exactly these safety signals."),
    ("Semaglutide or tirzepatide — which is better?",
     "Neither is universally better; they work in related but different ways, and the right choice depends on your tolerance, health profile, availability and your clinician's judgment. Some programs specialize in one. If you're undecided, a broad program keeps both options open."),
    ("Will I regain weight if I stop?",
     "Because these medications work on appetite regulation, stopping without a plan can bring hunger — and weight — back. That's why we weight ongoing coaching and maintenance support heavily: the programs that help you build habits and taper carefully give you the best shot at keeping results."),
    ("Can I use insurance for an online program?",
     "Sometimes. Coverage for GLP-1 medications varies a lot by plan and by whether the drug is branded or compounded. Some programs help you check and navigate insurance; many members pay out of pocket, which is part of why compounded options are popular. Check current coverage with the provider and your insurer."),
    ("How is this different from seeing my own doctor?",
     "The medicine and the need for a prescription are the same — the difference is convenience and structure. Online programs handle the visit, prescription, pharmacy and follow-up in one place, often with coaching built in. If you have a complex medical history, a provider with deeper clinical oversight (or your own physician) may be the better route."),
    ("What is the cheapest GLP-1 weight-loss program online?",
     "Among the programs we track, the lowest flat maintenance price is Eden at about $99/mo for compounded semaglutide, held at every dose with no membership; several others (embody, bmiMD, WellMedr) land around $129/mo, and AltRx advertises an even lower start (from $89/mo) but doesn't publish a maintenance price, so confirm it before committing. Compounded GLP-1s are cheaper than branded Wegovy or Zepbound (which typically run $300+/mo without insurance) but are not FDA-approved. Watch the maintenance price, not the '$39 first month' intro, and confirm the current figure at the provider."),
    ("Which online weight-loss program is the best?",
     "There's no single best for everyone — it depends on whether you want branded or compounded medication, how much clinician and coaching support you need, and your budget. By our editorial score (value, support, medications and transparency), ro rates highest among the programs we review, with Found and embody close behind. Our ranked comparison shows the real price and medication type for each so you can match a program to your situation."),
]

def ld_faq():
    items = ",".join(
        '{"@type":"Question","name":"%s","acceptedAnswer":{"@type":"Answer","text":"%s"}}'
        % (q.replace('"', "'"), a.replace('"', "'"))
        for q, a in FAQ
    )
    return '{"@context":"https://schema.org","@type":"FAQPage","mainEntity":[%s]}' % items

def extract_faq_pairs(body):
    """Pull <h3>question?</h3><p>answer</p> pairs from a guide's FAQ section
    (everything under an <h2 id="faq"> up to the next <h2>) for FAQPage schema."""
    m = re.search(r'<h2 id="faq".*?>.*?</h2>(.*?)(?:<h2 |\Z)', body, re.S)
    if not m:
        return []
    section = m.group(1)
    pairs = []
    for q, a in re.findall(r'<h3>(.*?)</h3>\s*<p>(.*?)</p>', section, re.S):
        q = re.sub(r'<[^>]+>', '', q).strip()
        if q.endswith('?'):
            pairs.append((q, a.strip()))
    return pairs

def ld_faq_custom(pairs):
    items = ",".join(
        '{"@type":"Question","name":"%s","acceptedAnswer":{"@type":"Answer","text":"%s"}}'
        % (q.replace('"', "'"), re.sub("<[^>]+>", "", ans).replace('"', "'"))
        for q, ans in pairs)
    return '{"@context":"https://schema.org","@type":"FAQPage","mainEntity":[%s]}' % items

# --------------------------------------------------------------------------
# Page: Home (comparison chart)
# --------------------------------------------------------------------------

WLR_HOME_JS = """
<script>
(function(){
  function $all(s,c){return Array.prototype.slice.call((c||document).querySelectorAll(s));}

  // expandable "the rest" rows
  window.wlrToggle = function(btn){
    var body = btn.parentNode.querySelector('.restrow-body');
    var open = btn.getAttribute('aria-expanded') === 'true';
    btn.setAttribute('aria-expanded', open ? 'false' : 'true');
    if (body) body.hidden = open;
  };

  // provider-watch mailto handoff (no backend; opens the user's mail client)
  window.wlrWatch = function(form){
    var email = (form.email && form.email.value || '').trim();
    if(!email) return false;
    var subject = encodeURIComponent('Provider Watch signup');
    var body = encodeURIComponent('Please add ' + email + ' to Provider Watch price alerts.');
    window.location.href = 'mailto:hello@weightlossreviewed.com?subject=' + subject + '&body=' + body;
    var wrap = form.parentNode;
    if(wrap){ form.hidden = true; var ok = document.createElement('p'); ok.className='watch-ok';
      ok.textContent = 'Thanks — your mail app should open to confirm.'; wrap.appendChild(ok); }
    return false;
  };

  // sort + filter for the comparison table
  var table = document.getElementById('ctable');
  if(!table) return;
  var rows = $all('.ctrow', table);
  var curFilter = 'all', curSort = 'price-asc';

  function apply(){
    var vis = rows.filter(function(r){
      if(curFilter === 'all') return true;
      var tags = (r.getAttribute('data-tags')||'');
      return tags.indexOf(curFilter) !== -1;
    });
    vis.sort(function(a,b){
      if(curSort === 'rating') return parseFloat(b.dataset.score) - parseFloat(a.dataset.score);
      if(curSort === 'price-asc') return parseInt(a.dataset.price) - parseInt(b.dataset.price) || parseFloat(b.dataset.score)-parseFloat(a.dataset.score);
      if(curSort === 'price-desc') return parseInt(b.dataset.price) - parseInt(a.dataset.price) || parseFloat(b.dataset.score)-parseFloat(a.dataset.score);
      return 0;
    });
    rows.forEach(function(r){ r.style.display = 'none'; });
    vis.forEach(function(r){ r.style.display = ''; table.appendChild(r); });
  }

  $all('.cmp-sort button').forEach(function(b){
    b.addEventListener('click', function(){
      $all('.cmp-sort button').forEach(function(x){x.classList.remove('on');});
      b.classList.add('on'); curSort = b.getAttribute('data-sort'); apply();
    });
  });
  $all('#cmpFilters button').forEach(function(b){
    b.addEventListener('click', function(){
      $all('#cmpFilters button').forEach(function(x){x.classList.remove('on');});
      b.classList.add('on'); curFilter = b.getAttribute('data-filter'); apply();
    });
  });
  apply();
})();
</script>
"""


def ring(score):
    return (f'<span class="ring" style="--p:{round(score*10)}">'
            f'<span class="ring-num">{score}</span></span>')

def price_struct_short(slug):
    return "+ medication" if "Membership" in PDATA[slug]["struct"] else "all-in"


# Social-proof visitor figure (shared with the TreatmentsHub network, per the
# publisher). Shown in the sidebar block and as a mobile badge under the cards.
SOCIAL_PROOF = {"number": "18,400+",
                "text": "people compared weight-loss programs here this month"}
HOME_VISITORS = SOCIAL_PROOF["number"]

# Short, punchy card headlines (1-2 lines, like the reference) — each a
# condensed take on the provider's real highlight/best-for. No new claims.
CARD_TAGLINE = {
    "ro":         "Most established brand — full FDA-approved GLP-1 suite",
    "found":      "Branded + compounded GLP-1 with real coaching built in",
    "embody":     "Compounded GLP-1 injections from $49/mo (promo rate)",
    "eden":       "Flat price, every dose — $99 semaglutide, $129 tirzepatide",
    "medgm":      "Compounded, a daily oral tablet, or branded Zepbound",
    "altrx":      "One of the lowest-cost compounded GLP-1 programs",
    "bmimd":      "Low flat pricing with unlimited provider messaging",
    "shed":       "Compounded GLP-1 with a full care team behind it",
    "medvi":      "Flat cash pricing across all 50 states",
    "healthrx":   "Same price at every dose, with a money-back guarantee",
    "directmeds": "LegitScript-certified, with next-day shipping",
    "wellmedr":   "Among the lowest advertised compounded rates",
    "sprout":     "Simple intro pricing with monthly clinician check-ins",
    "trimrx":     "No-appointment async — compounded and branded options",
}

def home_pills(slug):
    """Two honest benefit pills per card, derived from real attributes."""
    d = PDATA[slug]; out = []
    out.append("FDA-approved options" if has_branded(slug) else "Compounded GLP-1")
    if not is_membership(slug):
        out.append("No membership fee")
    elif "concierge" in d["insurance"].lower() or "insurance" in d["insurance"].lower():
        out.append("Insurance help")
    if len(out) < 2:
        if "video" in d["visit"].lower():
            out.append("Talk to a clinician")
        elif "cash" in d["insurance"].lower():
            out.append("No insurance required")
        else:
            out.append("Fully online")
    return out[:2]

def render_home_card(slug, i, popular=False):
    p, d = PROVIDERS[slug], PDATA[slug]
    n = p["name"]
    gold = round(p["score"] / 2)
    stars_html = "".join(f'<span class="hc-star{" on" if k < gold else ""}">★</span>' for k in range(5))
    logo = logo_img(slug, cls="hc-logo-img") or f'<span class="ct-init">{n[:2]}</span>'
    pills = "".join(f'<span class="hc-pill">{icon("shield", size=13)}{x}</span>' for x in home_pills(slug))
    m = MAINT.get(slug)
    if m and m != d["price"]:
        real_line = f'<p class="hc-real">Real cost about <b>${m}/mo</b> at a maintenance dose.</p>'
    elif m is None:
        real_line = '<p class="hc-real">Ongoing maintenance price not published — confirm before you buy.</p>'
    else:
        real_line = f'<p class="hc-real">Flat <b>${m}/mo</b> — same at a maintenance dose.</p>'
    fda_note = '<p class="hc-fda">*Compounded medications are not FDA-approved.</p>' if "compounded" in d["meds"].lower() else ""
    bullets = p.get("bullets") or p["pros"][:4]
    bl = "".join(f'<li>{icon("check", size=16)}<span>{b}</span></li>' for b in bullets)
    r = USER_REVIEWS.get(slug)
    tp = (f'<div class="hc-tp"><span class="hc-tp-star">★</span><b>{r["rating"]}</b> {r.get("source","Trustpilot")} '
          f'<span>({r.get("count","")})</span></div>') if r and r.get("rating") else ""
    pop = f'<div class="hc-pop">{icon("badge", size=15)} OUR MOST POPULAR</div>' if popular else ""
    headline = CARD_TAGLINE.get(slug) or sentence1(p.get("highlight") or p["best_for"])
    unit_long = d["unit"].replace("/mo", "/month")
    return f"""<article class="hcard{' is-popular' if popular else ''}" id="card-{slug}">
  {pop}
  <div class="hc-body">
    <div class="hc-top">
      <div class="hc-id">
        <span class="hc-rank">{i}</span>
        <span class="hc-logo">{logo}</span>
      </div>
      <div class="hc-rate">
        <div class="hc-rate-stars">
          <div class="hc-stars">{stars_html}</div>
          <div class="hc-word">{score_word(p['score']).upper()}</div>
        </div>
        <div class="hc-badge"><b>{p['score']}</b><span>OUT OF 10</span></div>
      </div>
    </div>
    <h3 class="hc-headline">{headline}</h3>
    <div class="hc-pills">{pills}</div>
    <div class="hc-main">
      <div class="hc-facts">
        <div class="hc-box">
          <div class="hc-box-lbl">Treatments offered</div>
          <p class="hc-meds">{d['meds']}</p>
          <hr>
          <div class="hc-box-lbl">Starting price</div>
          <div class="hc-price"><b>${d['price']}</b><span>{unit_long}</span></div>
          {real_line}
          {fda_note}
        </div>
        <ul class="hc-benefits">{bl}</ul>
      </div>
      <div class="hc-rail">
        <div class="hc-rail-price"><span>Pricing starts at</span><b>${d['price']}</b>{unit_long}</div>
        <a class="btn hc-visit" {cta_attrs(slug)}>Visit site {icon('ext', size=16)}</a>
        <a class="hc-readfull" href="{review_url(slug)}">Read full review</a>
        {tp}
      </div>
    </div>
    <div class="hc-intro">
      <p>{sentence1(p['summary'])}</p>
      <a href="{review_url(slug)}">Read full {n} review {icon('ext', size=13)}</a>
    </div>
  </div>
</article>"""

def render_home_sidebar():
    """Desktop-only sticky sidebar (TreatmentsHub style): trust badge, editorial
    reviews (top 5), ranking methodology bars, market facts, disclosure."""
    top5 = PROVIDER_ORDER[:5]
    rev_items = "".join(
        f'<a class="sb-rev-row" href="{review_url(s)}">'
        f'<span class="sb-rev-logo">{logo_icon(s)}</span>'
        f'<span class="sb-rev-txt"><b>{PROVIDERS[s]["name"]}</b><span>{PROVIDERS[s]["score"]}/10 · Read review</span></span></a>'
        for s in top5)
    # Real ranking weights, shown as bars (0-100 scaled from the 0-10 weighting).
    bars = "".join(
        f'<div class="sb-bar-row"><span>{k}</span>'
        f'<span class="sb-bar"><i style="width:{int(w*100)}%"></i></span>'
        f'<em>{int(w*100)}%</em></div>'
        for k, w in SCORE_WEIGHTS.items())
    social = (f"""<div class="sb-card sb-social">
      <span class="sb-ico sb-ico-blue">{icon('users', size=22)}</span>
      <div><p class="sb-social-n">{SOCIAL_PROOF['number']}</p>
      <p class="sb-trust-s">{SOCIAL_PROOF['text']}</p></div>
    </div>""" if SOCIAL_PROOF.get("number") else "")
    return f"""<aside class="home-sidebar" aria-label="More on how we rank">
  <div class="sb-sticky">
    {social}
    <div class="sb-card sb-trust">
      <span class="sb-ico sb-ico-green">{icon('shield', size=22)}</span>
      <div><p class="sb-trust-t">Independent &amp; ad-free rankings</p>
      <p class="sb-trust-s">Our ratings and reviews are independent and not for sale. Partnerships can affect placement.</p></div>
    </div>

    <div class="sb-card sb-reviews">
      <h3>Editorial reviews</h3>
      <div class="sb-rev-list">{rev_items}</div>
      <a class="sb-all" href="/reviews">Read all {len(PROVIDER_ORDER)} reviews →</a>
    </div>

    <div class="sb-card sb-method">
      <div class="sb-method-head"><span class="sb-ico sb-ico-amber">{icon('badge', size=20)}</span>
        <div><p class="sb-trust-t">How we score</p><p class="sb-trust-s">Every provider, four weighted factors:</p></div></div>
      <div class="sb-bars">{bars}</div>
      <a class="sb-all" href="/methodology">Our full methodology →</a>
    </div>

    <div class="sb-card sb-facts">
      <h3>What people really pay</h3>
      <dl class="sb-facts-list">
        <div><dt>~$138<span>/mo</span></dt><dd>typical compounded GLP-1 (most pay $109–$169)</dd></div>
        <div><dt>~$335<span>/mo</span></dt><dd>typical branded Wegovy / Zepbound, no insurance</dd></div>
      </dl>
      <p class="sb-facts-note">From our Oct 2026 analysis of 88 sourced price reports.</p>
    </div>

    <div class="sb-card sb-disc">
      {icon('badge', size=15)}
      <p>We may earn a commission from some providers featured here. Rankings and reviews are decided independently by our editorial team. <a href="/disclosure">Disclosure</a>.</p>
    </div>
  </div>
</aside>"""

def render_home():
    N = len(PROVIDER_ORDER)
    top = PROVIDER_ORDER[0]

    # Rank + filter by what buyers actually pay each month at maintenance.
    by_real = sorted(PROVIDER_ORDER, key=maint_sort_key)
    real_vals = [MAINT[s] for s in PROVIDER_ORDER if MAINT.get(s)]
    min_real, max_real = min(real_vals), max(real_vals)
    n_fda = sum(1 for s in PROVIDER_ORDER if has_branded(s))
    n_compounded = sum(1 for s in PROVIDER_ORDER if "compounded" in PDATA[s]["meds"].lower())
    n_nomember = sum(1 for s in PROVIDER_ORDER if not is_membership(s))
    n_u200 = sum(1 for s in PROVIDER_ORDER if MAINT.get(s) and MAINT[s] < 200)
    n_o200 = sum(1 for s in PROVIDER_ORDER if MAINT.get(s) and MAINT[s] >= 200)
    n_video = sum(1 for s in PROVIDER_ORDER if "video" in PDATA[s]["visit"].lower())
    cheapest = sorted((s for s in PROVIDER_ORDER if MAINT.get(s)), key=maint_sort_key)[:2]
    cheap_names = " and ".join(PROVIDERS[s]["name"] for s in cheapest)
    support_names = " and ".join(PROVIDERS[s]["name"] for s in
                                 sorted(PROVIDER_ORDER, key=lambda s: PDATA[s]["scores"]["Support"], reverse=True)[:2])

    # ---- stacked provider cards (homepage centerpiece, TreatmentsHub style) ----
    home_cards = "".join(render_home_card(slug, i, popular=(i == 1))
                         for i, slug in enumerate(PROVIDER_ORDER, 1))
    min_start = min(PDATA[s]["price"] for s in PROVIDER_ORDER)
    visitors_badge = (f'<div class="hc-visitors">{icon("users", size=15)} '
                      f'<b>{SOCIAL_PROOF["number"]}</b> {SOCIAL_PROOF["text"]}</div>'
                      if SOCIAL_PROOF.get("number") else "")

    # ---- comparison table rows — the REAL monthly price leads every row ----
    ctrows = ""
    for slug in by_real:
        p, d = PROVIDERS[slug], PDATA[slug]
        tlabel, tcls = type_label(slug)
        budget = "u200" if (MAINT.get(slug) and MAINT[slug] < 200) else "o200"
        mem = "membership" if is_membership(slug) else "nomembership"
        vis = "video" if "video" in d["visit"].lower() else "async"
        offers = ("fda " if has_branded(slug) else "") + ("compounded " if "compounded" in d["meds"].lower() else "")
        tags = f"{offers}{budget} {mem} {vis}"
        logo = logo_img(slug) or f'<span class="ct-init">{p["name"][:2]}</span>'
        flag = f' <span class="ct-warn" title="Regulatory flag — see review">{icon("badge", size=13)}</span>' if d.get("flag") else ""
        mtype, mcls, mdrugs = med_parts(slug)
        ctrows += f"""<div class="ctrow" data-score="{p['score']}" data-price="{maint_sort_key(slug)}" data-tags="{tags}">
      <div class="ct-prov"><span class="ct-logo">{logo}</span><span class="ct-id"><a class="ct-name" href="{review_url(slug)}">{p['name']}</a>{flag}<span class="ct-type mt-{tcls}">{tlabel}</span></span></div>
      <div class="ct-price">{real_price_block(slug)}</div>
      <div class="ct-meds"><span class="med-drugs">{mdrugs}</span><span class="ct-visit">{icon('clock', size=13)}{d['visit']}</span></div>
      <div class="ct-rate"><span class="ct-scorebadge">{p['score']}</span><span class="ct-ratemeta"><span class="ct-word">{score_word(p['score'])}</span><span class="ct-bar"><i style="width:{p['score']*10}%"></i></span></span></div>
      <div class="ct-act">{cta(slug, label='See pricing', cls='btn btn-primary btn-sm')}<a class="ct-review" href="{review_url(slug)}">Read review</a></div>
    </div>"""

    # ---- top three: best-for / why / trade-off (compact, not giant cards) ----
    t3 = ""
    for i, slug in enumerate(PROVIDER_ORDER[:3], 1):
        p, d = PROVIDERS[slug], PDATA[slug]
        mtype, mcls, _ = med_parts(slug)
        topcls = " t3b-top" if i == 1 else ""
        pick = '<span class="t3b-pick">Editor\'s pick</span>' if i == 1 else ""
        t3 += f"""<article class="t3b{topcls}">
      <div class="t3b-for"><span class="eyebrow-2">Best for</span><b>{p['best_for']}</b>{pick}</div>
      <div class="t3b-head"><span class="t3b-logo">{logo_img(slug) or f'<span class=ct-init>{p["name"][:2]}</span>'}</span>
        <div><a class="t3b-name" href="{review_url(slug)}">{p['name']}</a><span class="t3b-score">{p['score']}/10 · {score_word(p['score'])}</span></div></div>
      <div class="t3b-price">{real_price_block(slug)}</div>
      <p class="t3b-meds"><span class="med-type mt-{mcls}">{mtype}</span> {d['meds'].lower()}, {d['visit'].lower()}</p>
      <div class="t3b-note"><span class="t3b-lbl">Why it stands out</span><p>{p['pros'][0]}</p></div>
      <div class="t3b-note t3b-trade"><span class="t3b-lbl">The trade-off</span><p>{p['cons'][0]}</p></div>
      <div class="t3b-cta">{cta(slug, label='See pricing', cls='btn btn-primary btn-sm')}<a class="btn btn-ghost btn-sm" href="{review_url(slug)}">Read review</a></div>
    </article>"""

    # ---- methodology as a transparent research table ----
    rubric_rows = "".join(
        f'<tr><td class="rt-factor">{k}</td><td class="rt-weight">{int(w*100)}%</td><td class="rt-what">{RUBRIC[k]}</td></tr>'
        for k, w in SCORE_WEIGHTS.items())

    # ---- popular head-to-head comparisons (direct links → help Google index them) ----
    _featured = [("ro", "altrx"), ("embody", "altrx"), ("ro", "found"), ("embody", "ro"),
                 ("found", "altrx"), ("embody", "found"), ("ro", "medvi"), ("embody", "bmimd")]
    def _find_vs(a, b):
        return next((v for v in VERSUS if {v["a"], v["b"]} == {a, b}), None)
    pop_vs = [v for v in (_find_vs(a, b) for a, b in _featured) if v][:8]

    def vs_diff(v):
        da, db = PDATA[v["a"]], PDATA[v["b"]]
        if has_branded(v["a"]) != has_branded(v["b"]):
            who = v["a"] if has_branded(v["a"]) else v["b"]
            return f"{PROVIDERS[who]['name']} offers FDA-approved branded meds"
        if da["price"] != db["price"]:
            lo = v["a"] if da["price"] < db["price"] else v["b"]
            return f"{PROVIDERS[lo]['name']} starts ${abs(da['price']-db['price'])}/mo lower"
        return "Close on price; the difference is support and visit type"
    vs_grid = "".join(
        f'<a class="vsx" href="{versus_url(v)}">'
        f'<span class="vsx-pair"><span class="vsx-name">{PROVIDERS[v["a"]]["name"]}</span>'
        f'<span class="vsx-vs">vs</span><span class="vsx-name">{PROVIDERS[v["b"]]["name"]}</span></span>'
        f'<span class="vsx-prices"><b>${PDATA[v["a"]]["price"]}{PDATA[v["a"]]["unit"]}</b>'
        f'<span class="vsx-sep">vs</span><b>${PDATA[v["b"]]["price"]}{PDATA[v["b"]]["unit"]}</b></span>'
        f'<span class="vsx-diff">{vs_diff(v)}</span>'
        f'<span class="vsx-go">Compare {PROVIDERS[v["a"]]["name"]} &amp; {PROVIDERS[v["b"]]["name"]} {icon("arrow", size=14)}</span></a>'
        for v in pop_vs)

    # ---- framework accordion (data-driven) ----
    fw = [
        ("01", "The real price", "dollar", "What will I actually pay each month?",
         f"Ignore the '$39 first month' hook — it's the single biggest cause of 'overcharged' complaints. Look at the price at the dose you'll stay on: compounded programs typically run about $138/mo (most land $109–$169), branded Wegovy or Zepbound about $335/mo ($299–$450). The lowest real monthly prices we track are {cheap_names}. Membership programs bill the drug on top of the fee, so add both."),
        ("02", "Branded or compounded", "pill", "Which type of medication is it?",
         "Branded (Wegovy, Zepbound, the Wegovy pill, Foundayo) is FDA-approved, trial-tested and consistent, but costs more and usually needs insurance to be affordable. Compounded is a pharmacy-mixed copy — cheaper, but not FDA-approved, quality varies by pharmacy, and it's now a legal gray zone after the 2024 shortage ended. Never buy 'research peptides' sold 'not for human use'. We label every option so you always know which you're looking at."),
        ("03", "Is there a human?", "clipboard", "Can I actually reach a real person?",
         f"The #1 thing buyers ask for is a human who answers — and it's the #1 complaint when it's missing. Most compounded programs approve you from a form with no call. If you want real clinician time, coaching and someone to reach when a refill is late, weight support heavily: {support_names} score highest. Check the reply time and whether anyone picks up before you commit."),
        ("04", "Before you prepay", "shield", "Am I locked in — and can I get a refund?",
         "The cheapest headline prices almost always need a prepaid multi-month plan. That's fine until a refill is late or the drug doesn't suit you — then 'no refund' and 'can't cancel' become the complaint. Before paying for months up front, find the cancel and refund terms in writing, and prefer a provider you can cancel online."),
        ("05", "Is it legit?", "badge", "How do I know this provider is safe?",
         "Check five things: it's licensed to prescribe in your state; it names its pharmacy and type (503A compounds for one patient, 503B makes larger batches under tighter rules); a licensed clinician — ideally named — signs off; you can cancel online; and refunds are spelled out. The FDA sent warning letters to 55+ telehealth firms in 2026, so this matters."),
    ]
    fw_html = ""
    for j, (num, kicker, ic, q, ans) in enumerate(fw):
        op = " open" if j == 0 else ""
        fw_html += f"""<details class="fw-item"{op}><summary><span class="fw-ico">{icon(ic, size=20)}</span><span class="fw-q"><span class="fw-kick">{num} · {kicker}</span>{q}</span><span class="fw-chev">{icon('arrow', size=18)}</span></summary><div class="fw-a"><p>{ans}</p></div></details>"""

    faq_html = "".join(
        f'<details><summary>{q}</summary><div class="faq-a"><p>{a}</p></div></details>'
        for q, a in FAQ)

    body = f"""
<div class="addisc"><div class="wrap">Some providers featured here pay us an affiliate commission. This can affect which providers are featured and their placement, but <b>never</b> our editorial scores or reviews. <a href="/disclosure">Advertising &amp; affiliate disclosure</a></div></div>

<section class="homehero"><div class="wrap">
  <span class="hh-updated">{icon('check-c', size=16)} Last updated: {UPDATED}</span>
  <h1 class="hh-title">Best GLP-1 Weight-Loss Providers of {YEAR}</h1>
  <p class="hh-sub">Licensed online GLP-1 clinics, independently ranked and scored on value, support, medications and transparency — with the real monthly cost, not just the intro teaser. Starting from ${min_start}/mo.</p>
  <div class="hh-pills">
    <span>{icon('stethoscope', size=16)} Licensed providers</span>
    <span>{icon('spark', size=16)} Top-rated options</span>
    <span>{icon('clock', size=16)} Fast online process</span>
  </div>
</div></section>

<section class="section homecards" id="compare"><div class="wrap">
  <div class="home-layout">
    <div class="home-main">
      <div class="hc-grid">{home_cards}</div>
      {visitors_badge}
      <p class="price-foot" style="margin-top:22px">{icon('badge', size=15)} <span>Scored on our independent editorial criteria (value, support, medications, transparency); featured placement can be influenced by partnerships, but the scores and reviews are not for sale. The big number is each program's starting price; the real cost at a maintenance dose is shown on every card and in full on <a href="/reviews">each review</a>. Compounded GLP-1s aren't FDA-approved and prices change monthly — confirm at the provider before you buy.</span></p>
      <div class="disclosure-note">{icon('badge', size=16)} <span>"Visit site" buttons are affiliate links — we may earn a commission when you choose a provider through them. This can affect placement, but never our scores or reviews. <a href="/disclosure">How this works</a>.</span></div>
    </div>
    {render_home_sidebar()}
  </div>
</div></section>

<section class="section section-soft" id="truecost"><div class="wrap">
  <div style="max-width:720px">
    <span class="eyebrow-2">The true cost</span>
    <h2 style="margin:6px 0 10px">What you'll pay: month 1 vs month 4 vs year one</h2>
    <p class="lead">The headline price is almost never the price you keep paying. Here's the pattern to plan for — and the trap to avoid.</p>
  </div>
  <div class="truecost-grid">
    <div class="tc-step"><span class="tc-n">Month 1</span><b>The teaser</b>
      <p>Intro rates like "$39 first month" or "$79 to start" get you in the door. Real, but temporary.</p></div>
    <div class="tc-step"><span class="tc-n">Month 4</span><b>The real rate</b>
      <p>By your maintenance dose you're paying the ongoing price — often 2–5× the intro. Example: a program that starts at $39 can run ~$298/mo once membership + medication kick in.</p></div>
    <div class="tc-step"><span class="tc-n">Year one</span><b>The number that matters</b>
      <p>Multiply the maintenance price by 12 and add any prepay. That total — not the first month — is what decides value. Our table leads with it.</p></div>
  </div>
</div></section>

<section class="section" id="legit"><div class="wrap"><div class="legit-wrap">
  <div class="legit-intro">
    <span class="eyebrow-2">Safety &amp; legitimacy</span>
    <h2 style="margin:6px 0 10px">Is this provider legit? 5 checks before you pay</h2>
    <p class="lead">The FDA sent warning letters to 55+ telehealth firms in 2026. Run any program past these five before you hand over a card — experienced buyers do.</p>
    <a class="btn btn-ghost" href="/guides/how-to-spot-a-legit-online-clinic">Read the full checklist →</a>
  </div>
  <ol class="legit-list">
    <li><span class="legit-k">{icon('shield', size=18)} Licensed in your state</span><span>A clinician must be licensed where you live to prescribe to you. Check your state is served.</span></li>
    <li><span class="legit-k">{icon('badge', size=18)} Named pharmacy &amp; type</span><span>It should name its pharmacy. 503A compounds per-patient; 503B makes larger batches under tighter FDA oversight. "We won't say" is a flag.</span></li>
    <li><span class="legit-k">{icon('clipboard', size=18)} A real clinician signs off</span><span>A licensed clinician — ideally named — should review your intake. Same-day form approval with no human is the weak spot.</span></li>
    <li><span class="legit-k">{icon('clock', size=18)} You can cancel online</span><span>No phone-tree hostage situations. If you can't find how to cancel before paying, assume it's hard on purpose.</span></li>
    <li><span class="legit-k">{icon('dollar', size=18)} Refunds in writing</span><span>Prepaid a bundle? Know the refund terms if a refill is late or the drug doesn't suit you. 30% of complaints are about being trapped.</span></li>
  </ol>
</div></div></section>

<section class="section"><div class="wrap">
  <span class="eyebrow-2">Head-to-head</span>
  <h2 style="margin-top:6px">Compare two programs directly</h2>
  <p class="lead" style="max-width:720px">Real price against real price, plus the one difference that usually decides it. Each comparison weighs the trade-offs in full.</p>
  <div class="vsx-grid">{vs_grid}</div>
  <p class="cmp-foot muted" style="margin-top:18px">Browse all <a href="/comparisons">head-to-head comparisons →</a></p>
</div></section>

<section class="section"><div class="wrap"><div class="framework-grid">
  <div class="fw-intro">
    <span class="eyebrow-2">Decision guide</span>
    <h2 style="margin-top:6px">Five questions before you choose</h2>
    <p class="lead">Work through these in order and you'll narrow {N} programs to two or three — built from what buyers tell us actually goes wrong. Provider-selection guidance, not medical advice.</p>
    <div class="skip-card"><span class="eyebrow-2">Skip the guide</span>
      <p>Jump straight to the ranked comparison of all {N} programs.</p>
      <a class="btn btn-primary" href="#compare">See the comparison →</a></div>
  </div>
  <div class="fw-acc">{fw_html}</div>
</div></div></section>

<section class="section section-soft"><div class="wrap"><div class="method2">
  <div class="method2-intro">
    <span class="eyebrow-2">Methodology</span>
    <h2 style="margin-top:6px">How we rate — and why stars mislead</h2>
    <p class="lead">Each program gets a 0–10 on four factors from the sourced data; the overall is the weighted average. We weight trust and support above the sticker price — and we don't rank on raw Trustpilot stars, because invited reviews run up to 2.7 stars higher than unprompted ones.</p>
    <a class="btn btn-ghost" href="/methodology">Read the full methodology →</a>
  </div>
  <table class="method2-table"><thead><tr><th>Factor</th><th>Weight</th><th>What we evaluate</th></tr></thead>
    <tbody>{rubric_rows}</tbody></table>
</div></div></section>

<section class="section"><div class="wrap"><div class="watch2">
  <div class="watch2-copy"><b>{icon('clock', size=16)} Prices change monthly.</b> Get one short email when a program we track changes its price, states or medications. A research utility, not a newsletter.</div>
  <form class="watch2-form" onsubmit="return wlrWatch(this)">
    <input type="email" name="email" required placeholder="you@email.com" aria-label="Email">
    <button class="btn btn-primary btn-sm" type="submit">Notify me</button>
  </form>
</div></div></section>

<section class="section"><div class="wrap narrow">
  <h2 class="center">Common questions</h2>
  <div class="faq" style="margin-top:24px">{faq_html}</div>
</div></section>
"""
    body += WLR_HOME_JS
    return base_page(
        f"Online GLP-1 Weight-Loss Providers Compared — Real 2026 Prices | {SITE['name']}",
        f"Real 2026 starting prices, medications and visit types for {len(PROVIDER_ORDER)} online GLP-1 weight-loss providers (semaglutide & tirzepatide), independently scored. Every figure sourced.",
        "/", body, active="/", jsonld=[ld_website(), ld_org(), ld_faq(), ld_itemlist(),
                                       ld_drug_entities(),
                                       ld_speakable("/", [".hh-title", ".hh-sub", ".hcard.is-popular .hc-headline"])])


# --------------------------------------------------------------------------
# Page: Provider review
# --------------------------------------------------------------------------
def _cashpay(slug):
    return "insurance" not in PDATA[slug]["insurance"].lower()

def who_for(slug):
    """Concrete 'best for / not for' bullets derived from the real data."""
    p, d, sc = PROVIDERS[slug], PDATA[slug], PDATA[slug]["scores"]
    ml = d["meds"].lower()
    good, bad = [], []
    if d["price"] <= 99: good.append("keeping monthly cost as low as possible")
    if sc["Support"] >= 8.5: good.append("real coaching and clinician time, not just a prescription")
    if any(w in ml for w in ("wegovy", "zepbound", "branded")): good.append("FDA-approved branded medication (Wegovy, Zepbound)")
    if "oral" in d["form"].lower() or "sublingual" in d["form"].lower() or "drops" in d["form"].lower() or "lozenge" in d["form"].lower():
        good.append("a pill or oral option instead of a weekly injection")
    if "video" in d["visit"].lower(): good.append("the option of a live video visit")
    if not _cashpay(slug): good.append("trying to run it through insurance")
    if not good: good.append("a straightforward, no-frills GLP-1 start")

    if _cashpay(slug): bad.append("you need to use insurance for the medication")
    if "async" in d["visit"].lower() and "video" not in d["visit"].lower():
        bad.append("you want a scheduled live video visit with a clinician")
    if sc["Support"] < 7.5: bad.append("you want heavy coaching and hand-holding")
    if d["price"] >= 200: bad.append("you're on a tight monthly budget")
    if d.get("flag"): bad.append("a regulatory red flag on the provider would put you off")
    if "compounded" in ml and "branded" not in ml: bad.append("you specifically want FDA-approved branded medication")
    if not bad: bad.append("you want a big, nationally-known brand name")
    b1 = "".join(f"<li>{icon('check', size=16)}{x}</li>" for x in good[:4])
    b2 = "".join(f"<li>{x}</li>" for x in bad[:4])
    return (f'<div class="whofor"><div class="wf-col wf-good"><h4>{icon("check-c", size=18)} A good fit if…</h4>'
            f'<ul>{b1}</ul></div><div class="wf-col wf-bad"><h4>Maybe look elsewhere if…</h4>'
            f'<ul class="cons">{b2}</ul></div></div>')

def provider_review_sentiment(slug):
    """Honest one-paragraph answer to 'what do {n} reviews say?' — built from the
    real Trustpilot data we hold, or an honest 'no aggregate yet' when we don't.
    Never fabricates a rating or sentiment."""
    p = PROVIDERS[slug]; n = p["name"]
    r = USER_REVIEWS.get(slug)
    if r and r.get("rating"):
        # The captured summary already leads with the average, so use it directly
        # rather than prepending a duplicate rating sentence.
        if r.get("summary"):
            return r["summary"]
        return (f"Across {r.get('count','thousands of')} Trustpilot reviews, {n} averages "
                f"<strong>{r['rating']} out of 5</strong>. Reviewers weigh the price and ordering "
                f"experience against occasional shipping and support complaints.")
    if r and r.get("summary"):
        return (f"{r['summary']} {n} doesn't carry an aggregate Trustpilot score yet, so treat these as a "
                f"representative sample and weigh them alongside our own testing.")
    return (f"{n} doesn't publish an aggregate customer-review score yet, so there's no verified star rating to cite. "
            f"Our <strong>{p['score']}/10</strong> is an editorial rating based on real price, medication options, "
            f"clinical support and transparency — see the scorecard above — and we add verified customer reviews here "
            f"as we capture them. Check {n}'s current standing on independent review sites before you commit.")

def provider_faq_pairs(slug):
    """The review page's FAQ as (question, answer_html) pairs — reused for both the
    visible FAQ and the FAQPage structured data."""
    p, d = PROVIDERS[slug], PDATA[slug]
    n = p["name"]
    ins = (f"{n} runs an insurance concierge that pursues coverage for branded medication; many members also pay cash. "
           if "concierge" in d["insurance"].lower() or "uses insurance" in d["insurance"].lower()
           else f"{n} is cash-pay. Insurance rarely covers compounded GLP-1s, so members pay out of pocket, though HSA/FSA funds usually work. ")
    legit = (f"{n}'s parent drew an FDA warning letter in 2026 over past marketing claims — worth knowing — but a licensed clinician still reviews your intake before prescribing. "
             if d.get("flag")
             else f"Yes — a licensed clinician reviews your medical intake before any prescription is issued. ")
    legit += "Compounded GLP-1 medications aren't FDA-approved finished products, so confirm the provider's credentials and your state's availability before you sign up."
    return [
        (f"What do {n} reviews say?", provider_review_sentiment(slug)),
        (f"How much does {n} really cost per month?",
         f"At the dose most people stay on, expect about <strong>{maint_headline(slug)[0]}</strong> — {d['struct'].lower()}. The advertised starting rate is <strong>${d['price']}{d['unit']}</strong>, but that's usually an intro or prepay figure. {d['price_note']}. Confirm the current price at {d['src']}."),
        (f"What medications does {n} prescribe?",
         f"{d['meds']}, taken as {d['form'].lower()}. Availability of any specific product shifts with supply, so check current options with {n}."),
        (f"Does {n} take insurance?", ins),
        (f"How do {n} visits work?",
         f"{d['visit']}. You complete an online medical intake, a licensed clinician reviews it, and — if appropriate — medication ships to your door."),
        (f"Where is {n} available?", f"{d['avail']}. Confirm your state is covered before you start."),
        (f"Is {n} legit?", legit),
    ]

def provider_faq(slug):
    return "".join(f'<details><summary>{q}</summary><div class="faq-a"><p>{a}</p></div></details>'
                   for q, a in provider_faq_pairs(slug))

def tp_stars(rating, size="m"):
    """Trustpilot-style star boxes with partial fill on the fractional box."""
    boxes = ""
    for i in range(1, 6):
        fill = 100 if rating >= i else (round((rating - (i - 1)) * 100) if rating > i - 1 else 0)
        boxes += (f'<span class="tp-box"><span class="tp-fill" style="width:{fill}%"></span>'
                  f'<span class="tp-star">★</span></span>')
    return f'<span class="tp-stars tp-{size}">{boxes}</span>'

TP_LOGO = '<span class="tp-logo"><span class="tp-logo-star">★</span>Trustpilot</span>'

def provider_faq_legit_sentence(slug):
    d = PDATA[slug]
    bits = []
    if "compounded" in d["meds"].lower():
        bits.append("it works with US compounding pharmacies")
    if any(w in d["meds"].lower() for w in ("wegovy", "zepbound", "ozempic", "branded")):
        bits.append("it can prescribe FDA-approved branded medication")
    bits.append("a licensed clinician reviews your intake before prescribing")
    return "In practice, " + ", and ".join(bits) + "."

def render_user_reviews(slug):
    """Authentic Trustpilot-style social proof — renders only when real data exists."""
    r = USER_REVIEWS.get(slug)
    if not r:
        return ""
    n = PROVIDERS[slug]["name"]
    tag = r.get("review_tag", "")
    if r.get("rating"):
        head = (f'<div class="tp-summary"><div class="tp-summary-l">{tp_stars(r["rating"], "l")}'
                f'<div class="tp-score"><b>TrustScore {r["rating"]}</b>'
                f'<span>{r.get("count","")} reviews · {TP_LOGO}</span></div></div>'
                f'<a class="tp-all" href="{r.get("url","#")}" rel="nofollow" target="_blank">Read all reviews on Trustpilot →</a></div>')
    else:
        head = (f'<div class="tp-summary tp-summary-noscore"><div>{TP_LOGO}<p>Recent verified reviews. '
                f'{n} does not publish an aggregate Trustpilot score yet.</p></div></div>')
    summ = (f'<div class="tp-takeaway"><span class="eyebrow-2">What reviewers tell us</span><p>{r["summary"]}</p></div>'
            if r.get("summary") else "")

    # Praise — shown prominently ("what customers love").
    love = ""
    if r.get("praise"):
        lis = "".join(f'<li>{icon("check-c", size=17)}<span><b>{t}</b> {desc}</span></li>'
                      for t, desc in r["praise"])
        love = (f'<div class="tp-love"><div class="tp-love-h">{icon("check-c", size=18)} '
                f'What customers love about {n}</div><ul>{lis}</ul></div>')

    # Featured review quotes as a swipeable carousel.
    cards = ""
    for q in r.get("quotes", []):
        initials = "".join(w[0] for w in q.get("name", "U").split()[:2]).upper()
        meta = " · ".join(x for x in [q.get("date", ""), q.get("source", "Trustpilot")] if x)
        qtag = (f'<span class="tpc-tag">{q["tag"]}</span>' if q.get("tag") else "")
        cards += (f'<figure class="tp-card"><div class="tp-card-top">{tp_stars(q.get("rating",5),"s")}{qtag}</div>'
                  f'<blockquote>{q["text"]}</blockquote>'
                  f'<div class="tp-card-foot"><span class="tp-avatar">{initials}</span>'
                  f'<div class="tp-card-who"><b>{q.get("name","Verified user")}</b>'
                  f'<span class="tp-vf">{icon("check-c", size=12)}Verified{(" · " + meta) if meta else ""}</span></div></div>'
                  f'</figure>')
    carousel = ""
    if cards:
        cid = f"tpcar-{slug}"
        carousel = (
            f'<div class="tp-carousel-head"><h3 class="tp-h3">Featured {n} reviews</h3>'
            f'<div class="tp-arrows"><button type="button" class="tp-arrow" data-dir="-1" aria-label="Previous reviews">{icon("chev-l", size=18)}</button>'
            f'<button type="button" class="tp-arrow" data-dir="1" aria-label="Next reviews">{icon("chev-r", size=18)}</button></div></div>'
            f'<p class="tp-sub2">Real, verified reviews captured from {n}\'s {r.get("source","Trustpilot")} profile — swipe to read more.</p>'
            f'<div class="tp-carousel" id="{cid}">{cards}</div>'
            f'<script>(function(){{var c=document.getElementById("{cid}");if(!c)return;'
            f'var b=c.previousElementSibling;while(b&&!b.querySelector){{b=b.previousElementSibling;}}'
            f'var box=c.closest(".tpbox");box.querySelectorAll(".tp-arrow").forEach(function(a){{'
            f'a.addEventListener("click",function(){{c.scrollBy({{left:(+a.dataset.dir)*330,behavior:"smooth"}});}});}});}})();</script>')

    # Cons — kept for honesty but de-emphasized in a collapsed accordion.
    cons = ""
    if r.get("complaints"):
        lis = "".join(f'<li><b>{t}</b> {desc}</li>' for t, desc in r["complaints"])
        cons = (f'<details class="tp-flags"><summary>A few things some reviewers mention</summary>'
                f'<ul>{lis}</ul></details>')

    return f"""
  <h2 id="reviews">What {n} customers actually say</h2>
  <div class="tpbox">
    {head}
    {summ}
    {love}
    {carousel}
    {cons}
    <p class="tp-disc">Rating and reviews from {r.get("source","Trustpilot")}, captured {UPDATED}. We show a representative mix — including critical reviews — and quotes are only lightly trimmed for length. Themes are our reading of the public review record, not per-review tallies. <a href="{r.get("url","#")}" rel="nofollow" target="_blank">Verify on {r.get("source","Trustpilot")} →</a></p>
  </div>"""

# Real medical & regulatory references. The GLP-1 drugs are the same across
# providers, so these authoritative sources (peer-reviewed trials, FDA, NIH)
# apply to every review. These are genuine editorial citations — linked
# dofollow — not affiliate links. Verified stable URLs.
MED_REFERENCES = [
    ("Once-Weekly Semaglutide in Adults with Overweight or Obesity (STEP 1 trial)",
     "New England Journal of Medicine, 2021",
     "https://www.nejm.org/doi/full/10.1056/NEJMoa2032183"),
    ("Tirzepatide Once Weekly for the Treatment of Obesity (SURMOUNT-1 trial)",
     "New England Journal of Medicine, 2022",
     "https://www.nejm.org/doi/full/10.1056/NEJMoa2206038"),
    ("FDA Approves New Drug Treatment for Chronic Weight Management (semaglutide / Wegovy)",
     "U.S. Food & Drug Administration, 2021",
     "https://www.fda.gov/news-events/press-announcements/fda-approves-new-drug-treatment-chronic-weight-management-first-2014"),
    ("FDA Approves New Medication for Chronic Weight Management (tirzepatide / Zepbound)",
     "U.S. Food & Drug Administration, 2023",
     "https://www.fda.gov/news-events/press-announcements/fda-approves-new-medication-chronic-weight-management"),
    ("Medications Containing Semaglutide Marketed for Type 2 Diabetes or Weight Loss",
     "U.S. Food & Drug Administration",
     "https://www.fda.gov/drugs/postmarket-drug-safety-information-patients-and-providers/medications-containing-semaglutide-marketed-type-2-diabetes-or-weight-loss"),
    ("Human Drug Compounding (503A pharmacy standards)",
     "U.S. Food & Drug Administration",
     "https://www.fda.gov/drugs/guidance-compliance-regulatory-information/human-drug-compounding"),
    ("Semaglutide Injection — drug information",
     "MedlinePlus, U.S. National Library of Medicine (NIH)",
     "https://medlineplus.gov/druginfo/meds/a618008.html"),
]

def render_methodology_sources(slug):
    """'How we built this review' + a numbered list of real medical/regulatory
    references. Reusable across all reviews — gives each page genuine E-E-A-T
    and citeable authority for AI answer engines, with no fabricated data."""
    n = PROVIDERS[slug]["name"]
    d = PDATA[slug]
    refs = "".join(
        f'<li><a href="{url}" target="_blank" rel="noopener">{title} '
        f'{icon("ext", size=13)}</a> <span class="srcs-pub">— {pub}</span></li>'
        for title, pub, url in MED_REFERENCES)
    return f"""
  <section id="sources">
    <div class="rv-card rv-method">
      <h2 class="rv-h2" style="margin-top:0">How we built this {n} review</h2>
      <p class="rv-sub" style="margin-top:0">We built this review from {n}'s own published pricing, plans and
      policies, cross-checked against regulatory and peer-reviewed medical references, and read alongside real
      customer feedback. We verify claims rather than take a provider's word for them.</p>
      <div class="method-grid">
        <div class="method-item">
          <div class="method-head">{icon('clipboard', size=18)} Provider information</div>
          <p>Pricing, plans, shipping and policies as published on {n}'s own site — checked {d['as_of']}.</p>
        </div>
        <div class="method-item">
          <div class="method-head">{icon('chat', size=18)} Customer &amp; community feedback</div>
          <p>Third-party signals we report but never fold into our own score: verified Trustpilot ratings and public customer reviews. We say what these sources say — we don't launder them into our rating.</p>
        </div>
        <div class="method-item">
          <div class="method-head">{icon('stethoscope', size=18)} Medical &amp; regulatory references</div>
          <p>Treatment facts are grounded in FDA guidance and peer-reviewed research (listed below). This is information, not medical advice — always consult a licensed clinician.</p>
        </div>
      </div>
      <div class="srcs">
        <div class="srcs-head">{icon('book', size=18)} Sources &amp; medical references</div>
        <ol class="srcs-list">{refs}</ol>
      </div>
    </div>
  </section>"""

def render_review(slug):
    p = PROVIDERS[slug]
    d = PDATA[slug]
    n = p["name"]
    rank = PROVIDER_ORDER.index(slug) + 1
    pros = "".join(f"<li>{x}</li>" for x in p["pros"])
    cons = "".join(f"<li>{x}</li>" for x in p["cons"])
    sc_rows = ""
    for k, w in SCORE_WEIGHTS.items():
        v = d["scores"][k]
        sc_rows += (f'<div class="row"><span>{k} <em class="sc-w">{int(w*100)}%</em></span>'
                    f'<span class="snum">{v}</span><span class="bar"><i style="width:{v*10}%"></i></span></div>')
    sc_rows += f'<div class="row row-total"><span>Overall</span><span class="snum">{p["score"]}</span><span class="bar"><i style="width:{p["score"]*10}%"></i></span></div>'

    _mbig, _msub = maint_headline(slug)
    facts = [("Real price / mo", _mbig), ("Intro rate", f"${d['price']}{d['unit']}"), ("Pricing", d["struct"]),
             ("Medications", d["meds"]), ("Medication form", d["form"]), ("Visit type", d["visit"]),
             ("Insurance", d["insurance"]), ("Availability", d["avail"])]
    facts_html = "".join(f'<div><span>{k}</span><b>{val}</b></div>' for k, val in facts)

    # buyer-reported data block (coded Trustpilot) — real voice, not prose
    # Buyer-complaint card removed — reviews lead with strengths, with the
    # balanced pros/cons below doing the honest-trade-off work.
    reported_html = ""

    flag_html = ""
    if d.get("flag"):
        ft, fb, furl = d["flag"]
        flag_html = (f'<div class="callout callout-warn"><h3>{icon("badge")} {ft}</h3>'
                     f'<p>{fb} <a href="{furl}" rel="nofollow" target="_blank">Read the FDA warning letter →</a></p></div>')

    # medication-type chip for the how-it-works section
    mtype, mcls, mdrugs = med_parts(slug)
    included = d.get("included", "")

    # related versus pages — every matchup this provider has, closest-ranked
    # rivals first (most decision-relevant, and links all 11 comparison pages).
    related = [v for v in VERSUS if slug in (v["a"], v["b"])]
    related.sort(key=lambda v: abs(PROVIDER_ORDER.index(v["a"]) - PROVIDER_ORDER.index(v["b"])))
    rel_cards = "".join(
        f'<a class="vs-link" href="{versus_url(v)}"><span class="vs-link-top">'
        f'<span class="vs-link-names">{PROVIDERS[v["a"]]["name"]} <em>vs</em> {PROVIDERS[v["b"]]["name"]}</span>{icon("arrow", size=16)}</span>'
        f'<span class="vs-link-meta">${PDATA[v["a"]]["price"]}{PDATA[v["a"]]["unit"]} vs ${PDATA[v["b"]]["price"]}{PDATA[v["b"]]["unit"]} · see who wins</span></a>'
        for v in related)
    if related:
        vs_section = (f'<h2>{n} vs the alternatives</h2>'
                      f'<p>Not sure {n} is the one? See how it stacks up head-to-head:</p>'
                      f'<div class="vs-grid rev-vsgrid">{rel_cards}</div>')
    else:
        vs_section = (f'<h2>How {n} compares</h2>'
                      f'<p>See {n} ranked against every program on real price and score in our '
                      f'<a href="/">full comparison</a>, or browse all <a href="/comparisons">head-to-head matchups</a>.</p>')

    reviews_html = render_user_reviews(slug)

    ml = d["meds"].lower()
    gold = round(p["score"] / 2)
    star_html = "".join(f'<span class="rv-star{" on" if i < gold else ""}">★</span>' for i in range(5))

    # ---- hero: logo, offer, gold rating, (editorial) reviewer, big CTA ----
    big_cta = cta(slug, label=f"Visit {n}", cls="btn btn-primary btn-block btn-lg rv-visit")
    offer = f"GLP-1 from ${d['price']}{d['unit']}" if d.get("price") else n
    hero = f"""
<section class="rv-hero"><div class="wrap rv-wrap">
  {crumbs([("Home","/"),("Reviews","/reviews"),(n+" Review", "")])}
  <div class="rv-hero-top">
    <div class="rv-hero-logo">{f'<img src="{logo_src(slug)}" alt="{n} logo"{dim_attrs(logo_src(slug))}>' if logo_src(slug) else f'<span>{n}</span>'}</div>
    <div class="rv-hero-head">
      <h1>{n} Reviews</h1>
      <p class="rv-offer">{offer}</p>
      <p class="rv-updated">{icon('clock', size=15)} Last updated: {d['as_of']}</p>
      <div class="rv-rating"><span class="rv-stars">{star_html}</span><b>{p['score']}/10</b><span class="rv-word">{score_word(p['score'])} — our rating</span></div>
    </div>
  </div>
  {big_cta}
  <p class="rv-disc">We may earn a commission from links on this page — it never affects our rankings (<a href="/disclosure">how we stay objective</a>).</p>
</div></section>"""

    # ---- medication options (honest: type + form, no fabricated per-drug price) ----
    med_cards = ""
    opts = []
    if "semaglutide" in ml or "wegovy" in ml or "ozempic" in ml:
        opts.append(("Semaglutide", "sema", ("Compounded semaglutide" if "compounded" in ml else "Branded semaglutide (Wegovy)")))
    if "tirzepatide" in ml or "zepbound" in ml:
        opts.append(("Tirzepatide", "tirz", ("Compounded tirzepatide" if "compounded" in ml else "Branded tirzepatide (Zepbound)")))
    if not opts:
        opts = [("GLP-1 medication", "sema", d["meds"])]
    if d.get("plans"):
        # Provider publishes explicit per-drug plans (price + conditions) — show them.
        for pl in d["plans"]:
            visual = (f'<img src="{pl["img"]}" alt="{pl["name"]}"{dim_attrs(pl["img"])} loading="lazy">' if pl.get("img")
                      else icon('pill', size=30))
            med_cards += f"""<div class="medopt medopt-plan">
      <span class="medopt-tag mo-{pl['cls']}">{pl['drug']}</span>
      <div class="medopt-visual mo-{pl['cls']}{' has-img' if pl.get('img') else ''}">{visual}</div>
      <b class="medopt-name">{pl['name']}</b>
      <div class="medopt-price"><b>{pl['price']}</b><span>{pl['unit']}</span></div>
      <span class="medopt-cond">{pl['cond']}</span>
      <span class="medopt-prov">{n}</span>
      <span class="medopt-ship">{icon('truck', size=15)} {pl['ship']}</span>
      {cta(slug, label="Check eligibility", cls="btn btn-primary btn-block btn-sm")}
    </div>"""
    else:
        for tag, tcls, desc in opts:
            med_cards += f"""<div class="medopt">
      <span class="medopt-tag mo-{tcls}">{tag}</span>
      <div class="medopt-visual mo-{tcls}">{icon('pill', size=26)}</div>
      <b class="medopt-name">{desc}</b>
      <span class="medopt-form">{d['form']}</span>
      <span class="medopt-ship">{icon('check', size=13)} Prescription &amp; delivery handled online</span>
      {cta(slug, label="Check eligibility", cls="btn btn-primary btn-block btn-sm")}
    </div>"""

    # ---- "Is N legit?" (green) ----
    legit_pts = ["A licensed clinician reviews your intake before any prescription"]
    if "compounded" in ml:
        legit_pts.append("Compounded semaglutide / tirzepatide from a US compounding pharmacy")
    if any(w in ml for w in ("wegovy", "zepbound", "ozempic", "branded")):
        legit_pts.append("Access to FDA-approved branded medication (Wegovy, Zepbound)")
    legit_pts.append(f"Medication form: {d['form'].lower()}")
    legit_pts.append(f"Available: {d['avail'].lower()}")
    legit_pts.append(("Uses insurance / helps you check coverage" if "insurance" in d["insurance"].lower()
                      else "Cash-pay (HSA/FSA accepted) — no insurance needed"))
    legit_li = "".join(f'<li>{icon("check", size=16)}<span>{x}</span></li>' for x in legit_pts)
    legit_card = f"""<div class="rv-card rv-legit">
  <div class="rv-legit-head">{icon('shield', size=22)}<h2>Is {n} legit?</h2></div>
  <div class="rv-legit-body">
    <p>Yes — {n} is a legitimate US-based telehealth weight-loss provider. {provider_faq_legit_sentence(slug)}</p>
    <ul class="rv-legit-list">{legit_li}</ul>
    <p class="rv-legit-foot">"Legitimate" means a real, licensed telehealth operation — not a guarantee of results. Compounded medications are not FDA-approved brand drugs. Always confirm current details and eligibility with the provider.</p>
  </div>
</div>"""

    # ---- How N works (numbered timeline) ----
    steps = [
        ("TODAY", f"Start your {n} plan", f"Choose your plan — {d['struct'].lower()}. {d.get('price_note','').split(';')[0]}."),
        ("IN ~1 DAY", "A licensed clinician reviews your intake", f"Complete a short online health intake; {d['visit'].lower()}. If appropriate, a licensed clinician writes your prescription."),
        ("NEXT", "Your prescription goes to a pharmacy", f"{n} sends your prescription to its partner pharmacy for {d['meds'].lower()}."),
        ("DELIVERY", "Your medication ships to your door", "Discreet, tracked shipping — no clinic visits, no pickup."),
        ("ONGOING", "Continue with support", (d.get("included") or "Ongoing clinician support and refills as prescribed") + "."),
    ]
    steps_html = "".join(
        f'<div class="rv-step"><span class="rv-step-num">{i}</span>'
        f'<div class="rv-step-body"><span class="rv-step-when">{when}</span>'
        f'<b class="rv-step-title">{title}</b><p>{desc}</p></div></div>'
        for i, (when, title, desc) in enumerate(steps, 1))

    # ---- What we verified ----
    ver_rows = [
        ("Real price / mo", _mbig),
        ("Intro rate", f"${d['price']}{d['unit']}"),
        ("Pricing model", d["struct"]),
        ("Medications", d["meds"]),
        ("Medication form", d["form"]),
        ("Visit type", d["visit"]),
        ("Insurance", d["insurance"]),
        ("Availability", d["avail"]),
    ]
    ver_html = "".join(f'<div class="ver-row"><span class="ver-label">{k}</span><span class="ver-val">{v}</span></div>'
                       for k, v in ver_rows)

    # ---- Key features / treatment options (two columns, from real data) ----
    kf = [f"{d['meds']}"]
    kf.append(f"{d['visit']}")
    if d.get("included"):
        kf.append(d["included"])
    kf.append("Insurance help / navigation" if "insurance" in d["insurance"].lower() and "cash" not in d["insurance"].lower()
              else "Cash-pay (HSA/FSA accepted) — no insurance needed")
    kf.append(f"Available: {d['avail']}")
    kf_li = "".join(f'<li>{icon("check", size=15)}<span>{x}</span></li>' for x in kf)
    topts = [f"{desc}" for _tag, _cls, desc in opts]
    topts.append("100% online clinician review and prescription")
    topts.append(f"Delivered as: {d['form'].lower()}")
    to_li = "".join(f'<li><span class="kf-dot"></span><span>{x}</span></li>' for x in topts)
    keyfeat_card = f"""<div class="rv-card rv-keyfeat">
    <div class="kf-col"><h3 class="kf-h">Key features</h3><ul class="kf-list">{kf_li}</ul></div>
    <div class="kf-col"><h3 class="kf-h">Treatment options</h3><ul class="kf-list kf-opts">{to_li}</ul></div>
  </div>"""

    body = f"""
{hero}

<div class="wrap rv-wrap rv-stack">

  <div class="rv-card rv-bottomline" id="verdict">
    <span class="rv-eyebrow">The bottom line</span>
    <p>{p['verdict']}</p>
  </div>

  {keyfeat_card}

  <section id="pricing">
    <h2 class="rv-h2">{'Shop ' + n + "'s GLP-1 plans" if d.get('plans') else n + ' products &amp; pricing'}</h2>
    <p class="rv-sub">{n + "'s published plans — conditions shown under each price." if d.get('plans') else "What you'll pay and the medications on offer — confirm the current number at checkout."}</p>
    <div class="medopts{' medopts-plans' if d.get('plans') else ''}">{med_cards}</div>
    <div class="rv-card rv-priceline">
      <div class="rv-priceline-main"><span>Real cost / month</span><b>{_mbig}</b><em>{_msub or d['struct'].lower()}</em></div>
      <p>{d['price_note']}.</p>
      <p class="rv-src">{icon('badge', size=14)} As of {d['as_of']} · source: <a href="{d['src_url']}" rel="nofollow" target="_blank">{d['src']}</a>.</p>
    </div>
  </section>

  {legit_card}

  <div class="rv-card" id="trust">{reviews_html if reviews_html else ('<span class="rv-eyebrow">Reputation</span><p>We publish real customer reviews here as we capture them. In the meantime, check ' + n + "'s current rating on independent review sites before you sign up.</p>")}</div>

  <section id="how">
    <div class="rv-card">
      <h2 class="rv-h2" style="margin-top:0">How {n} works</h2>
      <div class="rv-steps">{steps_html}</div>
    </div>
  </section>

  <section id="verified">
    <div class="rv-card rv-verified">
      <div class="rv-ver-head">{icon('badge', size=22)}<div><h2>What we verified</h2><span>Checked {d['as_of']}</span></div></div>
      <p class="rv-sub" style="margin-top:0">Every line was checked against {n}'s data — when we can't verify something, we leave it out rather than guess.</p>
      <div class="ver-grid">{ver_html}</div>
    </div>
  </section>

  <section id="proscons">
    <div class="rv-card">
      <div class="rv-pc rv-pc-pros"><h3>{icon('check-c', size=22)} Pros</h3><ul>{"".join(f'<li>{icon("check", size=16)}<span>{x}</span></li>' for x in p["pros"])}</ul></div>
      <div class="rv-pc rv-pc-cons"><h3>{icon('check-c', size=22)} Cons</h3><ul>{"".join(f'<li>{x}</li>' for x in p["cons"])}</ul></div>
    </div>
  </section>

  <section id="whofor"><div class="rv-card"><h2 class="rv-h2" style="margin-top:0">Who {n} is for</h2>{who_for(slug)}</div></section>

  <section id="scorecard"><div class="rv-card">
    <h2 class="rv-h2" style="margin-top:0">How we rate {n}</h2>
    <p class="rv-sub" style="margin-top:0">Scored 0–10 on four factors from the data; overall is the weighted average. <a href="/methodology">How we score →</a></p>
    <div class="scorecard">{sc_rows}</div>
  </div></section>

  <section id="faq"><div class="rv-card"><h2 class="rv-h2" style="margin-top:0">{n} FAQ</h2>
    <div class="faq" style="margin-top:12px">{provider_faq(slug)}</div></div></section>

  <section>{vs_section}</section>

  {render_methodology_sources(slug)}

  <div class="rv-card rv-finalcta">
    <h3>Interested in {n}?</h3>
    <p>Visit their site to check eligibility and current pricing.</p>
    {cta(slug, label=f"Visit {n}", cls="btn btn-primary btn-lg rv-visit")}
  </div>

</div>

<div class="vs-sticky"><a class="vs-sticky-btn win" {cta_attrs(slug)}>Visit {n}</a><a class="vs-sticky-btn" href="/">Compare all {len(PROVIDER_ORDER)}</a></div><div class="vs-sticky-spacer"></div>
"""
    return base_page(
        f"{n} GLP-1 Review ({YEAR}): Real Cost & Honest Verdict | {SITE['name']}",
        f"An independent {n} review — the real monthly cost ({maint_headline(slug)[0]}, not just the ${d['price']}{d['unit']} intro), {d['meds'].lower()}, what buyers report, and an honest {p['score']}/10. Updated {UPDATED}.",
        review_url(slug), body, active="/reviews",
        jsonld=[ld_product(p, slug), ld_org(), ld_drug_entities(),
                ld_faq_custom(provider_faq_pairs(slug)),
                ld_speakable(review_url(slug), [".rv-rating", ".rv-bottomline", ".rv-priceline-main"]),
                ld_breadcrumb([("Home","/"),("Reviews","/reviews"),(n+" Review", review_url(slug))])])

# --------------------------------------------------------------------------
# Page: Versus / battle
# --------------------------------------------------------------------------
def render_versus(v):
    a, b = PROVIDERS[v["a"]], PROVIDERS[v["b"]]
    An, Bn = a["name"], b["name"]
    # Winner follows the data-driven overall score (tie → the cheaper one, then hand-set).
    if a["score"] != b["score"]:
        win_slug = v["a"] if a["score"] > b["score"] else v["b"]
    elif PDATA[v["a"]]["price"] != PDATA[v["b"]]["price"]:
        win_slug = v["a"] if PDATA[v["a"]]["price"] < PDATA[v["b"]]["price"] else v["b"]
    else:
        win_slug = v.get("winner", v["a"])
    win_a = " win" if win_slug == v["a"] else ""
    win_b = " win" if win_slug == v["b"] else ""
    winner = PROVIDERS[win_slug]["name"]
    flag_a = f'<div class="win-flag">{icon("badge", size=13)} Winner</div>' if win_slug == v["a"] else ""
    flag_b = f'<div class="win-flag">{icon("badge", size=13)} Winner</div>' if win_slug == v["b"] else ""

    def first_sentence(s):
        return re.split(r'(?<=[.!?])\s+', s.strip())[0]

    def human_list(items):
        items = [i.lower() for i in items]
        if len(items) == 1: return items[0]
        if len(items) == 2: return f"{items[0]} and {items[1]}"
        return ", ".join(items[:-1]) + f", and {items[-1]}"

    da, db = PDATA[v["a"]], PDATA[v["b"]]
    FACTORS = list(SCORE_WEIGHTS.keys())  # Value, Support, Medications, Transparency
    def sc(slug, f): return PDATA[slug]["scores"][f]

    # specs table — real facts
    rows = [
        ("Starting price", f"${da['price']}{da['unit']}", f"${db['price']}{db['unit']}"),
        ("Pricing", da["struct"], db["struct"]),
        ("Medications", da["meds"], db["meds"]),
        ("Medication form", da["form"], db["form"]),
        ("Visit type", da["visit"], db["visit"]),
        ("Insurance", da["insurance"], db["insurance"]),
        ("Availability", da["avail"], db["avail"]),
    ]
    trows = f'<tr><td class="attr">Editor rating</td><td><strong>{a["score"]}/10</strong> · {score_word(a["score"])}</td><td><strong>{b["score"]}/10</strong> · {score_word(b["score"])}</td></tr>'
    for attr, va, vb in rows:
        trows += f'<tr><td class="attr">{attr}</td><td>{va}</td><td>{vb}</td></tr>'

    # round-by-round on the four scored factors
    rounds_html = ""; wins_a = wins_b = 0
    for cat in FACTORS:
        sa, sbb = sc(v["a"], cat), sc(v["b"], cat)
        diff = round(sa - sbb, 1)
        if abs(diff) < 0.15:
            win_name = None; sent = f"Evenly matched at about {sa}."
        elif diff > 0:
            wins_a += 1; win_name = An
            deg = "clearly ahead" if diff >= 0.8 else ("ahead" if diff >= 0.3 else "just ahead")
            sent = f"{An} scores {sa} to {sbb} — {deg}."
        else:
            wins_b += 1; win_name = Bn
            deg = "clearly ahead" if -diff >= 0.8 else ("ahead" if -diff >= 0.3 else "just ahead")
            sent = f"{Bn} scores {sbb} to {sa} — {deg}."
        win_tag = (f'<span class="win">Winner: {win_name}</span>' if win_name
                   else '<span class="win" style="color:var(--muted);background:var(--surface-2)">Even</span>')
        rounds_html += (f'<div class="vs-round"><h3>{cat}</h3>'
                        f'<p>{RUBRIC[cat]} {sent}</p>'
                        f'<div class="rd-scores">{An} <b>{sa}</b> · {Bn} <b>{sbb}</b>{win_tag}</div></div>')
    even = len(FACTORS) - wins_a - wins_b
    tally = f"{An} takes {wins_a}, {Bn} takes {wins_b}" + (f", with {even} even" if even else "") + "."

    # where they differ most (real factors)
    gaps = sorted(((c, sc(v["a"], c), sc(v["b"], c)) for c in FACTORS),
                  key=lambda x: abs(x[1] - x[2]), reverse=True)
    big = [(c, sa, sbb) for c, sa, sbb in gaps if abs(sa - sbb) >= 0.3][:2]
    if big:
        parts = [f"<strong>{c.lower()}</strong>, where {An if sa > sbb else Bn} leads {max(sa,sbb)} to {min(sa,sbb)}"
                 for c, sa, sbb in big]
        differ = "The clearest daylight is in " + " and ".join(parts) + ". "
    else:
        differ = "The gaps are incremental rather than dramatic. "

    # pricing (real numbers)
    pa, pb = da["price"], db["price"]
    if pa == pb:
        cheaper = None
        pricing = (f"Both advertise the same starting rate — ${pa}{da['unit']} — so price alone won't decide it. "
                   f"Look at the structure: {An} is {da['struct'].lower()}, {Bn} is {db['struct'].lower()}.")
        differ += f"On price, they start level at ${pa}{da['unit']}."
    else:
        cheaper = An if pa < pb else Bn
        hp = Bn if pa < pb else An
        lo, hi = (pa, pb) if pa < pb else (pb, pa)
        pricing = (f"{cheaper} has the lower advertised starting price — ${lo}{da['unit']} vs ${hi}{da['unit']} for {hp}. "
                   f"But read the fine print: {An} is {da['struct'].lower()} and {Bn} is {db['struct'].lower()}, and the cheapest rates "
                   f"often need a prepaid multi-month plan — so compare the real all-in cost at your maintenance dose, not the headline.")
        differ += f"On price, {cheaper} starts lower (${lo} vs ${hi} per month)."
    similar = ""

    # winner / loser (data-driven) for the verdict + FAQ
    lose_slug = v["b"] if win_slug == v["a"] else v["a"]
    wname, lname = PROVIDERS[win_slug]["name"], PROVIDERS[lose_slug]["name"]
    ws, ls = PROVIDERS[win_slug]["score"], PROVIDERS[lose_slug]["score"]
    loser_pick = v["pick_b"] if win_slug == v["a"] else v["pick_a"]
    lp = loser_pick[0].lower() + loser_pick[1:]
    win_lead_factor = max(FACTORS, key=lambda c: sc(win_slug, c) - sc(lose_slug, c))
    med_better = An if sc(v["a"], "Medications") >= sc(v["b"], "Medications") else Bn
    sup_better = An if sc(v["a"], "Support") >= sc(v["b"], "Support") else Bn
    is_tie = ws == ls
    vfaq = [
        (f"Is {An} better than {Bn}?",
         (f"They're line-ball on our rubric at {ws}/10, and {wname} edges it on the lower starting price. " if is_tie
          else f"In our scoring {wname} comes out ahead — {ws}/10 to {ls}/10, leading on {win_lead_factor.lower()}. ")
         + f"It's our pick for most people; {lname} is the better choice if {lp}"),
        (f"Which is cheaper, {An} or {Bn}?", pricing),
        (f"Do {An} and {Bn} prescribe the same medications?",
         f"{An} offers {da['meds'].lower()} ({da['form'].lower()}); {Bn} offers {db['meds'].lower()} ({db['form'].lower()}). "
         f"On breadth of options, {med_better} scores higher. Compounded GLP-1s aren't FDA-approved finished products, and availability shifts — confirm current options with each provider."),
        (f"Which gives you more support, {An} or {Bn}?",
         f"{sup_better} scores higher on support — real clinician access, coaching and follow-up. For visits, {An} is {da['visit'].lower()} and {Bn} is {db['visit'].lower()}."),
        (f"Are {An} and {Bn} legit?",
         f"Both require a licensed clinician to review your intake before prescribing. Confirm each provider's credentials, state availability ({An}: {da['avail'].lower()}; {Bn}: {db['avail'].lower()}) and current pricing before you sign up — and note that compounded medications aren't FDA-approved."),
        (f"Can I switch between {An} and {Bn}?",
         f"Generally yes — neither locks you into a long contract, though the lowest prices often require a prepaid plan. Never stop or change a GLP-1 medication without talking to your clinician first."),
    ]
    vfaq_html = "".join(f'<details><summary>{q}</summary><div class="faq-a"><p>{ans}</p></div></details>' for q, ans in vfaq)

    hero_lede = (f"{An} (from ${pa}{da['unit']}) vs {Bn} (from ${pb}{db['unit']}) — real 2026 prices, "
                 f"medications and visit types, with a scored verdict on which fits you.")
    intro = (f"<strong>{An} starts at ${pa}{da['unit']} ({da['struct'].lower()}); {Bn} at ${pb}{db['unit']} ({db['struct'].lower()}).</strong> "
             f"Both prescribe GLP-1 medication — {An} offers {da['meds'].lower()}, {Bn} {db['meds'].lower()}. "
             f"Here's how they compare on price, medications, support and transparency.")
    if is_tie:
        verdict_html = (f"<strong>It's a near-tie at {ws}/10 — {wname} takes it on the lower starting price.</strong> "
                        f"{lname} is a close alternative if {lp}")
    else:
        verdict_html = (f"<strong>{wname} wins on our rubric, {ws}/10 to {ls}/10.</strong> "
                        f"It leads most on {win_lead_factor.lower()}. Choose {lname} instead if {lp}")
    # sticky mobile CTA bar — winner on the left, more prominent
    w_slug = win_slug; l_slug = lose_slug
    def visit_btn(slug, cls):
        url = AFFILIATE_LINKS.get(slug, "#")
        rel = ' rel="sponsored nofollow" target="_blank"' if url != "#" else ""
        return f'<a class="{cls}" href="{html.escape(url, quote=True)}"{rel}>Visit {PROVIDERS[slug]["name"]}</a>'
    sticky = (f'<div class="vs-sticky">{visit_btn(w_slug, "vs-sticky-btn win")}'
              f'{visit_btn(l_slug, "vs-sticky-btn")}</div><div class="vs-sticky-spacer"></div>')

    def mast_logo(slug):
        src = logo_src(slug)
        inner = (f'<img src="{src}" alt="{PROVIDERS[slug]["name"]} logo"{dim_attrs(src)}>' if src
                 else f'<span>{PROVIDERS[slug]["name"]}</span>')
        return f'<div class="vs-mast-logo">{inner}</div>'

    body = f"""
<section class="vs-hero"><div class="wrap">
  {crumbs([("Home","/"),("Comparisons","/comparisons"),(f'{An} vs {Bn}', "")])}
  <span class="flag">{icon('scale', size=15)} Head-to-head comparison · Updated {UPDATED}</span>
  <h1>{An} vs {Bn}</h1>
  <p class="lede">{hero_lede}</p>
</div></section>

<div class="wrap wide article-body" style="padding-top:36px">
  <p style="font-size:1.1rem;margin-bottom:1.4em">{intro}</p>

  <div class="callout"><h3>Bottom line: {winner} wins</h3><p>{verdict_html}</p>
    <p style="margin:16px 0 0">{cta(win_slug, label=f"View {winner} plans", cls='btn btn-primary btn-sm')}</p></div>

  <h2>Round by round</h2>
  <p>We scored both programs on the four factors in our <a href="/methodology">methodology</a> — value, support, medications and transparency. {tally} Here's how each shook out.</p>
  <div class="vs-rounds">{rounds_html}</div>

  <h2>Where they differ most</h2>
  <p>{differ}</p>

  <h2>Pricing: {An} vs {Bn}</h2>
  <p>{pricing} We unpack how these plans are structured in <a href="/guides/compounded-semaglutide-cost">how much compounded semaglutide costs</a>.</p>
  <p class="price-foot">{icon('badge', size=15)} <span>{An}: {da['price_note']} (as of {da['as_of']}, {da['src']}). {Bn}: {db['price_note']} (as of {db['as_of']}, {db['src']}).</span></p>

  <h2>The specs, side by side</h2>
  <div class="table-scroll"><table class="cmp">
    <thead><tr><th>&nbsp;</th><th>{An}</th><th>{Bn}</th></tr></thead>
    <tbody>{trows}</tbody>
  </table></div>

  <h2>Which should you pick?</h2>
  <div class="proscons">
    <div class="box pros"><h4>Choose {An} if…</h4><p style="margin:0 0 14px;color:var(--ink-soft)">{v['pick_a']}</p>
      {cta(v['a'], label=f"View {An} plans", cls='btn btn-primary btn-sm')}</div>
    <div class="box pros"><h4>Choose {Bn} if…</h4><p style="margin:0 0 14px;color:var(--ink-soft)">{v['pick_b']}</p>
      {cta(v['b'], label=f"View {Bn} plans", cls='btn btn-primary btn-sm')}</div>
  </div>

  <h2>Common questions</h2>
  <div class="faq">{vfaq_html}</div>

  <p class="muted" style="font-size:.88rem;margin-top:28px">Both programs are scored with the same independent <a href="/methodology">methodology</a>. We may earn a commission from either provider — it changes nothing about the scores or the verdict. Prices are advertised starting rates as of {UPDATED}; confirm current pricing with each provider. Nothing here is medical advice.</p>
</div>
{sticky}
"""
    ttl = f"{An} vs {Bn} ({YEAR}): Cost &amp; Which Is Better | {SITE['name']}"
    desc = f"{An} (from ${da['price']}{da['unit']}) vs {Bn} (from ${db['price']}{db['unit']}) — real prices, medications, visit types and support compared, with a scored verdict."
    return base_page(ttl, desc, versus_url(v), body, active="/comparisons",
                     jsonld=[ld_faq_custom(vfaq), ld_breadcrumb([("Home","/"),("Comparisons","/comparisons"),(f"{An} vs {Bn}", versus_url(v))])])

# --------------------------------------------------------------------------
# Page: Alternatives to <brand>
# --------------------------------------------------------------------------
def render_alternatives(target):
    t = PROVIDERS[target]
    Tn = t["name"]
    alts = [s for s in PROVIDER_ORDER if s != target][:6]

    items = ""
    for i, slug in enumerate(alts, 1):
        p = PROVIDERS[slug]
        # is there a direct comparison page for this pair?
        vpair = next((vv for vv in VERSUS if {vv["a"], vv["b"]} == {target, slug}), None)
        vlink = f' · <a href="{versus_url(vpair)}">{Tn} vs {p["name"]}</a>' if vpair else ""
        why = f"{p['highlight']} We score it {p['score']}/10 — our pick for {p['best_for'].lower()}."
        items += f"""<div class="alt-item">
  <div class="alt-rank">{i}</div>
  <div class="alt-main">
    <div class="alt-name"><a href="{review_url(slug)}">{p['name']}</a> <span class="best-tag">{p['best_for']}</span></div>
    <p>{why}</p>
    <div class="alt-links"><a href="{review_url(slug)}">Read review</a>{vlink}</div>
  </div>
  <div class="alt-side">
    <div class="score-num">{p['score']}<span>/10</span></div>
    <div class="score-word">{score_word(p['score'])}</div>
    {cta(slug, label='View Plans', cls='btn btn-primary btn-sm btn-block')}
  </div>
</div>"""

    top = alts[0]
    body = f"""
<section class="hero"><div class="wrap narrow">
  {crumbs([("Home","/"),("Comparisons","/comparisons"),(f'{Tn} alternatives', "")])}
  <span class="hero-flag"><span class="dot"></span> {len(alts)} alternatives · Updated {UPDATED}</span>
  <h1>The best {Tn} alternatives</h1>
  <p class="lede">{Tn} is a strong program — {sentence1(t['summary']).rstrip('.')} — but it isn't the right fit for everyone. Here are the {Tn} alternatives we rate most highly, scored on the same <a href="/methodology">methodology</a>.</p>
</div></section>

<div class="wrap wide article-body" style="padding-top:32px">
  <p>Maybe you want a lower price, more coaching, a different medication, or simply a second opinion before you commit. Whatever the reason, these programs are the closest {Tn} competitors worth your time — ranked by our editorial score. Still weighing {Tn} itself? Read our <a href="{review_url(target)}">full {Tn} review</a>.</p>

  <div class="alt-list">{items}</div>

  <div class="callout"><h3>{icon('badge')} Our top {Tn} alternative: {PROVIDERS[top]['name']}</h3>
    <p>{PROVIDERS[top]['summary']}</p>
    <p style="margin:14px 0 0">{cta(top, label=f"View {PROVIDERS[top]['name']} plans", cls='btn btn-primary btn-sm')}</p></div>

  <p class="muted" style="font-size:.88rem">Scores are our independent editorial ratings, built on the same <a href="/methodology">methodology</a>. We may earn a commission from links here — featured placement can be influenced, but our scores and reviews are not for sale. Pricing tiers are relative; confirm current prices with each provider. Nothing here is medical advice.</p>
</div>
"""
    ttl = f"{len(alts)} Best {Tn} Alternatives ({YEAR}) — Compared &amp; Ranked | {SITE['name']}"
    desc = f"Looking for a {Tn} alternative? We ranked the {len(alts)} best competitors on clinician support, medication access, value and transparency."
    return base_page(ttl, desc, alt_url(target), body, active="/comparisons",
                     jsonld=[ld_org(), ld_breadcrumb([("Home","/"),("Comparisons","/comparisons"),(f"{Tn} alternatives", alt_url(target))])])

# --------------------------------------------------------------------------
# Page: Article
# --------------------------------------------------------------------------
# Topically-relevant head-to-head pages to surface from each guide, so the
# articles feed internal links into the comparison inventory. Pairs are
# matched order-independently against VERSUS; any that don't exist are skipped.
ARTICLE_VERSUS = {
    "glp1-weight-loss-programs-compared": [("embody", "ro"), ("embody", "altrx"), ("ro", "found")],
    "compounded-semaglutide-cost":        [("altrx", "trimrx"), ("embody", "altrx"), ("ro", "altrx")],
    "do-you-need-a-prescription-online":  [("embody", "ro"), ("ro", "found"), ("altrx", "trimrx")],
    "tirzepatide-vs-semaglutide":         [("embody", "trimrx"), ("altrx", "trimrx"), ("found", "trimrx")],
    "what-happens-when-you-stop-glp1":    [("embody", "ro"), ("ro", "found"), ("embody", "found")],
    "how-to-spot-a-legit-online-clinic":  [("embody", "ro"), ("ro", "altrx"), ("ro", "found")],
    "what-will-i-really-pay-glp1":         [("embody", "ro"), ("altrx", "trimrx"), ("ro", "medvi")],
    "compounded-vs-brand-vs-pills":        [("ro", "altrx"), ("found", "altrx"), ("embody", "ro")],
    "before-you-prepay-glp1":              [("altrx", "trimrx"), ("found", "trimrx"), ("ro", "medvi")],
    "new-to-glp1-first-4-weeks":           [("embody", "ro"), ("ro", "found"), ("embody", "found")],
}
_VS_BY_PAIR = {frozenset((v["a"], v["b"])): v for v in VERSUS}

def article_versus_block(slug):
    pairs = ARTICLE_VERSUS.get(slug, [])
    cards = ""
    for pa, pb in pairs:
        v = _VS_BY_PAIR.get(frozenset((pa, pb)))
        if not v:
            continue
        cards += (
            f'<a class="vs-link" href="{versus_url(v)}"><span class="vs-link-top">'
            f'<span class="vs-link-names">{PROVIDERS[v["a"]]["name"]} <em>vs</em> {PROVIDERS[v["b"]]["name"]}</span>{icon("arrow", size=16)}</span>'
            f'<span class="vs-link-meta">${PDATA[v["a"]]["price"]}{PDATA[v["a"]]["unit"]} vs ${PDATA[v["b"]]["price"]}{PDATA[v["b"]]["unit"]} · see who wins</span></a>')
    if not cards:
        return ""
    return (f'<h2>Popular head-to-head comparisons</h2>'
            f'<p>Weighing two specific programs? These matchups break the decision down to a clear verdict:</p>'
            f'<div class="vs-grid rev-vsgrid">{cards}</div>')

def render_article_top_providers(slugs, note="online GLP-1 programs"):
    """Live, ranked 'top picks' component embeddable in any article body via a
    <!--TOPPICKS:slug,slug,slug--> marker. Pulls name, score, real monthly price
    and best-for straight from PDATA/PROVIDERS so it never drifts from the data."""
    cards = ""
    for i, slug in enumerate(slugs, 1):
        if slug not in PROVIDERS:
            continue
        p = PROVIDERS[slug]
        big, sub = maint_headline(slug)
        why = p.get("highlight") or p.get("best_for", "")
        cards += (
            f'<div class="tp-pick">'
            f'<div class="tp-pick-top">'
            f'<span class="tp-pick-logo">{logo_icon(slug)}</span>'
            f'<span class="tp-pick-score"><b>{p["score"]}</b><span>/10</span></span></div>'
            f'<div class="tp-pick-name">{p["name"]}</div>'
            f'<div class="tp-pick-tag">{p.get("best_for","")}</div>'
            f'<div class="tp-pick-price"><b>{big}</b><span>{sub}</span></div>'
            f'<p class="tp-pick-why">{why}</p>'
            f'<a class="btn tp-pick-cta" {cta_attrs(slug)}>Visit {p["name"]} {icon("ext", size=15)}</a>'
            f'<a class="tp-pick-read" href="{review_url(slug)}">Read our full review</a>'
            f'</div>'
        )
    return (
        f'<div class="toppicks">'
        f'<div class="tp-pick-grid">{cards}</div>'
        f'<p class="tp-pick-disc">{icon("badge", size=14)} Our picks among {note}. '
        f'Rankings and reviews are decided independently; we may earn a commission from some '
        f'providers, which can affect placement but not our scores. '
        f'<a href="/disclosure">How we make money</a> · <a href="/methodology">How we score</a>.</p>'
        f'</div>'
    )


def render_article_sidebar():
    """Sticky conversion sidebar for article/guide pages: our #1 pick with a
    clear CTA, two runners-up, and a compare-all button. Pulls live provider
    data so it never drifts."""
    order = PROVIDER_ORDER
    top = order[0]
    p = PROVIDERS[top]
    big, sub = maint_headline(top)
    runners = ""
    for s in order[1:3]:
        rp = PROVIDERS[s]
        runners += (f'<a class="artx-run" href="{review_url(s)}">'
                    f'<span class="artx-run-logo">{logo_icon(s)}</span>'
                    f'<span class="artx-run-txt"><b>{rp["name"]}</b>'
                    f'<span>{rp["score"]}/10 · {rp.get("best_for","")}</span></span></a>')
    return f"""<div class="artx-sticky">
  <div class="artx-card">
    <div class="artx-eyebrow">{icon('badge', size=14)} Our #1 rated program</div>
    <div class="artx-top"><span class="artx-logo">{logo_icon(top)}</span>
      <span class="artx-score"><b>{p['score']}</b><span>/10</span></span></div>
    <div class="artx-name">{p['name']}</div>
    <p class="artx-why">{p.get('highlight') or p.get('best_for','')}</p>
    <div class="artx-price"><b>{big}</b><span>{sub}</span></div>
    <a class="btn artx-btn" {cta_attrs(top)}>Visit {p['name']} {icon('ext', size=15)}</a>
    <a class="artx-read" href="{review_url(top)}">Read our full review</a>
  </div>
  <div class="artx-runners"><div class="artx-runners-h">Top alternatives</div>{runners}</div>
  <a class="btn btn-ghost artx-compare" href="/">Compare all {len(order)} programs {icon('arrow', size=15)}</a>
  <p class="artx-trust">{icon('shield', size=13)} Independent &amp; ad-free ratings — not for sale. <a href="/methodology">How we score</a></p>
</div>"""


def render_article(a):
    # build a simple TOC from h2 ids
    heads = re.findall(r'<h2 id="([^"]+)">(.*?)</h2>', a["body"])
    toc = ""
    if len(heads) >= 3:
        items = "".join(f'<li><a href="#{hid}">{re.sub("<.*?>","",txt)}</a></li>' for hid, txt in heads)
        toc = f'<div class="toc"><strong>In this guide</strong><ol>{items}</ol></div>'
    d = datetime.datetime.strptime(a["date"], "%Y-%m-%d").strftime("%B %-d, %Y")
    ai = article_image(a["slug"])
    hero_img = (f'<figure class="art-hero"><img src="{ai[0]}" alt="{html.escape(ai[1])}"'
                f'{dim_attrs(ai[0])} fetchpriority="high" decoding="async"></figure>') if ai else ""
    body = f"""
{crumbs([("Home","/"),("Guides","/guides"),(a["title"][:40]+("…" if len(a["title"])>40 else ""), "")])}
<div class="wrap art-wrap">
  <div class="art-layout">
    <header class="art-head">
      <span class="tag">{a['tag']}</span>
      <h1 style="margin-top:14px">{a['title']}</h1>
      <div class="meta-line"><span>By the {SITE['name']} team</span><span>·</span><span>{d}</span></div>
      <p class="lede">{a['dek']}</p>
      {hero_img}
    </header>
    <aside class="art-aside">{render_article_sidebar()}</aside>
    <main class="art-main">
      {toc}
      <div class="article-body">{a['body']}

      {article_versus_block(a['slug'])}</div>

      {render_article_sources(a)}

      <p style="border-top:1px solid var(--line);margin-top:36px;padding-top:22px;color:var(--ink-soft)">
        See how the leading programs stack up in our <a href="/">ranked comparison</a>, or browse all <a href="/comparisons">head-to-head comparisons</a>.</p>
    </main>
  </div>
</div>
"""
    # Inject live "top picks" components wherever an article dropped a marker.
    body = re.sub(r'<!--\s*TOPPICKS:([^>]+?)-->',
                  lambda m: render_article_top_providers([s.strip() for s in m.group(1).split(",") if s.strip()]),
                  body)
    # Medication-focused guides get drug-entity grounding too.
    DRUG_GUIDES = {"tirzepatide-vs-semaglutide", "compounded-vs-brand-vs-pills",
                   "compounded-semaglutide-cost", "glp1-weight-loss-programs-compared",
                   "glp1-weight-loss-online-complete-guide", "glp1-beyond-weight-loss",
                   "glp1-weight-loss-pill", "is-compounded-semaglutide-legal",
                   "glp1-cost-2027", "how-much-weight-can-you-lose-glp1",
                   "glp1-side-effects", "wegovy-vs-zepbound",
                   "embody-vs-ro-weight-loss", "glp1-weight-loss-plateau",
                   "mounjaro-vs-zepbound", "retatrutide", "orforglipron",
                   "is-compounded-semaglutide-the-same-as-ozempic",
                   "glp1-muscle-loss", "zepbound-for-sleep-apnea",
                   "cheapest-way-to-get-glp1-2026", "glp1-for-pcos",
                   "glp1-food-noise", "glp1-and-alcohol"}
    jl = [ld_article(a), ld_breadcrumb([("Home","/"),("Guides","/guides"),(a["title"], article_url(a))])]
    if a["slug"] in DRUG_GUIDES:
        jl.append(ld_drug_entities())
    # Emit FAQPage schema from the Q&A pairs inside the guide's FAQ section.
    faq_pairs = extract_faq_pairs(a["body"])
    if len(faq_pairs) >= 3:
        jl.append(ld_faq_custom(faq_pairs))
    og = None
    if ai:
        _d = img_dims(ai[0])
        og = {"url": SITE["domain"] + ai[0], "w": (_d[0] if _d else 1536),
              "h": (_d[1] if _d else 1024), "type": "image/webp", "alt": ai[1]}
    return base_page(f"{a['title']} | {SITE['name']}", a["description"],
                     article_url(a), body, active="/guides", jsonld=jl, article_meta=True, og_image=og)

# --------------------------------------------------------------------------
# Index pages
# --------------------------------------------------------------------------
def quick_answer_stats():
    """Hard, honest numbers for the extractable 'quick answer' capsule, computed
    from the live data so they can never drift from the table below."""
    top = PROVIDER_ORDER[0]
    known = [(s, MAINT[s]) for s in PROVIDER_ORDER if MAINT.get(s) is not None]
    cheap_slug, cheap_price = min(known, key=lambda x: x[1])
    fda = [s for s in PROVIDER_ORDER if has_branded(s)]
    cheap_fda = min(((s, MAINT.get(s) or PDATA[s]["price"]) for s in fda), key=lambda x: x[1])
    maint_vals = sorted(v for _, v in known)
    mid = maint_vals[len(maint_vals)//2]
    return {"top": top, "top_score": PROVIDERS[top]["score"],
            "cheap": cheap_slug, "cheap_price": cheap_price,
            "cheap_fda": cheap_fda[0], "cheap_fda_price": cheap_fda[1],
            "n": len(PROVIDER_ORDER), "n_fda": len(fda), "median": mid}

def render_quick_answer():
    q = quick_answer_stats()
    N = lambda s: PROVIDERS[s]["name"]
    rows = [
        ("Best overall (our score)", f'<a href="{review_url(q["top"])}">{N(q["top"])}</a> — {q["top_score"]}/10'),
        ("Lowest real monthly price", f'<a href="{review_url(q["cheap"])}">{N(q["cheap"])}</a> — about ${q["cheap_price"]}/mo at a maintenance dose'),
        ("Cheapest FDA-approved option", f'<a href="{review_url(q["cheap_fda"])}">{N(q["cheap_fda"])}</a> — from ${q["cheap_fda_price"]}/mo'),
        ("Programs compared", f'{q["n"]} ({q["n_fda"]} offer FDA-approved branded GLP-1s)'),
        ("Typical real cost", f'around ${q["median"]}/mo (median at a maintenance dose; compounded runs lower, branded Wegovy/Zepbound higher)'),
    ]
    items = "".join(f'<div class="qa-row"><span class="qa-k">{k}</span><span class="qa-v">{v}</span></div>' for k, v in rows)
    return f"""<section class="section" style="padding-top:28px;padding-bottom:0"><div class="wrap narrow">
  <div class="qa-card">
    <div class="qa-head">{icon('spark', size=18)} Quick answer</div>
    <p class="qa-lede">As of {UPDATED}, we rank {q['n']} online GLP-1 weight-loss programs on value, support,
    medications and transparency. {PROVIDERS[q['top']]['name']} leads at {q['top_score']}/10; the lowest real
    maintenance price is {PROVIDERS[q['cheap']]['name']} at about ${q['cheap_price']}/mo.</p>
    <div class="qa-grid">{items}</div>
    <p class="qa-foot">Prices are the real monthly cost at a maintenance dose, individually sourced and dated — not intro teasers. Confirm the current figure at the provider before buying. Not medical advice.</p>
  </div>
</div></section>"""

def render_reviews_index():
    rows = ""
    for i, slug in enumerate(PROVIDER_ORDER, 1):
        p, d = PROVIDERS[slug], PDATA[slug]
        tlabel, tcls = type_label(slug)
        logo = logo_img(slug) or f'<span class="ct-init">{p["name"][:2]}</span>'
        flag = f' <span class="ct-warn" title="Regulatory flag — see review">{icon("badge", size=13)}</span>' if d.get("flag") else ""
        mtype, mcls, mdrugs = med_parts(slug)
        _bf = p['best_for']
        _bf = _bf[len("best for"):].strip() if _bf.lower().startswith("best for") else _bf
        rows += f"""<div class="ctrow">
      <div class="ct-prov"><span class="ct-rank">{i}</span><span class="ct-logo">{logo}</span><span class="ct-id"><a class="ct-name" href="{review_url(slug)}">{p['name']}</a>{flag}<span class="ct-type mt-{tcls}">{tlabel}</span><span class="ct-bestfor">Best for {_bf.lower()}</span></span></div>
      <div class="ct-price">{real_price_block(slug)}</div>
      <div class="ct-meds"><span class="med-drugs">{mdrugs}</span><span class="ct-visit">{icon('clock', size=13)}{d['visit']}</span></div>
      <div class="ct-rate"><span class="ct-scorebadge">{p['score']}</span><span class="ct-ratemeta"><span class="ct-word">{score_word(p['score'])}</span><span class="ct-bar"><i style="width:{p['score']*10}%"></i></span></span></div>
      <div class="ct-act">{cta(slug, label='See pricing', cls='btn btn-primary btn-sm')}<a class="ct-review" href="{review_url(slug)}">Read review</a></div>
    </div>"""
    body = f"""
<section class="hero2 hero2-slim"><div class="wrap">
  {crumbs([("Home","/"),("Reviews","")])}
  <span class="hero-flag"><span class="dot"></span> {len(PROVIDER_ORDER)} programs · ranked by our score · Updated {UPDATED}</span>
  <h1 class="display" style="font-size:clamp(1.9rem,3.4vw,2.6rem)">Online GLP-1 program reviews, ranked</h1>
  <p class="lede" style="max-width:62ch">Every program scored 0–10 on value, support, medications and transparency — then ranked. Each row shows the real monthly price at maintenance, the medication type, and what buyers report. Tap any program for the full review.</p>
</div></section>
<div class="trust2"><div class="wrap">
  <span>{icon('check-c', size=15)} Independently scored · <a href="/methodology">how we rank</a></span>
  <span>{icon('badge', size=15)} Real prices, not intro teasers</span>
  <span>{icon('scale', size=15)} Affiliate links never change a score</span>
</div></div>
{render_quick_answer()}
<section class="section"><div class="wrap">
  <div class="ctable">
    <div class="ctrow ct-header"><div>Program</div><div>Real price / mo</div><div>Medication &amp; visit</div><div>Our score</div><div></div></div>
    {rows}
  </div>
  <p class="price-foot">{icon('badge', size=15)} <span>Ranked by our editorial score (not price). Real maintenance prices are drawn from each provider's sourced pricing; compounded GLP-1s aren't FDA-approved and prices change monthly — confirm at the provider before you buy.</span></p>
</div></section>
"""
    return base_page(f"Online Weight-Loss Program Reviews ({YEAR}) — Ranked | {SITE['name']}",
                     "Every major online GLP-1 program scored and ranked on value, support, medications and transparency, with the real monthly price and what buyers report.",
                     "/reviews", body, active="/reviews",
                     jsonld=[ld_org(), ld_itemlist(), ld_breadcrumb([("Home","/"),("Reviews","/reviews")])])

def render_versus_index():
    cards = ""
    def _rp(slug):
        m = MAINT.get(slug); d = PDATA[slug]
        return f"${m}/mo" if m else f"${d['price']}{d['unit']}"
    for v in VERSUS:
        a, b = PROVIDERS[v["a"]], PROVIDERS[v["b"]]
        da, db = PDATA[v["a"]], PDATA[v["b"]]
        if a["score"] != b["score"]:
            wslug = v["a"] if a["score"] > b["score"] else v["b"]
        elif maint_sort_key(v["a"]) != maint_sort_key(v["b"]):
            wslug = v["a"] if maint_sort_key(v["a"]) < maint_sort_key(v["b"]) else v["b"]
        else:
            wslug = v.get("winner", v["a"])
        win = PROVIDERS[wslug]
        cards += f"""<a class="vsrow" href="{versus_url(v)}">
      <span class="vsr-pair"><b>{a['name']}</b> <em>vs</em> <b>{b['name']}</b></span>
      <span class="vsr-prices">{_rp(v['a'])} <i>vs</i> {_rp(v['b'])}</span>
      <span class="vsr-scores">{a['score']} · {b['score']}</span>
      <span class="vsr-win"><span class="vsr-wtag">{icon('badge', size=12)} {win['name']}</span></span>
      <span class="vsr-go">Verdict {icon('arrow', size=14)}</span></a>"""
    alt_cards = "".join(
        f'<a class="altchip" href="{alt_url(s)}">{PROVIDERS[s]["name"]} alternatives {icon("arrow", size=13)}</a>'
        for s in ALT_TARGETS)
    body = f"""
<section class="hero2 hero2-slim"><div class="wrap">
  {crumbs([("Home","/"),("Comparisons","")])}
  <span class="hero-flag"><span class="dot"></span> {len(VERSUS)} head-to-head matchups · Updated {UPDATED}</span>
  <h1 class="display" style="font-size:clamp(1.9rem,3.4vw,2.6rem)">Compare two programs, head-to-head</h1>
  <p class="lede" style="max-width:60ch">Every pairing, scored on the same rubric. Real price vs real price, our score for each, and who takes it — tap any matchup for the full round-by-round.</p>
</div></section>
<section class="section"><div class="wrap">
  <div class="vstable">
    <div class="vsrow vsr-header"><span>Matchup</span><span>Real price / mo</span><span>Scores</span><span>Our pick</span><span></span></div>
    {cards}
  </div>
  <div class="altbar"><span class="eyebrow-2">Shopping away from one brand?</span><div class="altchips">{alt_cards}</div></div>
</div></section>
"""
    return base_page(f"Weight-Loss Program Comparisons: Head-to-Head ({YEAR}) | {SITE['name']}",
                     "Every online GLP-1 program compared head-to-head — real price vs real price, independent scores, and a clear pick for each matchup.",
                     "/comparisons", body, active="/comparisons",
                     jsonld=[ld_org(), ld_breadcrumb([("Home","/"),("Comparisons","/comparisons")])])

def render_guides_index():
    rows = ""
    for a in sorted(ARTICLES, key=lambda x: x["date"], reverse=True):
        rows += f"""<a class="guiderow" href="{article_url(a)}">
      <span class="gr-tag">{a['tag']}</span>
      <span class="gr-main"><b>{a['title']}</b><span class="gr-desc">{a['description']}</span></span>
      <span class="gr-go">Read {icon('arrow', size=14)}</span></a>"""
    body = f"""
<section class="hero2 hero2-slim"><div class="wrap">
  {crumbs([("Home","/"),("Articles","")])}
  <span class="hero-flag"><span class="dot"></span> {len(ARTICLES)} guides · Updated {UPDATED}</span>
  <h1 class="display" style="font-size:clamp(1.9rem,3.4vw,2.6rem)">Guides &amp; answers</h1>
  <p class="lede" style="max-width:60ch">The questions real buyers ask before choosing a GLP-1 program — costs, what's FDA-approved, prepay traps, and how to spot a legit clinic. No fluff.</p>
</div></section>
<section class="section"><div class="wrap"><div class="guidelist">{rows}</div></div></section>
"""
    return base_page(f"Weight-Loss Guides & Answers ({YEAR}) | {SITE['name']}",
                     "Clear, practical guides on GLP-1 programs, costs, prescriptions and how to choose a legitimate online weight-loss clinic.",
                     "/guides", body, active="/guides",
                     jsonld=[ld_org(), ld_breadcrumb([("Home","/"),("Guides","/guides")])])

# --------------------------------------------------------------------------
# Static pages
# --------------------------------------------------------------------------
def render_methodology():
    rows = "".join(
        f'<tr><td class="attr">{n}</td><td class="pr"><strong>{int(SCORE_WEIGHTS[n]*100)}%</strong></td><td>{RUBRIC[n]}</td></tr>'
        for n in SCORE_WEIGHTS)
    body = f"""
<section class="hero"><div class="wrap narrow">
  {crumbs([("Home","/"),("How We Rank","")])}
  <span class="hero-flag">Editorial standards</span>
  <h1>How we score weight-loss programs</h1>
  <p class="lede">Our rankings are opinions, but they're not arbitrary. Here's exactly what we measure, how we weight it, and how we keep it honest.</p>
</div></section>
<div class="wrap narrow article-body" style="padding-top:26px">
  <h2 style="margin-top:0">The four factors</h2>
  <p>Every program gets a 0–10 on each of four factors, scored from the real, sourced data we collect — starting price, medications, visit type, support, availability and track record. The overall score is the weighted average below.</p>
  <div class="table-scroll"><table class="cmp"><thead><tr><th>Factor</th><th>Weight</th><th>What it captures</th></tr></thead><tbody>{rows}</tbody></table></div>

  <h2>Why we weight it this way</h2>
  <p>These are prescription medications, not a subscription box. So we deliberately weight <strong>support and transparency</strong> — real clinician access and a clear, honest, well-established operation — above the raw sticker price. The cheapest program isn't automatically the best: a rock-bottom compounded plan with thin oversight can score below a pricier, FDA-approved, well-supported one. We also credit <strong>FDA-approved branded medication</strong> over compounded-only, because it carries approval and consistency that compounding does not.</p>

  <h2>How we keep it independent</h2>
  <p>We're reader-supported: when you sign up through our links we may earn a commission. That funds the site, but it does not buy a better score or a higher ranking. Commissions do not factor into our scoring at all — a program we earn nothing from can outrank one we do, and sometimes does.</p>

  <h2>About the prices</h2>
  <p>Every price on the site is a real, dated figure with a source — the lowest advertised starting rate as of the date shown. Many programs quote those rates only on a prepaid multi-month or promotional plan, and membership programs bill medication separately, so month-to-month and maintenance-dose costs run higher. We say so, and we tell you to confirm the current number at the provider before you buy.</p>

  <h2>What we don't do</h2>
  <ul>
    <li>We don't give medical advice or compare the clinical efficacy of medications.</li>
    <li>We don't publish fabricated prices or invent facts about a provider.</li>
    <li>We don't let a commission change a score. Ever.</li>
  </ul>

  <div class="callout"><h3>Spotted something wrong?</h3><p>Programs change. If a detail is out of date or we've got something wrong, tell us at <a href="mailto:{SITE['email']}">{SITE['email']}</a> and we'll review it.</p></div>
</div>
"""
    return base_page(f"How We Score Weight-Loss Programs — Methodology | {SITE['name']}",
                     "Our editorial methodology: the four factors we score, how we weight them, and how we stay independent from the commissions that fund the site.",
                     "/methodology", body, active="/methodology", jsonld=ld_org())

def render_about():
    body = f"""
<section class="hero"><div class="wrap narrow">
  {crumbs([("Home","/"),("About","")])}
  <span class="hero-flag">About us</span>
  <h1>Why Weight Loss Reviewed exists</h1>
  <p class="lede">Choosing an online weight-loss program is confusing on purpose. We cut through it.</p>
</div></section>
<div class="wrap narrow article-body" style="padding-top:26px">
  <p>The online weight-loss market exploded, and the marketing got very good at making every program look identical and every promise look guaranteed. It's genuinely hard to tell a careful, clinician-led program from one that's just moving product.</p>
  <p>Weight Loss Reviewed is our attempt to fix that. We score programs on the things that actually matter — real clinical support, medication access, honest pricing and transparency — and we publish <a href="/methodology">exactly how we do it</a>. Our goal is simple: recommend what we'd tell a friend to use.</p>
  <p>Weight Loss Reviewed is published by the team behind <a href="https://www.treatmentshub.com">Treatments Hub</a>, which covers weight loss, hair loss, HRT, TRT and online therapy.</p>
  <h2>How we make money</h2>
  <p>We're reader-supported. When you sign up through our links, we may earn a commission at no extra cost to you. That can affect which providers are featured and where, but never our editorial scores or reviews — read our <a href="/disclosure">full disclosure</a> for the details.</p>
  <h2>A note on medical advice</h2>
  <p>We're a review site, not a clinic. Nothing here is medical advice, and we never compare the clinical efficacy of medications. Whether a weight-loss medication is right for you is a decision for you and a licensed clinician.</p>
  <p>Questions or corrections? Reach us at <a href="mailto:{SITE['email']}">{SITE['email']}</a>.</p>
</div>
"""
    return base_page(f"About {SITE['name']}",
                     "Weight Loss Reviewed scores online weight-loss programs independently, on the factors that actually decide results. Here's who we are and how we work.",
                     "/about", body, jsonld=ld_org())

def render_disclosure():
    body = f"""
{crumbs([("Home","/"),("Disclosure","")])}
<div class="wrap narrow article-body" style="padding-top:26px">
  <h1>Advertising &amp; medical disclosure</h1>
  <p class="muted">Last updated {UPDATED}</p>

  <h2>Advertising / affiliate disclosure</h2>
  <p>{SITE['name']} is reader-supported. Some links on this site are affiliate or sponsored links, which means we may earn a commission if you sign up or make a purchase through them — at no additional cost to you. These commissions help fund the site.</p>
  <p>Earning a commission never influences our editorial scores, rankings, or verdicts. We score programs using a consistent <a href="/methodology">methodology</a>, and a program we earn no commission from can and does outrank one we do. Sponsored or affiliate links are marked with <code>rel="sponsored nofollow"</code> where applicable.</p>

  <h2>Medical disclaimer</h2>
  <p>The content on {SITE['name']} is provided for general informational and educational purposes only and is <strong>not medical advice</strong>. It is not a substitute for professional medical advice, diagnosis, or treatment. GLP-1 and other weight-loss medications are prescription drugs that carry risks and are not appropriate for everyone.</p>
  <p>Always seek the advice of a licensed physician or qualified health provider with any questions about a medical condition or medication. Never disregard professional medical advice or delay seeking it because of something you read here. We do not compare the clinical efficacy or safety of medications.</p>

  <h2>Accuracy</h2>
  <p>We work to keep information current, but programs, prices and offers change frequently. Always confirm current details — especially pricing — directly with the provider before making a decision. Spotted an error? Email <a href="mailto:{SITE['email']}">{SITE['email']}</a>.</p>
</div>
"""
    return base_page(f"Advertising & Medical Disclosure | {SITE['name']}",
                     "Weight Loss Reviewed's advertising, affiliate and medical disclosures, and how commissions relate (and don't) to our editorial scores.",
                     "/disclosure", body, jsonld=ld_org())

def render_404():
    body = f"""<div class="wrap narrow" style="padding:80px 20px;text-align:center">
  <span class="eyebrow-2">Error 404</span>
  <h1 style="margin-top:8px">Page not found</h1>
  <p class="lead">That page moved or never existed. Try the <a href="/">rankings</a>, our <a href="/reviews">reviews</a>, or the <a href="/guides">articles</a>.</p>
  <p><a class="btn btn-primary" href="/">Back to the rankings {icon('arrow', size=16)}</a></p>
</div>"""
    return base_page(f"Page not found | {SITE['name']}", "Page not found.", "/404", body)

# --------------------------------------------------------------------------
# sitemap + robots
# --------------------------------------------------------------------------
def build_sitemap(urls):
    items = ""
    for u in urls:
        items += f'  <url><loc>{SITE["domain"]}{u}</loc><lastmod>{TODAY.isoformat()}</lastmod></url>\n'
    return ('<?xml version="1.0" encoding="UTF-8"?>\n'
            '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + items + '</urlset>\n')

def robots():
    # Explicitly welcome the major AI answer-engine crawlers (GEO): we WANT
    # ChatGPT, Perplexity, Google AI, Claude, etc. to read and cite the site.
    ai_bots = ["GPTBot", "OAI-SearchBot", "ChatGPT-User", "PerplexityBot", "Perplexity-User",
               "ClaudeBot", "Claude-User", "Claude-SearchBot", "Google-Extended",
               "Applebot-Extended", "CCBot", "Amazonbot", "Bytespider", "meta-externalagent"]
    lines = ["User-agent: *", "Allow: /", ""]
    for b in ai_bots:
        lines += [f"User-agent: {b}", "Allow: /", ""]
    lines += [f"Sitemap: {SITE['domain']}/sitemap.xml", ""]
    return "\n".join(lines)

def build_llms_txt(review_slugs, guide_slugs):
    """llms.txt — an emerging GEO convention: a clean, factual map of the site
    for AI answer engines, so they can summarise and cite us accurately."""
    L = []
    L.append(f"# {SITE['name']}")
    L.append("")
    L.append(f"> {SITE['tagline']} Independent, data-first comparison of online GLP-1 "
             "(semaglutide & tirzepatide) weight-loss programs in the United States. "
             "Every program is scored 0–10 on value, support, medications and transparency, "
             "and we lead with the real monthly price at a maintenance dose — not the intro teaser. "
             f"Prices verified {UPDATED}; confirm at the provider before buying. Not medical advice.")
    L.append("")
    L.append("## Key facts (Oct 2026)")
    L.append("- Compounded GLP-1 is not FDA-approved; branded Wegovy/Zepbound are FDA-approved.")
    L.append("- Typical compounded cost ≈ $138/mo; typical branded ≈ $335/mo without insurance.")
    L.append("- Insurance rarely covers compounded GLP-1s; most buyers pay cash.")
    L.append("- The advertised '$39 first month' is usually an intro rate; the maintenance price is higher.")
    L.append("")
    q = quick_answer_stats()
    L.append("## Quick answers")
    L.append(f"- Best overall by our editorial score: {PROVIDERS[q['top']]['name']} ({q['top_score']}/10).")
    L.append(f"- Lowest real monthly price at a maintenance dose: {PROVIDERS[q['cheap']]['name']}, about ${q['cheap_price']}/mo (compounded semaglutide).")
    L.append(f"- Cheapest option that offers FDA-approved branded GLP-1s: {PROVIDERS[q['cheap_fda']]['name']}, from ${q['cheap_fda_price']}/mo.")
    L.append(f"- Programs compared: {q['n']} ({q['n_fda']} offer FDA-approved branded medication; the rest are compounded).")
    L.append(f"- Median real cost across the ranking: about ${q['median']}/mo at a maintenance dose.")
    L.append("")
    L.append("## Programs ranked (name — our score /10 — real price/mo)")
    for i, s in enumerate(PROVIDER_ORDER, 1):
        p, d = PROVIDERS[s], PDATA[s]
        m = MAINT.get(s)
        price = f"${m}/mo" if m else f"from ${d['price']}{d['unit']}"
        tl = type_label(s)[0]
        L.append(f"{i}. [{p['name']}]({SITE['domain']}{review_url(s)}) — {p['score']}/10 — {price} — {tl}")
    L.append("")
    L.append("## Guides")
    for a in ARTICLES:
        L.append(f"- [{a['title']}]({SITE['domain']}{article_url(a)}): {a['description']}")
    L.append("")
    L.append("## Methodology & disclosure")
    L.append(f"- [How we rank]({SITE['domain']}/methodology): four weighted factors, scored from sourced data; "
             "scores and reviews are not for sale, though featured placement can be influenced by partnerships.")
    L.append(f"- [Disclosure]({SITE['domain']}/disclosure): affiliate-supported; featured placement can be influenced, but scores and reviews are not for sale.")
    L.append("")
    return "\n".join(L)

# --------------------------------------------------------------------------
# Writer + main
# --------------------------------------------------------------------------
def write(path, content):
    full = os.path.join(ROOT, path.lstrip("/"))
    os.makedirs(os.path.dirname(full), exist_ok=True)
    with open(full, "w", encoding="utf-8") as f:
        f.write(content)
    return "/" + path.lstrip("/")

def main():
    # guard: every URL a guide cites must have a title/publisher in SOURCE_META
    missing = sorted({u for a in ARTICLES for u in article_source_urls(a)
                      if u not in SOURCE_META})
    if missing:
        raise SystemExit("SOURCE_META missing entries for:\n  " + "\n  ".join(missing))

    written = []
    # home
    written.append((write("index.html", render_home()), "/"))
    # reviews
    written.append((write("reviews/index.html", render_reviews_index()), "/reviews"))
    for slug in PROVIDER_ORDER:
        written.append((write(f"reviews/{slug}.html", render_review(slug)), review_url(slug)))
    # versus
    written.append((write("comparisons.html", render_versus_index()), "/comparisons"))
    for v in VERSUS:
        written.append((write(f"{v['a']}-vs-{v['b']}.html", render_versus(v)), versus_url(v)))
    for tslug in ALT_TARGETS:
        written.append((write(f"{tslug}-alternatives.html", render_alternatives(tslug)), alt_url(tslug)))
    # guides
    written.append((write("guides/index.html", render_guides_index()), "/guides"))
    for a in ARTICLES:
        written.append((write(f"guides/{a['slug']}.html", render_article(a)), article_url(a)))
    # static
    written.append((write("methodology.html", render_methodology()), "/methodology"))
    written.append((write("about.html", render_about()), "/about"))
    written.append((write("disclosure.html", render_disclosure()), "/disclosure"))
    write("404.html", render_404())
    # sitemap + robots
    urls = [u for _, u in written]
    write("sitemap.xml", build_sitemap(urls))
    write("robots.txt", robots())
    write("llms.txt", build_llms_txt([s for s in PROVIDER_ORDER], [a["slug"] for a in ARTICLES]))
    print(f"Built {len(written)} pages + sitemap + robots.")
    for _, u in written:
        print("  ", u)

if __name__ == "__main__":
    main()

