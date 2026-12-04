#!/usr/bin/env python3
"""Builds the Nexora marketing site: one shell, eight pages, no framework."""
import os, pathlib, re, hashlib

BASE = "/nexora"                        # the site lives at novi-q.com/nexora
OUT = pathlib.Path(__file__).resolve().parent.parent / "site" / BASE.strip("/")
EMAIL = "info@nibarc.com"               # Nibarc, the company behind Nexora
DOMAIN = "nibarc.com"                   # Plausible data-domain

NAV = [("/brief/", "Brief"), ("/forge/", "Forge"), ("/manage/", "Manage"),
       ("/how-it-works/", "How it works"), ("/deliverables/", "Deliverables")]

def shell(title, desc, body, path):
    nav = "".join(f'<a href="{h}">{t}</a>' for h, t in NAV)
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<meta name="description" content="{desc}">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{desc}">
<meta property="og:type" content="website">
<meta property="og:image" content="/assets/img/og.png">
<meta name="theme-color" content="#8A1C3B">
<link rel="icon" href="/favicon.svg" type="image/svg+xml">
<link rel="icon" href="/favicon-32.png" sizes="32x32" type="image/png">
<link rel="apple-touch-icon" href="/apple-touch-icon.png">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Baloo+2:wght@700&family=Fraunces:ital,opsz,wght@0,9..144,400;0,9..144,500;0,9..144,600;0,9..144,700;1,9..144,400;1,9..144,500&family=Manrope:wght@400;500;600;700;800&family=JetBrains+Mono:wght@400;500&display=swap" rel="stylesheet">
<link rel="stylesheet" href="/assets/css/site.css">
<script defer data-domain="{DOMAIN}" src="https://plausible.io/js/script.js"></script>
</head>
<body>
<div class="parent-bar">
  <div class="wrap">
    <a class="pb-home" href="//ROOT" aria-label="Nibarc home">
      <svg viewBox="0 0 100 100" aria-hidden="true"><path d="M19 88 V47 A31 31 0 0 1 81 47 V88" fill="none" stroke="#FFFFFF" stroke-width="13" stroke-linecap="round"/><path d="M40 88 V54 A12 12 0 0 1 64 54 V59" fill="none" stroke="#7D92FF" stroke-width="10" stroke-linecap="round"/><circle cx="64" cy="74" r="6.5" fill="#FFFFFF"/></svg>
      <b>nibarc</b>
    </a>
    <span class="pb-note">Nexora is a product of <a href="//ROOT">Nibarc</a> &mdash; SAP-native strategy, transformation and agents.</span>
  </div>
</div>
<header class="site-header">
  <div class="wrap">
    <a class="brand" href="/" aria-label="Nexora home"><img src="/assets/brand/logo.svg" alt="Nexora" width="448" height="102"></a>
    <button class="nav-toggle" aria-expanded="false" aria-controls="nav">Menu</button>
    <nav class="nav" id="nav">{nav}<a class="cta" href="/contact/">Bring a recording</a></nav>
  </div>
</header>
<main>
{body}
</main>
<footer class="site-footer">
  <div class="wrap">
    <div class="foot-brand"><img src="/assets/brand/logo-tagline.svg" alt="Nexora — own the program record" width="562" height="152">
      <p class="byline">A <a href="//ROOT">Nibarc</a> product &mdash; SAP-native strategy, transformation and agents.</p></div>
    <nav>
      <a href="/brief/">Brief</a><a href="/forge/">Forge</a><a href="/manage/">Manage</a><a href="/how-it-works/">How it works</a>
      <a href="/deliverables/">Deliverables</a><a href="/contact/">Contact</a><a href="/privacy/">Privacy</a>
      <a href="mailto:{EMAIL}">{EMAIL}</a>
    </nav>
  </div>
</footer>
<script src="/assets/js/site.js"></script>
</body>
</html>
"""

def rebase(html):
    """Rewrite every root-absolute href/src onto BASE, so the site works under a subpath."""
    if not BASE:
        return html
    return re.sub(r'(href|src)="/(?!/)', r'\1="' + BASE + '/', html)

FP = re.compile(r"\.[0-9a-f]{8}$")

def _plain(p):
    """Strip a previous build's fingerprint so rebuilds are idempotent."""
    stem = p.stem
    return p.with_name(FP.sub("", stem) + p.suffix) if FP.search(stem) else p

def fingerprint():
    """Rename every asset to name.<hash>.ext and rewrite the references.

    The assets are served with a one-year immutable cache, which is only safe
    when a changed file also changes its URL. Without this, a browser holds the
    old stylesheet and the page renders unstyled.
    """
    assets = sorted(p for p in (OUT / "assets").rglob("*") if p.is_file())
    mapping = {}
    for p in assets:
        plain = _plain(p)
        if plain != p:
            p.rename(plain)
            p = plain
        h = hashlib.sha256(p.read_bytes()).hexdigest()[:8]
        new = p.with_name(f"{p.stem}.{h}{p.suffix}")
        p.rename(new)
        ref = lambda q: "/" + str(q.relative_to(OUT.parent)).replace(os.sep, "/")
        mapping[ref(p)] = ref(new)
    for h in OUT.rglob("*.html"):
        s = h.read_text()
        for old, new in mapping.items():
            s = s.replace(old, new)
        h.write_text(s)
    return len(mapping)

def page(path, title, desc, body):
    p = OUT / path.strip("/") / "index.html" if path != "/" else OUT / "index.html"
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(rebase(shell(title, desc, body, path)).replace('href="//ROOT"', 'href="/"'))
    print("wrote", p.relative_to(OUT.parent))


AIDEN = """
<div class="aiden" id="aiden-panel" aria-label="Aiden, reading the program record">
  <div class="aiden-head">
    <div class="aiden-av">A</div>
    <div><div class="name">Aiden</div><div class="sub">Reads the record · never writes</div></div>
    <div class="aiden-scope"><span class="on">Record</span><span>As-Is</span></div>
  </div>
  <div class="aiden-body">
    <div class="aiden-q">Why did we defer service credits?</div>
    <span class="aiden-chip">• Walking the decision graph</span>
    <div class="aiden-a">
      <p>Service credits were <strong>deferred to the parent landscape</strong>. The process owner ruled it in session 3 and recorded the two options rejected: building them locally, or dropping them.</p>
      <p>Twelve artifacts rest on that ruling — the revenue-recognition design, two test families and the finance change-impact notes. None is on superseded ground.</p>
      <div class="aiden-cites"><span>DC-04</span><span>S-03 · 15:47</span><span>EV-212</span><span>BP-2.4</span></div>
    </div>
  </div>
  <div class="aiden-compose">Ask the record…<b aria-hidden="true"></b></div>
  <div class="aiden-foot"><span>AI-generated. Verify figures before acting.</span><span class="mono">1 / 200 today · $0.013</span></div>
</div>
"""

how = """
<section class="page-head">
  <div class="wrap">
    <h1>Nothing becomes memory until a person says so.</h1>
    <p class="lede">The record under the Brief, Forge and Manage: its layers, the pipeline, the four human gates and the controls. This is what Nexora does, how it is enforced, and what it refuses.</p>
  </div>
</section>

<section class="section tight on-ink">
  <div class="wrap grid grid-5-7" style="align-items:start">
    <div class="stack">
      <h2>Three layers. One source of truth.</h2>
      <p class="lede">An append-only event log is the authority. A property graph is projected from it for reasoning. A vector index finds candidates by meaning, and is never the authority.</p>
      <div class="claims" style="grid-template-columns:1fr;gap:16px">
        <div><h4>Event log</h4><p>Facts are never updated; a new event supersedes. The source of truth.</p></div>
        <div><h4>Property graph</h4><p>Typed nodes and edges the product reasons over, projected from the log.</p></div>
        <div><h4>Vector index</h4><p>pgvector. Finds candidates by meaning. Never the authority.</p></div>
      </div>
    </div>
    <table class="plain">
      <thead><tr><th>The question</th><th>Pattern</th><th>Layer</th></tr></thead>
      <tbody>
        <tr><td>Why does billing work this way?</td><td>Lookup</td><td>Graph</td></tr>
        <tr><td>If I change this requirement, what breaks?</td><td>Traversal</td><td>Graph</td></tr>
        <tr><td>What did anyone say about intercompany?</td><td>Similarity</td><td>Vectors, then graph</td></tr>
        <tr><td>Which deliverables lack approval evidence?</td><td>Query</td><td>Graph</td></tr>
        <tr><td>What did we believe in March that is no longer true?</td><td>Temporal</td><td>Event log</td></tr>
      </tbody>
    </table>
  </div>
</section>

<section class="section on-ink">
  <div class="wrap">
    <div class="section-head"><h2>From a workshop to a signed blueprint.</h2></div>
    <ol class="steps">
      <li><h4>Ingest</h4><p>Parse, hash and chunk each session; flag capture gaps. Idempotent and resumable. A shared room microphone is flagged, never credited as a speaker.</p></li>
      <li><h4>Extract</h4><p>One requirement per node, never compound, each cited to its evidence. Scored against hand-written expert cases; on a weak score it stops.</p></li>
      <li><h4>Detect and fit</h4><p>Contradictions across sessions by exhaustive review, not similarity search. Themes checked against a pinned Best Practices baseline.</p></li>
      <li class="gate"><h4>Adjudicate</h4><p>A ruling pack goes to the owner: both positions, the evidence, a labelled root-cause hypothesis, candidate rulings. The ruling binds.</p></li>
      <li><h4>Graph</h4><p>Confirmed facts and rulings become nodes and edges in the property graph, so Aiden can walk them and the impact of any change can be traced.</p></li>
      <li class="gate"><h4>Blueprint</h4><p>Assembled from fits and rulings; signed, then immutable. The signed version stays retrievable byte for byte, for as long as the system runs.</p></li>
      <li class="gate"><h4>Regenerate</h4><p>Scoped rebuilds: tests, change impact, BPMN, training. Only what the ruling touches; a person reviews the diff and commits.</p></li>
      <li><h4>Controls</h4><p>Citation check, format steward, test evaluator, value manifest. Each one refuses rather than guesses, and says in plain words why it refused.</p></li>
    </ol>
  </div>
</section>

<section class="section on-ink">
  <div class="wrap">
    <div class="section-head">
      <h2>No agent approves its own work.</h2>
      <p class="lede">Eighteen agents, three roles &mdash; author, reviewer, approver &mdash; and the roles never collapse into one.</p>
    </div>
    <div class="claims c3">
      <div><h4>One door into memory</h4><p>The Gatekeeper checks six conditions &mdash; in the application, and again in the database.</p></div>
      <div><h4>Signed means signed</h4><p>Change is a new version; v1.0 stays readable forever.</p></div>
      <div><h4>Different models where it matters</h4><p>The reviewer runs on a different model than the author.</p></div>
    </div>
  </div>
</section>

<section class="section">
  <div class="wrap">
    <div class="section-head"><span class="kicker">Aiden</span><h2>It read everything. It writes nothing.</h2></div>
    <div class="aiden">
      <div class="badge">&sect;</div>
      <div>
        <div class="q">&ldquo;Who said rebates settle monthly?&rdquo;</div>
        <div class="a">K.&nbsp;S., Order-to-Cash lead &mdash; Session 7, 41:22. Ruled binding by R.M. the same week. The answer carries the recording, the ruling and the second.</div>
        <div class="cites"><span>Session 7 &middot; 41:22</span><span>Ruling C-05</span></div>
        <div class="tag">Every answer cites. Open the citation before you act on it.</div>
      </div>
    </div>
  </div>
</section>

<section class="section on-seal">
  <div class="wrap">
    <h2>Nothing asserted that cannot be cited.</h2>
    <div class="claims" style="margin-top:40px;color:#fff">
      <div style="border-top-color:rgba(255,255,255,.2)"><h4>Citation check</h4><p style="color:rgba(255,255,255,.8)">Confirms the cited passage actually supports the claim before it is promoted.</p></div>
      <div style="border-top-color:rgba(255,255,255,.2)"><h4>Format steward</h4><p style="color:rgba(255,255,255,.8)">Restyles form only, with meaning guarded. Client-facing output needs a person.</p></div>
      <div style="border-top-color:rgba(255,255,255,.2)"><h4>Test evaluator</h4><p style="color:rgba(255,255,255,.8)">Turns results into coverage-weighted maturity and flags anomalies for sign-off.</p></div>
      <div style="border-top-color:rgba(255,255,255,.2)"><h4>Value manifest</h4><p style="color:rgba(255,255,255,.8)">Each value claim is measured from the record or attributed to who said it. Unbacked claims are refused; AI spend is reported against value.</p></div>
    </div>
  </div>
</section>
"""


deliverables = """
<section class="page-head">
  <div class="wrap">
    <h1>Deliverables that write themselves.</h1>
    <p class="lede">Nobody on this program types a deliverable into a template at midnight. The pack is generated from the record, cited to the second — and when a ruling lands, everything downstream of it rebuilds. You don't update documents. You rule, and the documents follow.</p>
  </div>
</section>

<section class="section on-ink">
  <div class="wrap">
    <div class="section-head">
      <h2>One sentence, traced all the way down.</h2>
      <p class="lede">Every line in every document carries this lineage. Pick any number in the readout and walk it back to the person who said it.</p>
    </div>
    <ol class="steps six">
      <li><h4>The word</h4><p><em>"Every order over the limit waits for finance."</em> Said in session S-09, at 00:12:48.</p></li>
      <li><h4>The requirement</h4><p>It becomes R-0931, cited to that second. Nobody retyped it, so nobody mistyped it.</p></li>
      <li><h4>The conflict</h4><p>S-04 had said the opposite. C-14 opens on its own, both rooms quoted.</p></li>
      <li><h4>The ruling</h4><p>The order-to-cash owner rules: enforce the limit. Named, dated, round three.</p></li>
      <li><h4>The documents</h4><p>Delta design §4.2, test TC-0412 and the change-impact note rewrite themselves overnight.</p></li>
      <li><h4>The proof</h4><p>Forge builds ZR_CREDITHOLD from §4.2 and files the 18-of-18 test evidence next to it.</p></li>
    </ol>
    <p class="lede" style="margin-top:44px;text-align:center;max-width:none"><strong style="color:var(--on-ink)">Nobody updated a document anywhere in that chain. One ruling — the pack did the rest.</strong></p>
  </div>
</section>

<section class="section">
  <div class="wrap">
    <div class="section-head">
      <h2>You don't fill these in. You receive them.</h2>
      <p class="lede">Six of the documents Nexora writes itself — generated into your house templates, every number derived from the record at build time, rebuilt after every ruling.</p>
    </div>
    <div class="grid grid-3">
      <div class="face"><span class="face-k">Every Monday</span><h3>Explore Readout</h3><p>The steering deck that is never stale: what was ruled this week, what each ruling unblocked, what the program costs now.</p><p class="dsample">72 themes mapped · 7 conflicts open · gate in 72 days</p></div>
      <div class="face"><span class="face-k">From the room</span><h3>Requirements Register</h3><p>4,209 requirements and not one of them typed. Each is a sentence someone said, carrying the second they said it.</p><p class="dsample">R-0931 · S-09 · 00:12:48</p></div>
      <div class="face"><span class="face-k">Ruled, not parked</span><h3>Conflict Register &amp; Decision Log</h3><p>The disagreements the rooms didn't know they had — both positions quoted, each ruled with a name against it.</p><p class="dsample">C-14 · ruled · round 3 · decider: O2C owner</p></div>
      <div class="face"><span class="face-k">Designed from deltas</span><h3>Delta Design Documents</h3><p>Every gap against standard, designed — and every section points back at the requirements that forced it.</p><p class="dsample">§4.2 ← R-0931, R-0612</p></div>
      <div class="face"><span class="face-k">Felt by people</span><h3>Change Impact Analysis</h3><p>Who feels each change, how hard, and the training it demands. It moves the moment scope does.</p><p class="dsample">O2C · 3 roles · 2 courses · 1 SOP</p></div>
      <div class="face"><span class="face-k">Born with the rule</span><h3>Test Scripts</h3><p>Written with the requirement, not after the build. A rule that forbids something gets a test that tries it.</p><p class="dsample">TC-0412 · negative · blocks release</p></div>
    </div>
  </div>
</section>

<section class="section tight">
  <div class="wrap">
    <div class="section-head">
      <h2>And everything else Activate expects.</h2>
      <p class="lede">Eighty deliverables across the six phases. The §-marked ones Nexora generates; the rest it tracks to the same gates, with evidence attached — so the manifest is one view, not three spreadsheets.</p>
    </div>
    <div class="msum">
      <div class="msrow"><span class="n">01</span><span class="nm">Discover</span><span class="ds">Build the case — value, strategy, transition path</span><span class="ct">8 deliverables</span><span class="nx">&nbsp;</span></div>
      <div class="msrow"><span class="n">02</span><span class="nm">Prepare</span><span class="ds">Set up the project — plans, governance, team, systems</span><span class="ct">19 deliverables</span><span class="nx">1 §</span></div>
      <div class="msrow"><span class="n">03</span><span class="nm">Explore</span><span class="ds">Fit-to-Standard — validate processes, capture deltas</span><span class="ct">19 deliverables</span><span class="nx">5 §</span></div>
      <div class="msrow"><span class="n">04</span><span class="nm">Realize</span><span class="ds">Build &amp; test — configure, develop, migrate, test</span><span class="ct">19 deliverables</span><span class="nx">1 §</span></div>
      <div class="msrow"><span class="n">05</span><span class="nm">Deploy</span><span class="ds">Go live — cutover, go/no-go, hypercare</span><span class="ct">9 deliverables</span><span class="nx">&nbsp;</span></div>
      <div class="msrow"><span class="n">06</span><span class="nm">Run</span><span class="ds">Operate &amp; improve — operations, upgrades, adoption</span><span class="ct">6 deliverables</span><span class="nx">&nbsp;</span></div>
    </div>
  </div>
</section>

<section class="section">
  <div class="wrap">
    <div class="section-head">
      <h2>Your templates, not ours.</h2>
      <p class="lede">Every deliverable is generated into your own house template. The library is company-wide and organised by SAP Activate phase — replace any template and the next build uses it, so what Nexora produces arrives already looking like your firm's work rather than something that has to be reformatted.</p>
    </div>
    <div class="frame"><img src="/assets/img/templates.webp" alt="The template library: 48 templates organised by Activate phase, each with its format and an option to replace it" width="1280" height="630" loading="lazy"></div>
  </div>
</section>

<section class="section">
  <div class="wrap">
    <div class="section-head"><span class="kicker">Aiden</span><h2>Ask what waits on a ruling.</h2></div>
    <div class="aiden">
      <div class="badge">&sect;</div>
      <div>
        <div class="q">&ldquo;Which deliverables wait on C-05?&rdquo;</div>
        <div class="a">Twelve &mdash; the billing specification, two test packs, the change-impact analysis and eight more. Rule it, and they regenerate from the record overnight.</div>
        <div class="cites"><span>Ruling C-05</span><span>12 deliverables</span><span>Auto-regenerated</span></div>
        <div class="tag">Aiden reads the record. It never writes to it.</div>
      </div>
    </div>
  </div>
</section>

<section class="section">
  <div class="wrap">
    <div class="section-head"><h2>Every ruling narrows the estimate. You watch it move.</h2></div>
    <div class="est">
      <svg viewBox="0 0 720 300" role="img" aria-label="Estimate in person-days falling across four ruling rounds, with the uncertainty range narrowing">
        <g font-family="JetBrains Mono, monospace" font-size="12" fill="#6B7280">
          <text x="60" y="290" text-anchor="middle">Baseline</text><text x="210" y="290" text-anchor="middle">Round 1</text><text x="360" y="290" text-anchor="middle">Round 2</text><text x="510" y="290" text-anchor="middle">Round 3</text><text x="660" y="290" text-anchor="middle">Round 4</text>
        </g>
        <g stroke="#E5E7EB"><line x1="20" y1="60" x2="700" y2="60"/><line x1="20" y1="150" x2="700" y2="150"/><line x1="20" y1="240" x2="700" y2="240"/></g>
        <g fill="#E7C8D1"><rect x="44" y="30" width="32" height="130" rx="10"/><rect x="194" y="128" width="32" height="56" rx="10"/><rect x="344" y="134" width="32" height="50" rx="10"/><rect x="494" y="186" width="32" height="40" rx="10"/></g>
        <rect x="644" y="228" width="32" height="22" rx="8" fill="#8A1C3B"/>
        <polyline points="60,95 210,156 360,159 510,206 660,239" fill="none" stroke="#0F172A" stroke-width="2"/>
        <g fill="#0F172A"><circle cx="60" cy="95" r="5"/><circle cx="210" cy="156" r="5"/><circle cx="360" cy="159" r="5"/><circle cx="510" cy="206" r="5"/><circle cx="660" cy="239" r="5"/></g>
        <g font-family="Fraunces, serif" font-size="16" fill="#0F172A" text-anchor="middle"><text x="60" y="20">8,525</text><text x="210" y="118">8,217</text><text x="360" y="124">8,206</text><text x="510" y="176">8,093</text><text x="660" y="218" fill="#8A1C3B">7,991</text></g>
      </svg>
      <div class="figures">
        <div><div class="fig">−534</div><p>person-days, as rulings replaced assumptions</p></div>
        <div><div class="fig">±3.4% → ±0.6%</div><p>uncertainty range, as open items closed</p></div>
        <div><div class="fig">68 → 0</div><p>contradictions open, by the board review</p></div>
      </div>
    </div>
  </div>
</section>
"""


contact = f"""
<section class="page-head">
  <div class="wrap">
    <h1>Bring one workshop recording.</h1>
    <p class="lede">We'll show you the record Nexora makes from it, every line cited, on your own data. No slides about what it could do — the thing itself, built from one session you already have.</p>
    <div class="btn-row" style="margin-top:36px"><a class="btn btn-seal" href="mailto:{EMAIL}?subject=One%20workshop%20recording">Email {EMAIL}</a></div>
  </div>
</section>
<section class="section tight">
  <div class="wrap grid grid-3">
    <div class="rule-ink" style="padding-top:20px"><h3>What to bring</h3><p class="muted" style="margin-top:10px">One recording or transcript of a discovery workshop, and whatever documents were in the room.</p></div>
    <div class="rule-ink" style="padding-top:20px"><h3>What you get back</h3><p class="muted" style="margin-top:10px">A cited requirements register, the contradictions inside your own session, and a ruling pack for the first critical one.</p></div>
    <div class="rule-ink" style="padding-top:20px"><h3>How Nexora is delivered</h3><p class="muted" style="margin-top:10px">As a service per engagement, inside your four walls, with Aiden staying on after go-live. Your recordings stay in your Drive.</p></div>
  </div>
</section>
"""


privacy = f"""
<section class="page-head"><div class="wrap"><h1>Privacy.</h1><p class="lede">What this website collects, and what it does not.</p></div></section>
<section class="section tight"><div class="wrap legal">
  <p>This site is a description of Nexora. It does not require an account, set tracking cookies, or collect personal data through forms.</p>
  <h2>Analytics</h2>
  <p>We measure visits with Plausible Analytics, a privacy-focused service that uses no cookies and collects no personal data. Page views are aggregated; your IP address is not stored. There is nothing to opt out of because nothing identifies you.</p>
  <h2>Email</h2>
  <p>If you write to us at <a href="mailto:{EMAIL}">{EMAIL}</a>, we keep your message to reply to it. We do not add you to a mailing list and we do not share your address.</p>
  <h2>Workshop recordings you bring</h2>
  <p>Anything you share for a demonstration is processed inside an environment set up for you, is not used to train models, is not mixed with any other customer's material, and is deleted when you ask.</p>
  <h2>Fonts</h2>
  <p>Typefaces are loaded from Google Fonts, which may log the request. No other third-party scripts run on this site.</p>
  <h2>Changes</h2>
  <p>If any of the above changes, this page changes first.</p>
</div></section>
"""


# ------------------------------------------------------------------ HOME
# One record. Three faces (Brief · Forge · Manage). Three journeys (greenfield · acquisition · upgrade).
HOME = """
<section class="hero hero-q">
  <div class="wrap">
    <span class="kicker">The one-minute test</span>
    <h1>Can your program answer this <span style="white-space:nowrap">in a minute?</span></h1>
    <div class="qcycle" aria-label="Questions a running SAP program should be able to answer">
      <div class="qc"><span>lookup</span><q>Why does billing work this way?</q></div>
      <div class="qc"><span>from code</span><q>What does ZORD_HOLD actually do today?</q></div>
      <div class="qc"><span>memory</span><q>What rule is hiding in that 2009 user exit?</q></div>
      <div class="qc"><span>impact</span><q>If I change this requirement, what code breaks?</q></div>
      <div class="qc"><span>as-of</span><q>What did we believe in March that is no longer true?</q></div>
    </div>
    <p class="lede"><strong class="can">Nexora can.</strong> It listens to your workshops, reads your code and runs your program from one record — so every answer arrives with the session, the line and the second it came from.</p>
    <div class="btn-row">
      <a class="btn btn-seal" href="/contact/">Bring one workshop recording</a>
      <a class="btn btn-ghost" href="/how-it-works/">See how it works</a>
    </div>
  </div>
  <div class="wrap" style="margin-top:clamp(64px,8vw,112px)">
    <div class="section-head">
      <h2>One record of your SAP program.</h2>
      <p class="lede">Read from the room, read from the system, kept for life. Agents produce; humans approve.</p>
    </div>
    <div class="spine" aria-label="The three faces of the Nexora record">
      <a class="face" href="/brief/">
        <span class="face-k">Reads the room</span>
        <h3>The Brief</h3>
        <p>Workshops in. Cited requirements, ruled contradictions, a signed blueprint out.</p>
      </a>
      <div class="spine-core">
        <img src="/assets/brand/logo-reversed.svg" alt="" width="180" height="41">
        <div class="core-h">The record</div>
        <p>Append-only. Every object typed, cited, confirmed by a named person. Nothing crosses customers.</p>
      </div>
      <a class="face" href="/forge/">
        <span class="face-k">Reads the system</span>
        <h3>Forge</h3>
        <p>Reads your landscape, decides every object&rsquo;s fate with you, writes the code, proves it with SAP&rsquo;s own checks.</p>
      </a>
      <a class="face face-wide" href="/manage/">
        <span class="face-k">Runs the program</span>
        <h3>Manage</h3>
        <p>The plan, the gates, the work and who answers for each area &mdash; read straight from the record.</p>
      </a>
    </div>
    <div class="frame bleed"><img src="/assets/img/brief-live.webp" alt="The Brief, live: the program's front page leading with the one ruling that matters today" width="1280" height="623" loading="eager" fetchpriority="high"></div>
  </div>
</section>

<section class="section">
  <div class="wrap">
    <div class="section-head"><span class="kicker">Aiden</span><h2>Ask Aiden. It read everything.</h2></div>
    <div class="aiden">
      <div class="badge">&sect;</div>
      <div>
        <div class="q">&ldquo;What breaks if we re-rule C-05?&rdquo;</div>
        <div class="a">Twelve artifacts derive from C-05 &mdash; the billing specification, two test packs and the Explore gate among them. Each is listed, with the session and the second it rests on.</div>
        <div class="cites"><span>Decision C-05</span><span>Session 7 &middot; 41:22</span><span>12 artifacts</span></div>
        <div class="tag">Aiden reads the record. It never writes to it.</div>
      </div>
    </div>
  </div>
</section>

<section class="section on-seal">
  <div class="wrap">
    <div class="section-head">
      <h2>Running live today.</h2>
      <p class="lede">Three S/4HANA programs. Every figure from the delivered record.</p>
    </div>
    <div class="claims c3">
      <div><h4>Nine days</h4><p>Consumer-brands acquisition: first recording to a board-ready verdict.</p></div>
      <div><h4>Every ruling, a narrower estimate</h4><p>Industrial manufacturer: the program re-planned from its own requirements.</p></div>
      <div><h4>Undocumented &rarr; clean core</h4><p>Food producer: twenty years of custom code became business facts, then code &mdash; traceable line by line.</p></div>
    </div>
  </div>
</section>

<section class="section on-ink">
  <div class="wrap">
    <div class="section-head">
      <h2>Agents produce. People approve.</h2>
      <p class="lede">That is the whole model.</p>
    </div>
    <div class="claims c3">
      <div><h4>No agent approves its own work</h4><p>Author, reviewer and approver are always different.</p></div>
      <div><h4>Four human gates, only four</h4><p>Everything else is machine work, surfaced for a person.</p></div>
      <div><h4>Sovereign by design</h4><p>Your walls, your Drive, your models. The memory exports as open JSONL.</p></div>
    </div>
  </div>
</section>

<section class="section">
  <div class="wrap" style="text-align:center">
    <h2>Start with one recording.</h2>
    <p class="lede" style="margin:16px auto 0;max-width:62ch">We&rsquo;ll return the record Nexora makes from it.</p>
    <div class="btn-row" style="justify-content:center;margin-top:28px"><a class="btn btn-seal" href="/contact/">Bring one workshop recording</a><a class="btn btn-ghost" href="/forge/">See Forge</a></div>
  </div>
</section>
"""

# ------------------------------------------------------------------ BRIEF
BRIEF = """
<section class="page-head">
  <div class="wrap">
    <span class="kicker">The Brief</span>
    <h1>Every word heard. Every decision kept.</h1>
    <p class="lede">Workshops in. A signed, cited blueprint out.</p>
  </div>
</section>

<section class="section tight">
  <div class="wrap">
    <div class="frame"><img src="/assets/img/brief-live.webp" alt="The Brief: the program's front page, leading with the one ruling that matters today" width="1280" height="623" loading="eager" fetchpriority="high"></div>
    <div class="frame-cap"><span>The first ruling of the day, with the words behind it and the timestamp.</span><span>81 rulings waiting &middot; 4,209 requirements captured</span></div>
  </div>
</section>

<section class="section on-ink">
  <div class="wrap">
    <div class="section-head"><h2>Listen. Rule. Sign.</h2></div>
    <ol class="steps">
      <li><h4>Listen</h4><p>Recordings in, from your own Drive. Every requirement cited to the second.</p></li>
      <li class="gate"><h4>Rule</h4><p>Contradictions found across rooms; a named expert decides, and the ruling binds.</p></li>
      <li class="gate"><h4>Sign</h4><p>A blueprint assembled from rulings. Immutable once signed. Everything downstream derives from it.</p></li>
    </ol>
  </div>
</section>

<section class="section">
  <div class="wrap grid grid-5-7" style="align-items:center">
    <div class="stack">
      <h2>One page each morning: what needs you.</h2>
      <p class="lede">Ranked by what each ruling unblocks &mdash; not by when it arrived.</p>
    </div>
    <div class="frame"><img src="/assets/img/brief-demo.webp" alt="The Brief on the demo record: a revenue-recognition ruling holding twelve artifacts" width="1280" height="800" loading="lazy"></div>
  </div>
</section>

<section class="section">
  <div class="wrap">
    <div class="section-head"><span class="kicker">Aiden</span><h2>The one who remembers who said it.</h2></div>
    <div class="aiden">
      <div class="badge">&sect;</div>
      <div>
        <div class="q">&ldquo;Where did requirement R-213 come from?&rdquo;</div>
        <div class="a">Session 7, 41:22 &mdash; <em>&ldquo;rebates settle monthly, not quarterly.&rdquo;</em> Extracted that day, ruled by R.M., cited in blueprint &sect;3. The recording is one click away.</div>
        <div class="cites"><span>Session 7 &middot; 41:22</span><span>Ruling C-05</span><span>Blueprint &sect;3</span></div>
        <div class="tag">Aiden reads the record. It never writes to it.</div>
      </div>
    </div>
  </div>
</section>

<section class="section on-seal">
  <div class="wrap grid grid-7-5">
    <div>
      <h2>The Brief hands Forge its specifications, and Manage its gates.</h2>
      <p class="lede" style="margin-top:16px">A signed section becomes the specification Forge builds from; an open critical conflict keeps a Manage gate shut.</p>
    </div>
    <div class="btn-row" style="justify-content:flex-end;gap:12px"><a class="btn btn-ghost" style="border-color:rgba(255,255,255,.4);color:#fff" href="/forge/">Forge</a><a class="btn btn-ghost" style="border-color:rgba(255,255,255,.4);color:#fff" href="/manage/">Manage</a></div>
  </div>
</section>
"""

# ------------------------------------------------------------------ FORGE
FORGE = """
<section class="page-head">
  <div class="wrap">
    <span class="kicker">Forge</span>
    <h1>Forge rewrites the ABAP you have, and writes what you never had.</h1>
    <p class="lede">Five moves. SAP&rsquo;s own checks. A person&rsquo;s name on every decision.</p>
  </div>
</section>

<section class="section tight">
  <div class="wrap">
    <ol class="stages five" aria-label="The five moves of Forge">
      <li><a href="#know"><span class="sk">01</span><h3>Know</h3><p>What you actually run.</p></a></li>
      <li><a href="#decide"><span class="sk">02</span><h3>Decide</h3><p>Every object. Your name.</p></a></li>
      <li><a href="#build"><span class="sk">03</span><h3>Build</h3><p>Spec first. Then code.</p></a></li>
      <li><a href="#prove"><span class="sk">04</span><h3>Prove</h3><p>On SAP. In green.</p></a></li>
      <li><a href="#create"><span class="sk">05</span><h3>Create</h3><p>From a typed sentence.</p></a></li>
    </ol>
  </div>
</section>

<section class="section" id="know">
  <div class="wrap">
    <div class="section-head">
      <span class="kicker">01 &middot; Know</span>
      <h2>Know what you actually run.</h2>
      <p class="lede">Every custom object graded for clean core and counted against production &mdash; from your system&rsquo;s own usage data.</p>
    </div>
    <div class="frame"><img src="/assets/img/ui-know.webp" alt="The Forge inventory: every custom object graded, counted and sized by production calls" width="1600" height="779" loading="eager" fetchpriority="high"></div>
    <div class="figures" style="margin-top:48px">
      <div><div class="fig">495</div><p>custom objects, read in full</p></div>
      <div><div class="fig">330</div><p>silent in production &mdash; retire candidates with evidence</p></div>
      <div><div class="fig">6.2</div><p>clean-core rating, measured not estimated</p></div>
    </div>
  </div>
</section>

<section class="section on-ink" id="decide">
  <div class="wrap">
    <div class="section-head">
      <span class="kicker">02 &middot; Decide</span>
      <h2>Every object gets a fate. Every fate gets a name.</h2>
      <p class="lede">Forge proposes in measurements, not adjectives. A person records the call &mdash; with a reason, every time.</p>
    </div>
    <div class="frame"><img src="/assets/img/ui-decide.webp" alt="The decision board: Forge proposes with evidence, a person records the decision with a reason" width="1600" height="779" loading="lazy"></div>
  </div>
</section>

<section class="section" id="build">
  <div class="wrap">
    <div class="section-head">
      <span class="kicker">03 &middot; Build</span>
      <h2>First the spec nobody wrote. Then the rewrite.</h2>
      <p class="lede">Recovered from the running code and rebuilt beside it &mdash; every changed block marked in the code itself.</p>
    </div>
    <div class="frame"><img src="/assets/img/ui-build.webp" alt="Modernization: the original read from SAP beside the candidate written by the agent, with the approval pipeline above" width="1600" height="779" loading="lazy"></div>
  </div>
</section>

<section class="section on-seal" id="prove">
  <div class="wrap">
    <div class="section-head">
      <span class="kicker">04 &middot; Prove</span>
      <h2>Green means ran, and passed, on SAP.</h2>
      <p class="lede">Syntax, activation, ABAP Unit, ATC with clean core &mdash; four checks on your system, then one human approval. An override is itself a recorded, reasoned decision.</p>
    </div>
    <div class="frame"><img src="/assets/img/ui-prove.webp" alt="The gate: four SAP checks passed on the customer system, approval by a named person who is never the author" width="1600" height="779" loading="lazy"></div>
  </div>
</section>

<section class="section on-ink" id="create">
  <div class="wrap">
    <div class="section-head">
      <span class="kicker">05 &middot; Create</span>
      <h2>Type a requirement. Receive a working object.</h2>
      <p class="lede">Stored exactly as written, specified, approved and activated &mdash; its whole history carried in the code.</p>
    </div>
    <div class="frame"><img src="/assets/img/ui-create.webp" alt="Genesis: a typed requirement stored with its hash, carried through five green gates to a live object on SAP" width="1600" height="779" loading="lazy"></div>
  </div>
</section>

<section class="section">
  <div class="wrap">
    <div class="section-head"><span class="kicker">Aiden</span><h2>Then ask it anything it read.</h2></div>
    <div class="aiden">
      <div class="badge">&sect;</div>
      <div>
        <div class="q">&ldquo;Why was the pricing table replaced in this report?&rdquo;</div>
        <div class="a">Spec &sect;4 replaces direct <em>KONV</em> reads with SAP&rsquo;s pricing interface &mdash; KONV isn&rsquo;t released on S/4. Decided by R.M., recorded 14&nbsp;Nov. Three changed blocks, marked in the code.</div>
        <div class="cites"><span>Spec v2 &middot; &sect;4</span><span>Decision D-112</span><span>Code &middot; MOD-DA6D</span></div>
        <div class="tag">Aiden reads the record. It never writes to it.</div>
      </div>
    </div>
  </div>
</section>

<section class="section on-ink">
  <div class="wrap grid grid-7-5">
    <div>
      <h2>Forge is a face of the record, not a separate tool.</h2>
      <p class="lede" style="margin-top:16px">The Brief rules on the process, Forge writes the code, Manage tracks the gates &mdash; one record underneath all three.</p>
    </div>
    <div class="btn-row" style="justify-content:flex-end"><a class="btn btn-primary" href="/contact/">Bring one workshop recording</a></div>
  </div>
</section>
"""

# ------------------------------------------------------------------ MANAGE
MANAGE = """
<section class="page-head">
  <div class="wrap">
    <span class="kicker">Manage</span>
    <h1>A date is not a plan. The gate is.</h1>
    <p class="lede">The plan, the people and the gates &mdash; read straight from the record, so Manage can never disagree with the truth.</p>
  </div>
</section>

<section class="section tight">
  <div class="wrap">
    <div class="frame"><img src="/assets/img/manage-plan.webp" alt="Manage, Plan: the Explore quality gate counting down, with critical conflicts, gates and overdue tasks, above a phase board" width="1280" height="623" loading="eager" fetchpriority="high"></div>
    <div class="frame-cap"><span>The plan leads with the next gate and what stands between you and it.</span><span>7 critical conflicts open &middot; gates on track</span></div>
  </div>
</section>

<section class="section on-ink">
  <div class="wrap">
    <div class="claims c3">
      <div><h4>Gates read from the record</h4><p>A gate opens when the open conflicts and signed deliverables say it can &mdash; not when a status is typed.</p></div>
      <div><h4>Every area has its judge</h4><p>Exactly one owner per business domain, whose ruling binds. Unowned means unrulable.</p></div>
      <div><h4>One cost model</h4><p>Change an allocation and every figure moves together. An over-allocated person is a headline.</p></div>
    </div>
  </div>
</section>

<section class="section">
  <div class="wrap">
    <div class="frame"><img src="/assets/img/manage-delivery.webp" alt="Manage, Delivery Plan: total effort, plan cost, duration and peak loading above a workstream timeline" width="1280" height="623" loading="lazy"></div>
    <div class="figures" style="margin-top:48px">
      <div><div class="fig">5,200</div><p>person-days, derived from the resource profiles</p></div>
      <div><div class="fig">17</div><p>months across five SAP Activate phases</p></div>
      <div><div class="fig">19.7</div><p>concurrent FTE at peak, in Realize</p></div>
    </div>
  </div>
</section>

<section class="section">
  <div class="wrap">
    <div class="section-head"><span class="kicker">Aiden</span><h2>Ask why, not just what.</h2></div>
    <div class="aiden">
      <div class="badge">&sect;</div>
      <div>
        <div class="q">&ldquo;Why is the Explore gate still shut?&rdquo;</div>
        <div class="a">Two critical conflicts are open in Order-to-Cash; both wait on R.M. The gate reads them from the record &mdash; close them, and it opens.</div>
        <div class="cites"><span>Gate &middot; Explore</span><span>Conflicts C-05, C-11</span><span>Owner R.M.</span></div>
        <div class="tag">Aiden reads the record. It never writes to it.</div>
      </div>
    </div>
  </div>
</section>

<section class="section on-seal">
  <div class="wrap grid grid-7-5">
    <div>
      <h2>Why a gate stays shut is never a mystery.</h2>
      <p class="lede" style="margin-top:16px">Manage shows the state; the record holds the reason.</p>
    </div>
    <div class="btn-row" style="justify-content:flex-end;gap:12px"><a class="btn btn-ghost" style="border-color:rgba(255,255,255,.4);color:#fff" href="/brief/">The Brief</a><a class="btn btn-ghost" style="border-color:rgba(255,255,255,.4);color:#fff" href="/forge/">Forge</a></div>
  </div>
</section>
"""


if __name__ == "__main__":
    def fill(s): return s.replace("{AIDEN}", AIDEN).replace("{EMAIL}", EMAIL)
    page("/", "Nexora — One record of your SAP program",
         "Read from the room, read from the system, kept for life. The Brief, Forge and Manage over one record. Agents produce. Humans approve.", fill(HOME))
    page("/brief/", "The Brief — Nexora",
         "Workshops in. Cited requirements, ruled contradictions and a signed blueprint out. Aiden answers from the record.", fill(BRIEF))
    page("/forge/", "Forge — Nexora",
         "Read the landscape from the code, build from specifications, modernize ECC to S/4HANA. Tested, transported, traceable.", fill(FORGE))
    page("/manage/", "Manage — Nexora",
         "Plan, resources, tasks, RAID, process areas, team and RACI, health — read from the same record.", fill(MANAGE))
    page("/how-it-works/", "How it works — Nexora",
         "The record, the pipeline, the four human gates and the controls. Nothing becomes memory until a person says so.", fill(how))
    page("/deliverables/", "Deliverables — Nexora",
         "Every deliverable SAP Activate expects, phase by phase — generated or tracked from one record, rebuilt after every ruling.", fill(deliverables))
    page("/contact/", "Contact — Nexora",
         "Bring one workshop recording. We'll show you the record Nexora makes from it.", contact)
    page("/privacy/", "Privacy — Nexora", "What this website collects, and what it does not.", privacy)
    print("fingerprinted", fingerprint(), "assets")
