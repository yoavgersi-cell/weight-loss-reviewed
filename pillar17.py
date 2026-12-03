# Pillar guide 17 — "Zepbound for Sleep Apnea: What the Data Shows (2026)"
# Deep dive on the OSA indication. Edge: the only FDA-approved GLP-1 for OSA,
# the full SURMOUNT-OSA data, how it sits alongside CPAP, and the coverage-door
# insight (a distinct diagnosis can unlock insurance obesity-only is denied; it
# must be Zepbound, not Mounjaro). Body stored as a module.

P1 = r"""
<div class="callout"><h3>The short version</h3><p>In December 2024, Zepbound (tirzepatide) became the <strong>first-ever medication FDA-approved to treat obstructive sleep apnea (OSA)</strong> — specifically moderate-to-severe OSA in adults with obesity. That's a genuine milestone: until then, OSA had no approved drug at all, only devices like CPAP. The approval rests on the <strong>SURMOUNT-OSA</strong> trials, where tirzepatide cut the apnea-hypopnea index (AHI) — the core measure of how many times an hour your breathing stops or shrinks — by roughly <strong>25 to 29 fewer events per hour</strong> (about a 50–63% reduction), and where <strong>around half of participants improved enough to potentially no longer need OSA treatment</strong> by trial criteria. There's also a quieter, practical angle most coverage misses: because OSA is a <strong>distinct medical diagnosis</strong>, the Zepbound-for-OSA indication can open insurance coverage that a weight-loss-only prescription gets denied — and it has to be <em>Zepbound</em> specifically, since Mounjaro doesn't carry the OSA indication. This guide covers what the data actually shows, how it fits with CPAP, who qualifies, and the coverage reality. None of it is medical advice.</p></div>

<p>Obstructive sleep apnea is common, serious, and badly undertreated. It's when the airway repeatedly collapses during sleep, so you stop breathing for seconds at a time, dozens or even hundreds of times a night — fragmenting sleep, straining the heart, and driving daytime exhaustion. The standard treatment, CPAP, works well when people use it, but a lot of people can't tolerate wearing a mask every night. So a <em>drug</em> that meaningfully reduces OSA severity is a real development, and tirzepatide — the molecule in Zepbound and Mounjaro — is the first to earn that approval.</p>

<p>This guide is the honest, data-first explainer. We'll go through exactly what the SURMOUNT-OSA trials found (with the real AHI numbers), what those numbers mean for how you'd actually feel and function, how the drug sits alongside CPAP rather than simply replacing it, who the approval covers, and the coverage angle that can make Zepbound reachable when a weight-loss prescription isn't. Where a number comes from the trial or the FDA, we cite it, because "it helps sleep apnea" is a vague claim and the specifics are what let you have a real conversation with your doctor.</p>

<p>One scope note: this is about the approved use of Zepbound for OSA, not a recommendation to self-treat. Sleep apnea is diagnosed with a sleep study and managed by clinicians, and stopping an existing OSA treatment on your own is dangerous. With that said, here's what the approval actually is.</p>

<h2 id="the-approval">What this approval actually is</h2>

<p>On its face it's simple, but the details matter. In <strong>December 2024</strong>, the FDA approved Zepbound as the <a href="https://www.fda.gov/news-events/press-announcements/fda-approves-first-medication-obstructive-sleep-apnea" target="_blank" rel="noopener">first drug for moderate-to-severe obstructive sleep apnea in adults with obesity</a>. Three parts of that sentence do a lot of work:</p>
<ul>
<li><strong>"First drug."</strong> Before this, OSA had no FDA-approved medication — treatment meant CPAP, oral appliances, positional therapy, or surgery. Zepbound is the first pharmaceutical option, which is why it got so much attention.</li>
<li><strong>"Moderate-to-severe."</strong> The approval is for OSA that's at least moderate (not mild), as measured by a sleep study. It's not an approval to treat snoring or mild, occasional events.</li>
<li><strong>"In adults with obesity."</strong> The indication is specifically for people whose OSA comes alongside obesity — which is the large subgroup of OSA where excess weight is a major driver. Weight loss reduces the fatty tissue around the airway that contributes to its collapse, which is the leading explanation for why a weight-loss drug helps OSA at all.</li>
</ul>

<p>It's also used <strong>together with a reduced-calorie diet and increased physical activity</strong>, like its weight-management indication — this is a treatment that works through weight loss, not a separate airway drug. And critically for later: the OSA indication belongs to <strong>Zepbound</strong>, not Mounjaro, even though they're the same molecule (tirzepatide). We'll come back to why that distinction matters for getting it covered.</p>
"""

P2 = r"""
<h2 id="the-data">The data: SURMOUNT-OSA</h2>

<p>The approval rests on <strong>SURMOUNT-OSA</strong>, published in the <em>New England Journal of Medicine</em> in 2024 (<a href="https://pubmed.ncbi.nlm.nih.gov/38912654/" target="_blank" rel="noopener">Malhotra et&nbsp;al.</a>). It was actually two trials run together in adults with moderate-to-severe OSA and obesity, split by whether they were using a PAP (CPAP-type) machine:</p>
<ul>
<li><strong>Study 1:</strong> people <em>not</em> using PAP therapy.</li>
<li><strong>Study 2:</strong> people who <em>were</em> using PAP therapy.</li>
</ul>

<p>The main measure was change in the <strong>apnea-hypopnea index (AHI)</strong> — the number of apneas (breathing stops) and hypopneas (shallow breaths) per hour of sleep — after 52 weeks. Here's what they found.</p>

<div class="prose-table">
<table>
<thead><tr><th>Measure (at 52 weeks)</th><th>Study 1 (no PAP)</th><th>Study 2 (on PAP)</th></tr></thead>
<tbody>
<tr><td><strong>AHI change, tirzepatide</strong></td><td>~−25 events/hour</td><td>~−29 events/hour</td></tr>
<tr><td><strong>AHI change, placebo</strong></td><td>~−5 events/hour</td><td>~−5 events/hour</td></tr>
<tr><td><strong>Relative AHI reduction</strong></td><td>~55%</td><td>~63%</td></tr>
<tr><td><strong>Achieved ≥50% AHI reduction</strong></td><td>~61% vs ~19% placebo</td><td>~72% vs ~23% placebo</td></tr>
</tbody>
</table>
</div>
<p class="src-note">SURMOUNT-OSA data from <a href="https://pubmed.ncbi.nlm.nih.gov/38912654/" target="_blank" rel="noopener">NEJM 2024</a> and the FDA approval. Exact figures vary by statistical method (estimand); these are rounded. AHI improvement was apparent by around week 20 (when the maximum dose was reached) and continued through week 52.</p>

<p>To put those numbers in human terms: an AHI drop of ~25–29 events an hour is large. Someone starting with severe apnea (say, 50 events an hour — a breathing disruption more than once a minute) cutting that by ~25–29 can move down a full severity category, sometimes two. Reported alongside the AHI improvements were reductions in things OSA drives — like blood pressure and markers of inflammation — consistent with the weight loss. And notably, <strong>a large share of participants improved enough to meet criteria suggesting they might no longer need OSA treatment</strong> (resolution or minimal-symptom remission by trial definitions) — roughly half in the reported analyses. That's not "cured forever," but it's a meaningful fraction reaching a much milder disease state.</p>

<div class="callout"><h3>The honest read</h3><p>These are genuinely strong results for a <em>drug</em> treating a condition that never had one. But two caveats keep it honest: the benefit comes <strong>through weight loss</strong> (so it depends on actually losing the weight and keeping it off), and "≥50% AHI reduction" or "resolution by trial criteria" is not the same as "you can safely stop your CPAP." That's a decision for a sleep physician with a repeat sleep study — not an assumption.</p></div>
"""

P3 = r"""
<h2 id="what-ahi-means">Why AHI — and OSA — actually matter</h2>

<p>It's worth understanding what these numbers represent, because OSA is easy to dismiss as "snoring" when it's a real cardiovascular and quality-of-life problem. <strong>AHI</strong> grades severity: roughly, 5–15 events/hour is mild, 15–30 is moderate, and 30+ is severe (<a href="https://medlineplus.gov/sleepapnea.html" target="_blank" rel="noopener">MedlinePlus overview of sleep apnea</a>). Each event is a stretch where your breathing stops or drops and your blood oxygen dips, often jolting you briefly out of deep sleep without you knowing.</p>

<p>Left untreated, moderate-to-severe OSA is linked to serious downstream problems: high blood pressure, heart disease and arrhythmias, stroke risk, type 2 diabetes, daytime sleepiness (with its driving and accident risks), and a generally lower quality of life from never getting restorative sleep. That's why cutting AHI by more than half isn't a cosmetic win — it's reducing the nightly physiological strain that drives those outcomes. It's also why the <strong>weight connection</strong> is so central: in people with obesity, excess soft tissue around the neck and airway makes collapse more likely, and reducing that tissue through weight loss directly attacks the mechanism. Tirzepatide isn't acting on the airway through some novel pathway — it's producing large weight loss, and the weight loss relieves the apnea.</p>

<h2 id="vs-cpap">Zepbound vs CPAP: replacement or partner?</h2>

<p>The natural question is whether this means you can throw away your CPAP. The honest answer is: <strong>not automatically, and not on your own.</strong> Here's the nuanced picture.</p>

<div class="prose-table">
<table>
<thead><tr><th>&nbsp;</th><th>CPAP (and similar devices)</th><th>Zepbound (tirzepatide)</th></tr></thead>
<tbody>
<tr><td><strong>How it works</strong></td><td>Splints the airway open with air pressure, every night</td><td>Reduces airway-collapsing tissue via weight loss</td></tr>
<tr><td><strong>Speed</strong></td><td>Works the first night you use it</td><td>Builds over months as weight comes off</td></tr>
<tr><td><strong>Main limitation</strong></td><td>Only works if you tolerate wearing it</td><td>Depends on achieving & maintaining weight loss; GI side effects</td></tr>
<tr><td><strong>Added benefits</strong></td><td>None beyond breathing</td><td>Weight loss and its metabolic benefits</td></tr>
</tbody>
</table>
</div>

<p>The two are genuinely complementary. SURMOUNT-OSA even studied tirzepatide <em>in people already on PAP</em> (Study 2) and still saw large additional AHI reductions — so it can help alongside a device, not only instead of one. For some people who reach a much milder disease state, a sleep physician may eventually re-evaluate whether they still need the device; for others, the drug plus continued device use is the right combination. The key principle: <strong>CPAP works immediately and reliably as long as you use it, while the drug works gradually and depends on sustained weight loss</strong> — so the sensible path is to treat your OSA now (don't abandon an effective device) and let your clinician reassess with a repeat sleep study as you lose weight. Stopping CPAP prematurely because you "feel better" is how people quietly slide back into untreated apnea.</p>
"""

P4 = r"""
<h2 id="coverage">The coverage angle most people miss</h2>

<p>Here's the practical insight that can matter more than any trial number if you're trying to actually get and afford tirzepatide. GLP-1 coverage is notoriously stingy for <em>weight loss</em> — many plans exclude anti-obesity drugs outright. But OSA is a <strong>distinct, recognized medical condition</strong>, and a prescription to treat <em>diagnosed moderate-to-severe OSA</em> is a different coverage question than one to treat obesity alone.</p>

<p>What this means in practice:</p>
<ul>
<li><strong>The OSA indication can open a door that weight loss doesn't.</strong> If you have a formal OSA diagnosis (from a sleep study), some plans that would deny Zepbound "for weight loss" may cover it for the approved sleep-apnea indication. It's not guaranteed — coverage still varies plan to plan and often needs prior authorization — but it's a genuinely different, and sometimes more successful, path to approval.</li>
<li><strong>It must be Zepbound, not Mounjaro.</strong> This is the key detail. Mounjaro and Zepbound are the same molecule (tirzepatide), but only <strong>Zepbound carries the OSA indication</strong>. For an OSA-based prescription and coverage claim, it has to be Zepbound — Mounjaro isn't labeled for it. (We explain the two-brand situation in <a href="/guides/mounjaro-vs-zepbound">Mounjaro vs Zepbound</a>.)</li>
<li><strong>Medicare is evolving here.</strong> Medicare has historically excluded drugs used for weight loss, but a drug approved for a distinct condition like OSA sits in different territory, and coverage policy is actively changing. Check the current rules at <a href="https://www.medicare.gov/" target="_blank" rel="noopener">Medicare.gov</a> rather than any static summary.</li>
</ul>

<p>So if you have obesity <em>and</em> sleep apnea, the OSA diagnosis isn't just a second health problem — it may be your best route to getting tirzepatide covered. Get the sleep study, get the diagnosis documented, and have your clinician pursue the OSA indication specifically. For the broader money picture and every route to lower cost, see our <a href="/guides/glp1-cost-2027">GLP-1 cost guide</a>.</p>

<h2 id="who-and-safety">Who it's for, and the safety basics</h2>

<p>The approval is for <strong>adults with moderate-to-severe OSA and obesity</strong> — which requires an actual OSA diagnosis via sleep study plus meeting the obesity criteria. It's not for mild OSA, not a substitute for evaluating undiagnosed symptoms, and like all of these drugs it's a prescription decision with a real medical history behind it.</p>

<p>The side-effect profile is the same as tirzepatide for weight loss, because it's the same drug: mostly <strong>gastrointestinal</strong> (nausea, diarrhea, constipation, vomiting), generally worst early and during dose increases, plus the class warnings and contraindications (including the boxed warning about thyroid C-cell tumors). Our <a href="/guides/glp1-side-effects">GLP-1 side-effects guide</a> covers management in depth. The one OSA-specific caution worth repeating: <strong>don't change or stop your existing sleep-apnea treatment on your own</strong> as you lose weight — that's a decision for your sleep physician, ideally with a repeat sleep study to confirm where your AHI actually lands.</p>

<p>If you have sleep apnea and obesity and want to pursue tirzepatide with a legitimate, supervised program — one that can coordinate the diagnosis, the prescription, and the follow-up properly — these are our current top-rated picks.</p>

<!--TOPPICKS:embody,eden-->
"""

PF = r"""
<h2 id="faq">Zepbound for sleep apnea: frequently asked questions</h2>

<h3>Is Zepbound FDA-approved for sleep apnea?</h3>
<p>Yes. In December 2024, Zepbound (tirzepatide) became the first medication FDA-approved to treat obstructive sleep apnea — specifically moderate-to-severe OSA in adults with obesity, alongside a reduced-calorie diet and more physical activity. It works by producing weight loss, which reduces the airway-collapsing tissue that drives OSA in people with obesity.</p>

<h3>How well does Zepbound work for sleep apnea?</h3>
<p>In the SURMOUNT-OSA trials, tirzepatide reduced the apnea-hypopnea index (AHI) by roughly 25–29 fewer events per hour — about a 50–63% reduction — versus about 5 on placebo, at 52 weeks. Around 61–72% of participants achieved at least a 50% AHI reduction, and roughly half improved enough to meet criteria suggesting they might no longer need OSA treatment. These are strong results for a drug treating a condition that previously had none.</p>

<h3>Can Zepbound replace my CPAP machine?</h3>
<p>Not automatically, and not on your own. CPAP works immediately every night you use it; Zepbound works gradually as you lose weight. Some people who reach a much milder disease state may, with a sleep physician and a repeat sleep study, be reassessed for whether they still need the device — but stopping CPAP prematurely is dangerous. The trials even showed tirzepatide helps people already using PAP, so the two can work together.</p>

<h3>Can I use Mounjaro instead of Zepbound for sleep apnea?</h3>
<p>They're the same molecule (tirzepatide), but only Zepbound carries the FDA approval for OSA. For an OSA-based prescription — and especially for insurance coverage on that basis — it needs to be Zepbound, since Mounjaro isn't labeled for sleep apnea. Mounjaro is the diabetes brand.</p>

<h3>Will insurance cover Zepbound for sleep apnea?</h3>
<p>It's often a different — and sometimes more successful — coverage question than "Zepbound for weight loss," because OSA is a distinct diagnosed medical condition. Some plans that exclude anti-obesity drugs may cover Zepbound for diagnosed moderate-to-severe OSA, usually with prior authorization. It's not guaranteed and varies by plan, so verify with your insurer; a documented sleep-study diagnosis is key. Medicare policy in this area is evolving — check Medicare.gov.</p>

<h3>Do I need a sleep study to get Zepbound for OSA?</h3>
<p>Effectively yes — the approval is for diagnosed moderate-to-severe OSA, and a sleep study is how OSA is diagnosed and graded. You'll generally need that documented diagnosis both for an appropriate prescription and for any OSA-based insurance claim. If you suspect you have sleep apnea but haven't been tested, getting evaluated is the first step.</p>

<h3>What are the side effects of Zepbound for sleep apnea?</h3>
<p>The same as tirzepatide for weight loss, since it's the same drug: mostly gastrointestinal (nausea, diarrhea, constipation, vomiting), worst early and during dose increases, plus the class warnings and contraindications including a boxed warning about thyroid C-cell tumors. Discuss your full history with a prescriber, and don't alter your existing OSA treatment without your sleep physician.</p>

<div class="callout"><h3>The bottom line</h3><p>Zepbound is the first real <em>drug</em> for obstructive sleep apnea — and the SURMOUNT-OSA data backs it up, with AHI cut by roughly 50–63% and about half of participants reaching a much milder disease state. It works through weight loss, so it depends on losing and keeping off the weight, and it's a partner to CPAP, not an automatic replacement — any change to your device is a sleep-physician decision with a repeat sleep study. The underrated angle: if you have OSA <em>and</em> obesity, the sleep-apnea diagnosis may be your best route to getting tirzepatide <strong>covered</strong> — and it has to be Zepbound, not Mounjaro.</p></div>

<p class="muted"><em>This article is general information, not medical advice, and not a substitute for a sleep physician or your care team. Obstructive sleep apnea requires proper diagnosis and management; never start, stop, or change OSA treatment on your own. Trial figures and coverage policy described here are a 2026 snapshot and change — verify with the FDA, your insurer, and your clinician.</em></p>
"""

# Assembly (must stay last).
ZEPBOUND_OSA_BODY = (P1 + P2 + P3 + P4 + PF)
