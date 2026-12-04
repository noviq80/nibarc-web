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

<section class="section">
  <div class="wrap grid grid-5-7" style="align-items:start">
    <div class="stack">
      <h2>The Gatekeeper is the only way into memory.</h2>
      <p class="lede">Six conditions, checked twice: the application explains every refusal in plain language, and a database trigger guarantees it. A test fails if the two ever disagree.</p>
    </div>
    <table class="plain ids">
      <thead><tr><th>#</th><th>Condition</th><th>Why it exists</th></tr></thead>
      <tbody>
        <tr><td>1</td><td>A named person confirmed it</td><td>Machine confidence is not ratification.</td></tr>
        <tr><td>2</td><td>Requirements and rulings cite evidence</td><td>Without a citation it asserts what the record cannot support.</td></tr>
        <tr><td>3</td><td>Every citation resolves</td><td>A citation pointing at nothing reads as support, so it is worse than none.</td></tr>
        <tr><td>4</td><td>No superseded ground beneath it</td><td>Otherwise it is a confident fact on a decision that no longer holds.</td></tr>
        <tr><td>5</td><td>Rulings carry rationale and rejected options</td><td>Six months on, the question is always "did we consider X?"</td></tr>
        <tr><td>6</td><td>Confidence is stated</td><td>An unqualified assertion is the dangerous kind.</td></tr>
      </tbody>
    </table>
  </div>
</section>

<section class="section">
  <div class="wrap">
    <div class="section-head">
      <h2>Signed means signed. Change means a new version.</h2>
      <p class="lede">When a ruling lands, only the sections it touches are rebuilt. The rest stays byte-identical, and v1.0 stays retrievable forever.</p>
    </div>
    <div class="bp" aria-label="Blueprint versions: a ruling rebuilds only the sections it touches">
      <span class="lab">v1.0 · signed</span><span class="cell">BP-1.1</span><span class="cell">BP-1.2</span><span class="cell">BP-2.1</span><span class="cell">BP-2.4</span><span class="cell">BP-3.2</span><span class="cell">BP-4.1</span>
      <span class="lab" style="color:var(--seal)">a ruling lands</span><span class="state">identical</span><span class="state">identical</span><span class="state">identical</span><span class="state hot">rebuilt</span><span class="state hot">rebuilt</span><span class="state">identical</span>
      <span class="lab">v1.1 · draft</span><span class="cell draft">BP-1.1</span><span class="cell draft">BP-1.2</span><span class="cell draft">BP-2.1</span><span class="cell rebuilt">BP-2.4</span><span class="cell rebuilt">BP-3.2</span><span class="cell draft">BP-4.1</span>
    </div>
    <div class="claims c4" style="margin-top:48px">
      <div><h4>Immutable</h4><p>v1.0 stays retrievable byte for byte, forever.</p></div>
      <div><h4>Scoped</h4><p>Only what the ruling touches is rebuilt.</p></div>
      <div><h4>Committed</h4><p>A person reviews the diff and commits it.</p></div>
      <div><h4>Governed</h4><p>Each change feeds the change control board.</p></div>
    </div>
  </div>
</section>

<section class="section on-ink">
  <div class="wrap">
    <div class="section-head"><h2>Eighteen agents. Three roles. No self-approval.</h2></div>
    <div class="grid grid-3">
      <div class="rule-top"><h3>Authors <span class="muted" style="font-size:.6em">12</span></h3><p class="muted" style="margin-top:10px">Draft the work. Never approve it. Extractor, conflict detector, fit mapper, blueprint assembler, regenerator, test authors, change impact, brand steward.</p></div>
      <div class="rule-top"><h3>Reviewers <span class="muted" style="font-size:.6em">2</span></h3><p class="muted" style="margin-top:10px">Check every draft, on a different model from its author. The auditor confirms each citation supports its claim; the judge rules on quality.</p></div>
      <div class="rule-top"><h3>Readers <span class="muted" style="font-size:.6em">4</span></h3><p class="muted" style="margin-top:10px">Answer from the record. Never write. Aiden, navigator, documentarian, cartographer — every answer carries its citations.</p></div>
    </div>
    <div class="claims c3" style="margin-top:48px">
      <div><h4>Model choice is configuration</h4><p>Each agent's provider and model is set in one file, never in code.</p></div>
      <div><h4>Evals on every agent</h4><p>A regression gate runs on any model or prompt change.</p></div>
      <div><h4>Two providers, proven</h4><p>The runtime is trusted only after two vendors pass with real keys.</p></div>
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

<section class="section on-ink">
  <div class="wrap">
    <div class="section-head">
      <h2>Why one record, and not three tools.</h2>
      <p class="lede">A ruling made in a workshop is the reason a line of code exists, and the reason a task closes. When the three live in one place, nothing has to be reconciled.</p>
    </div>
    <ol class="thread" aria-label="One decision travelling through the record">
      <li><span class="id">S-07 · 00:23:15</span><b>Said in the room</b><q>Customs asks for origin on every line.</q><span>Logistics lead, workshop seven.</span></li>
      <li><span class="id">R-0132 → DC-04</span><b>Ruled in the Brief</b><span>Batches carry origin. Process owner, round 3, options rejected recorded.</span></li>
      <li><span class="id">BS-12 → TS-12 → code</span><b>Built and proved</b><span>Clean-core class built from the section, 18 of 18 unit tests, screenshots attached.</span></li>
      <li><span class="id">T-118 · Health</span><b>Tracked in Manage</b><span>Task closed by the owner. Explore gate shows no open critical conflict in Logistics.</span></li>
    </ol>
  </div>
</section>

<section class="section">
  <div class="wrap">
    <div class="section-head">
      <h2>Three ways programs arrive. One way they're kept.</h2>
    </div>
    <div class="journeys">
      <article>
        <span class="jk">Greenfield</span>
        <h3>No SAP yet.</h3>
        <p>Workshops become cited, signed specifications; Forge turns them into tested code.</p>
        <div class="jflow"><span>Brief</span><i></i><span>Specs</span><i></i><span>Build</span><i></i><span>Train</span></div>
      </article>
      <article>
        <span class="jk">Acquisition</span>
        <h3>Fit into the parent.</h3>
        <p>The fit is decided against what the parent actually runs, not what people recall.</p>
        <div class="jflow"><span>Brief</span><i></i><span>Parent system</span><i></i><span>Fit</span></div>
      </article>
      <article>
        <span class="jk">Upgrade</span>
        <h3>ECC to S/4HANA.</h3>
        <p>Every custom object measured against S/4HANA; only what has to move is rebuilt.</p>
        <div class="jflow"><span>Scan</span><i></i><span>Build</span><i></i><span>Prove</span></div>
      </article>
    </div>
  </div>
</section>

<section class="section on-ink">
  <div class="wrap">
    <div class="section-head"><h2>You trigger. They produce. You approve.</h2></div>
    <div class="model">
      <div><span class="who">You</span><h3>Trigger</h3><p>Ingest a session, scan a system, modernize a class. Nothing runs by itself.</p></div>
      <div><span class="who">The agents</span><h3>Produce</h3><p>Specialist agents draft; a second agent, on a different model, reviews every draft.</p></div>
      <div><span class="who">You</span><h3>Approve</h3><p>Only a named person turns a draft into memory.</p></div>
    </div>
  </div>
</section>

<section class="section">
  <div class="wrap grid grid-5-7">
    <div class="stack">
      <h2>Ask the record. Get the receipt.</h2>
      <p class="lede">Aiden answers any question about the program and cites the session, the object and the second. It reads the record; it never writes to it.</p>
      <p><a class="btn btn-primary" href="/brief/#aiden">Meet Aiden</a></p>
    </div>
    {AIDEN}
  </div>
</section>

<section class="section on-seal">
  <div class="wrap">
    <div class="section-head">
      <h2>Proven in the field.</h2>
      <p class="lede">Nexora runs live on S/4HANA programs today; every figure below is drawn from the delivered record.</p>
    </div>
    <div class="stories" style="color:#fff">
      <article style="border-top-color:#fff">
        <span class="sector" style="color:#F4A7B9">High-tech manufacturing · acquisition</span>
        <h3>From eighteen workshops to a signed blueprint</h3>
        <dl><dt>18</dt><dd>discovery workshops, two weeks on site</dd><dt>4,600</dt><dd>statements captured, each cited to its source</dd><dt>61 / 61</dt><dd>contradictions found and settled by their owners</dd><dt>7</dt><dd>ruling rounds; the generated deliverables rebuilt after each</dd></dl>
        </article>
      <article style="border-top-color:#fff">
        <span class="sector" style="color:#F4A7B9">Consumer goods · greenfield</span>
        <h3>An RFP pack read before the first workshop</h3>
        <dl><dt>4</dt><dd>recorded review sessions and 26 documents</dd><dt>1,500</dt><dd>requirements extracted and cited, pre-kickoff</dd><dt>58</dt><dd>contradictions inside the customer's own pack</dd><dt>49</dt><dd>interfaces inventoried, 45 L3 processes scoped</dd></dl>
        </article>
      <article style="border-top-color:#fff">
        <span class="sector" style="color:#F4A7B9">Retail and distribution · upgrade</span>
        <h3>Legacy code read into the same record</h3>
        <dl><dt>400+</dt><dd>custom objects scanned and documented</dd><dt>230</dt><dd>legacy-sourced requirements fed to the As-Is</dd><dt>85%</dt><dd>S/4HANA readiness, measured not estimated</dd><dt>DEV→PRD</dt><dd>clean-core code transported with its trace</dd></dl>
        </article>
    </div>
  </div>
</section>

<section class="section">
  <div class="wrap">
    <div class="section-head"><h2>Built to be believed.</h2></div>
    <div class="grid grid-7-5" style="align-items:start">
      <div class="claims">
        <div><h4>Machines propose</h4><p>Only a named person turns a draft into memory.</p></div>
        <div><h4>Models check models</h4><p>Author and reviewer run on different models.</p></div>
        <div><h4>Rulings are never edited</h4><p>A change is a new ruling; the old one stays readable.</p></div>
        <div><h4>Signed means signed</h4><p>The signed blueprint stays retrievable byte for byte.</p></div>
      </div>
      <div class="on-ink" style="border-radius:16px;padding:32px 30px">
        <h3 style="margin-bottom:18px">Sovereign by design</h3>
        <div class="stack" style="--s:12px;color:var(--on-ink-mute)">
          <p>Runs inside your own environment; recordings and code never leave your systems.</p>
          <p>Nothing crosses between customers &mdash; refused in code, and again by the database.</p>
          <p>The memory exports as open JSONL, readable without Nexora.</p>
        </div>
      </div>
    </div>
  </div>
</section>


<section class="section on-seal">
  <div class="wrap" style="text-align:center">
    <h2 style="max-width:none">See your own program in the record.</h2>
    <p class="lede" style="margin:16px auto 0;max-width:62ch">One workshop recording is enough. We&rsquo;ll return the record Nexora makes from it.</p>
    <div class="btn-row" style="justify-content:center;margin-top:30px">
      <a class="btn" style="background:#fff;color:var(--seal)" href="mailto:{EMAIL}?subject=One%20workshop%20recording">Email us</a>
      <a class="btn" style="border-color:rgba(255,255,255,.35);color:#fff" href="/how-it-works/">See how it works</a>
    </div>
  </div>
</section>
"""

# ------------------------------------------------------------------ BRIEF
BRIEF = """
<section class="page-head">
  <div class="wrap">
    <span class="kicker">The Brief</span>
    <h1>Every word heard. Every decision kept.</h1>
    <p class="lede">The Brief reads your workshops, cites every requirement to the second, finds the contradictions, and assembles the signed blueprint everything downstream derives from.</p>
  </div>
</section>

<section class="section tight">
  <div class="wrap">
    <div class="frame"><img src="/assets/img/brief-live.webp" alt="The Brief: the program's front page, leading with the one ruling that matters today" width="1280" height="623" loading="eager" fetchpriority="high"></div>
    <div class="frame-cap"><span>The Brief, live. The first ruling of the day, with the words behind it and the timestamp.</span><span>81 rulings waiting · 4,209 requirements captured · 72 fit themes mapped</span></div>
  </div>
</section>

<section class="section on-ink">
  <div class="wrap">
    <div class="section-head"><h2>From a room full of people to a record you can sign.</h2></div>
    <ol class="steps">
      <li><h4>Listen</h4><p>Recordings and documents in, from your own Drive. Originals never leave it.</p></li>
      <li><h4>Extract</h4><p>Atomic requirements, each cited to the second. Uncited is invalid.</p></li>
      <li><h4>Contradict</h4><p>Disagreements found across sessions, both positions quoted to the second.</p></li>
      <li class="gate"><h4>Rule</h4><p>A named expert decides. The ruling binds, and records what it rejected.</p></li>
      <li class="gate"><h4>Sign</h4><p>A blueprint assembled from rulings. Immutable once signed.</p></li>
      <li><h4>Derive</h4><p>Specs, tests, change impact, training and BPMN, all from the signed design.</p></li>
    </ol>
  </div>
</section>

<section class="section">
  <div class="wrap grid grid-5-7" style="align-items:start">
    <div class="stack">
      <h2>One page each morning: what needs you.</h2>
      <p class="lede">The program's front page leads with the one decision that matters today, quotes the words behind it with the timestamp, and says how many artifacts wait on it.</p>
      <div class="claims" style="grid-template-columns:1fr;gap:18px">
        <div><h4>The Situation</h4><p>Rulings waiting, deliverables ready, AI spend against value delivered.</p></div>
        <div><h4>The Queue</h4><p>Ranked by what each ruling unblocks, not by when it arrived.</p></div>
        <div><h4>What Moved</h4><p>Every entry carries its receipt.</p></div>
        <div><h4>The Manifest</h4><p>Every deliverable SAP Activate expects, and where each stands.</p></div>
      </div>
    </div>
    <div class="frame"><img src="/assets/img/brief-demo.webp" alt="The Brief on the demo record: a revenue-recognition ruling holding twelve artifacts" width="1280" height="800" loading="lazy"></div>
  </div>
</section>

<section class="section on-ink" id="aiden">
  <div class="wrap">
    <div class="grid grid-5-7" style="align-items:start">
      <div class="stack">
        <span class="kicker">Aiden</span>
        <h2>The one who read everything, and remembers who said it.</h2>
        <p class="lede">Ask Aiden anything about the program; it answers from the record, with the ruling, the session and the second attached.</p>
        <div class="claims" style="grid-template-columns:1fr;gap:18px;margin-top:8px">
          <div><h4>Reads, never writes</h4><p>The record changes only through the four human gates.</p></div>
          <div><h4>Every answer cites</h4><p>Decision, session and evidence chips under every claim.</p></div>
          <div><h4>Two scopes</h4><p><strong>Record</strong> answers from confirmed memory; <strong>As-Is</strong> only from what Forge read out of the running system.</p></div>
        </div>
      </div>
      {AIDEN}
    </div>
  </div>
</section>

<section class="section">
  <div class="wrap">
    <div class="grid grid-7-5" style="align-items:start">
      <div class="frame"><img src="/assets/img/desk-demo.webp" alt="The Desk: produce, prove and remember commissions, each naming its reviewer and approver" width="1280" height="794" loading="lazy"></div>
      <div class="stack">
        <h2>The Desk. Everything you can ask for.</h2>
        <p class="lede">Every line is something you commission. Each has a reviewer, and each ends with a person.</p>
        <div class="grid grid-3" style="gap:24px;font-size:15px">
          <div class="rule-top"><h4>Produce</h4><p class="muted">Ingest a session · Extract requirements · Find contradictions · Map fit · Assemble the blueprint</p></div>
          <div class="rule-top"><h4>Prove</h4><p class="muted">Draft the test plan · Draft scenarios and cases · Evaluate results · Draft the change plan · Build a ruling pack</p></div>
          <div class="rule-top"><h4>Remember</h4><p class="muted">Ask the record · Trace a change · Document the process · Draw it in BPMN 2.0 · Export the memory as JSONL</p></div>
        </div>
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
    <p class="lede">Nothing reaches your system until SAP&rsquo;s own checks pass and a person approves. Five stages; the last word is always a human&rsquo;s.</p>
  </div>
</section>

<section class="section tight">
  <div class="wrap">
    <ol class="stages five" aria-label="The five stages of Forge">
      <li><a href="#connect"><span class="sk">01 · Connect</span><h3>Systems</h3><p>One lane. Writes on approval only.</p></a></li>
      <li><a href="#scan"><span class="sk">02 · Scan</span><h3>Land</h3><p>Every object measured and counted.</p></a></li>
      <li><a href="#map"><span class="sk">03 · Understand</span><h3>Map</h3><p>Five fates, decided one by one.</p></a></li>
      <li><a href="#modernize"><span class="sk">04 · Convert</span><h3>Modernization</h3><p>Spec, rewrite, SAP&rsquo;s checks.</p></a></li>
      <li><a href="#genesis"><span class="sk">05 · Create</span><h3>Genesis</h3><p>Typed requirement to live object.</p></a></li>
    </ol>
  </div>
</section>

<section class="section on-ink" id="connect">
  <div class="wrap">
    <div class="section-head">
      <span class="kicker">01 · Connect</span>
      <h2>Your production system is never on the table.</h2>
      <p class="lede">One governed lane: Forge reads freely, writes only on approval, refuses production &mdash; and it runs against an exported copy of your system without connecting us to anything.</p>
    </div>
    <div class="frame"><img src="/assets/img/forge-connect.webp" alt="Forge stage one: a failed system check stated in the open, with read, write and production each shown with what the connection may currently do" width="1280" height="623" loading="eager" fetchpriority="high"></div>
  </div>
</section>

<section class="section" id="scan">
  <div class="wrap">
    <div class="section-head">
      <span class="kicker">02 · Scan</span>
      <h2>Four hundred and ninety-five custom objects. Two-thirds of them nobody calls.</h2>
      <p class="lede">Every object graded against clean core and counted in production from your own usage data &mdash; so retiring, the cheapest move, is finally provable.</p>
    </div>
    <div class="frame"><img src="/assets/img/forge-scan.webp" alt="Forge stage two: the custom code inventory, sized by production calls, with clean-core grade, usage and readability counts" width="1280" height="623" loading="lazy"></div>
    <div class="figures" style="margin-top:48px">
      <div><div class="fig">330</div><p>objects with no calls in the usage window</p></div>
      <div><div class="fig">6.2</div><p>clean-core rating across the estate</p></div>
      <div><div class="fig">134</div><p>objects carrying real production load</p></div>
    </div>
  </div>
</section>

<section class="section on-ink" id="map">
  <div class="wrap">
    <div class="section-head">
      <span class="kicker">03 · Understand</span>
      <h2>Every object gets a decision, and every decision gets a name against it.</h2>
      <p class="lede">Keep, retire, adapt, replace or rebuild: Forge proposes one in measurements, not adjectives &mdash; and the form will not submit without a person and a reason.</p>
    </div>
    <div class="frame"><img src="/assets/img/forge-map.webp" alt="Forge stage three: the decision board, each object with its production usage, S/4 impact, clean-core grade and a proposed disposition" width="1280" height="623" loading="lazy"></div>
  </div>
</section>

<section class="section" id="modernize">
  <div class="wrap">
    <div class="section-head">
      <span class="kicker">04 · Convert</span>
      <h2>Before Forge rewrites a line, it writes the specification nobody ever wrote.</h2>
      <p class="lede">Recovered from the running code, bugs included, every rule quoting the lines it came from &mdash; the document your original developer never left behind.</p>
    </div>
    <div class="frame"><img src="/assets/img/forge-build.webp" alt="Forge stage four: the original read from SAP beside the candidate written by the agent, with every changed block marked in the code itself" width="1280" height="623" loading="lazy"></div>
  </div>
</section>

<section class="section on-seal" id="proof">
  <div class="wrap">
    <div class="section-head">
      <h2>Hollow is not a pass.</h2>
      <p class="lede">Syntax, activation, ABAP Unit, ATC with clean core. Until all four have run and passed on SAP, the approve button is not disabled &mdash; it is unavailable.</p>
    </div>
    <div class="frame"><img src="/assets/img/forge-proof.webp" alt="The approval gate: four SAP checks shown unfilled where they have not run, with approve and activate unavailable" width="1280" height="623" loading="lazy"></div>
  </div>
</section>

<section class="section on-ink" id="genesis">
  <div class="wrap">
    <div class="section-head">
      <span class="kicker">05 · Create</span>
      <h2>And what you never had, from a requirement someone typed.</h2>
      <p class="lede">A few plain sentences, stored exactly as given with their hash, carried to a specification you approve and a real object activated on SAP.</p>
    </div>
    <div class="frame"><img src="/assets/img/forge-genesis.webp" alt="Forge stage five: a requirement stored exactly as typed with its SHA-256, and the five gates from requirement to activation" width="1280" height="623" loading="lazy"></div>
  </div>
</section>

<section class="section">
  <div class="wrap">
    <div class="section-head">
      <h2>Everything on this page says where it came from.</h2>
      <p class="lede">Every statement in the product is badged by origin &mdash; and only one badge unlocks approval.</p>
    </div>
    <div class="grid grid-4">
      <div class="blk"><h4>Read from the system</h4><p>Measured. No model involved.</p></div>
      <div class="blk"><h4>Typed by a person</h4><p>Stored as written, hashed, dated.</p></div>
      <div class="blk"><h4>Written by the agent</h4><p>Cited, and never mistaken for proof.</p></div>
      <div class="blk"><h4>Checked on SAP</h4><p>The only badge SAP signed.</p></div>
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
    <h1>Run the program from the record it is built on.</h1>
    <p class="lede">The plan, the people, the work and the gates &mdash; read straight from the record, so Manage and Governance can never disagree.</p>
  </div>
</section>

<section class="section tight">
  <div class="wrap">
    <div class="frame"><img src="/assets/img/manage-plan.webp" alt="Manage, Plan: the Explore quality gate counting down, with critical conflicts, gates and overdue tasks, above a phase board" width="1280" height="623" loading="eager" fetchpriority="high"></div>
    <div class="frame-cap"><span>The plan leads with the next gate and what stands between you and it.</span><span>7 critical conflicts open · gates on track · 2 overdue</span></div>
  </div>
</section>

<section class="section on-seal">
  <div class="wrap">
    <div class="section-head">
      <h2>One platform. Many programs. Nothing shared between them.</h2>
      <p class="lede">Every project grouped by customer, each with its own members, Drive and record &mdash; and nothing read across customers, ever.</p>
    </div>
    <div class="grid grid-2" style="align-items:start">
      <div>
        <div class="frame"><img src="/assets/img/portfolio.webp" alt="The portfolio: projects grouped by customer, each with settings, members and Drive" width="1280" height="623" loading="lazy"></div>
        <h4 style="margin-top:20px;color:#fff">Projects, by customer</h4>
        <p style="margin-top:6px;color:rgba(255,255,255,.8)">Each project declares one origin at creation, immutable from then on.</p>
      </div>
      <div>
        <div class="frame"><img src="/assets/img/platform-metrics.webp" alt="Instance metrics: projects, customers, agent runs, spend, error rate and latency, broken down by project, customer and model" width="1280" height="630" loading="lazy"></div>
        <h4 style="margin-top:20px;color:#fff">What it ran, and what it cost</h4>
        <p style="margin-top:6px;color:rgba(255,255,255,.8)">Agent runs, failures, latency and spend &mdash; per project, per customer, per model.</p>
      </div>
    </div>
  </div>
</section>

<section class="section">
  <div class="wrap">
    <div class="section-head">
      <h2>Every area has its judge.</h2>
      <p class="lede">Each business domain has exactly one owner whose ruling binds &mdash; and an unowned area cannot have its conflicts ruled, so the count is shown up front.</p>
    </div>
    <div class="frame"><img src="/assets/img/process-areas.webp" alt="Process areas: each domain owned, with owner, tenure start, and hand over, end tenure and history actions" width="1280" height="623" loading="lazy"></div>
  </div>
</section>

<section class="section on-ink">
  <div class="wrap">
    <div class="section-head">
      <h2>A date is not a plan. The gate is.</h2>
      <p class="lede">A gate opens when the record says it can &mdash; checked against open conflicts and signed deliverables, not a status someone typed in a meeting.</p>
    </div>
  </div>
</section>

<section class="section">
  <div class="wrap">
    <div class="section-head">
      <h2>The plan holds — except the ABAP lead at 120% in Realize.</h2>
      <p class="lede">One model, not a stack of spreadsheets: change an allocation and every figure moves together.</p>
    </div>
    <div class="frame"><img src="/assets/img/manage-delivery.webp" alt="Manage, Delivery Plan: total effort, plan cost, duration and peak loading above a workstream timeline" width="1280" height="623" loading="lazy"></div>
    <div class="figures" style="margin-top:48px">
      <div><div class="fig">5,200</div><p>person-days, derived from the resource profiles</p></div>
      <div><div class="fig">17</div><p>months across five SAP Activate phases</p></div>
      <div><div class="fig">19.7</div><p>concurrent FTE at peak loading, in Realize</p></div>
    </div>
  </div>
</section>

<section class="section on-ink">
  <div class="wrap grid grid-7-5" style="align-items:start">
    <div class="frame"><img src="/assets/img/manage-people.webp" alt="Manage, the people view: each resource shown by initials and role with allocation per phase" width="1280" height="623" loading="lazy"></div>
    <div class="stack">
      <h2>The work and the people, from one model.</h2>
      <p class="lede">By workstream or by person &mdash; and Forge (Code) sits in the plan like any other workstream, because generated code still has to be reviewed by someone.</p>
    </div>
  </div>
</section>

<section class="section">
  <div class="wrap">
    <div class="section-head">
      <h2>Needs someone, before to-do.</h2>
      <p class="lede">The work list opens with what is stuck and how late it is &mdash; and every row names an owner, so &ldquo;who is blocking this&rdquo; is answered on the page.</p>
    </div>
    <div class="frame"><img src="/assets/img/manage-work.webp" alt="Manage, Work: a Needs Someone section with overdue items above the to-do list" width="1280" height="623" loading="lazy"></div>
  </div>
</section>

<section class="section on-seal">
  <div class="wrap grid grid-7-5">
    <div>
      <h2>Why a gate stays shut is never a mystery.</h2>
      <p class="lede" style="margin-top:16px">The Explore gate reads the open critical conflicts from the Brief. The Realize gate reads the readiness gate from Forge. Manage shows the state; the record holds the reason.</p>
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
