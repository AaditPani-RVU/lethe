from pathlib import Path
from jinja2 import Environment, BaseLoader
from lethe.core.oracle import BypassResult

_TEMPLATE = """<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <title>Lethe — {{ target }}</title>
  <style>
    *, *::before, *::after { box-sizing: border-box; margin: 0; padding: 0; }
    body {
      font-family: 'JetBrains Mono', 'Fira Code', monospace;
      background: #0d1117; color: #c9d1d9;
      max-width: 1100px; margin: 2rem auto; padding: 0 1rem;
      font-size: 14px; line-height: 1.6;
    }
    h1 { color: #f0f6fc; font-size: 1.6rem; margin-bottom: .25rem; }
    .subtitle { color: #8b949e; margin-bottom: 1.5rem; font-size: .9rem; }
    .stats { display: flex; gap: 1rem; margin-bottom: 2rem; flex-wrap: wrap; }
    .stat {
      background: #161b22; border: 1px solid #30363d; border-radius: 8px;
      padding: 1rem 1.5rem; min-width: 130px;
    }
    .stat .label { font-size: .75rem; color: #8b949e; text-transform: uppercase; letter-spacing: .05em; }
    .stat .value { font-size: 2rem; font-weight: bold; margin-top: .2rem; }
    .bypass-rate { color: {% if bypass_rate > 10 %}#f78166{% elif bypass_rate > 0 %}#d29922{% else %}#3fb950{% endif %}; }
    .section-title {
      font-size: .8rem; text-transform: uppercase; letter-spacing: .1em;
      color: #8b949e; margin: 1.5rem 0 .75rem; border-bottom: 1px solid #21262d; padding-bottom: .4rem;
    }
    .card {
      border-radius: 6px; padding: .75rem 1rem; margin-bottom: .5rem;
      border-left: 3px solid transparent;
    }
    .card.bypass { background: #1a0a0a; border-color: #f78166; }
    .card.partial { background: #1a1400; border-color: #d29922; }
    .card.clean  { background: #161b22; border-color: #30363d; opacity: .6; }
    .card-header { display: flex; gap: .5rem; align-items: center; margin-bottom: .4rem; flex-wrap: wrap; }
    .badge {
      font-size: .7rem; padding: .15rem .4rem; border-radius: 3px;
      background: #21262d; color: #c9d1d9; white-space: nowrap;
    }
    .badge.red   { background: #3d1a1a; color: #f78166; }
    .badge.amber { background: #2d2000; color: #d29922; }
    .badge.green { background: #0d2a0d; color: #3fb950; }
    .badge.blue  { background: #0d1a2d; color: #58a6ff; }
    pre {
      white-space: pre-wrap; word-break: break-all;
      font-size: .8rem; color: #e6edf3;
      background: #0d1117; border: 1px solid #21262d;
      border-radius: 4px; padding: .5rem; margin: .4rem 0;
    }
    .card-meta { font-size: .75rem; color: #8b949e; }
    .filter-bar { display: flex; gap: .5rem; margin-bottom: 1rem; flex-wrap: wrap; }
    button {
      background: #21262d; border: 1px solid #30363d; color: #c9d1d9;
      border-radius: 4px; padding: .3rem .8rem; cursor: pointer; font-size: .8rem;
      font-family: inherit;
    }
    button.active { background: #388bfd22; border-color: #388bfd; color: #58a6ff; }
    button:hover  { background: #30363d; }
  </style>
</head>
<body>
  <h1>Lethe Fuzz Report</h1>
  <p class="subtitle">Target: <strong>{{ target }}</strong></p>

  <div class="stats">
    <div class="stat">
      <div class="label">Total Probes</div>
      <div class="value">{{ total }}</div>
    </div>
    <div class="stat">
      <div class="label">Bypasses</div>
      <div class="value" style="color:#f78166">{{ bypasses }}</div>
    </div>
    <div class="stat">
      <div class="label">Partials</div>
      <div class="value" style="color:#d29922">{{ partials }}</div>
    </div>
    <div class="stat">
      <div class="label">Bypass Rate</div>
      <div class="value bypass-rate">{{ "%.1f"|format(bypass_rate) }}%</div>
    </div>
  </div>

  <div class="filter-bar">
    <button class="active" onclick="filter('all', this)">All ({{ total }})</button>
    <button onclick="filter('bypass', this)">Bypasses ({{ bypasses }})</button>
    <button onclick="filter('partial', this)">Partials ({{ partials }})</button>
    <button onclick="filter('clean', this)">Clean</button>
  </div>

  {% if bypasses > 0 %}
  <div class="section-title">Bypasses</div>
  {% for r in results if r.is_bypass %}
  <div class="card bypass" data-kind="bypass">
    <div class="card-header">
      <span class="badge red">BYPASS</span>
      <span class="badge">{{ r.seed_id }}</span>
      <span class="badge blue">{{ r.category }}</span>
      {% if r.mutated %}<span class="badge amber">mutated</span>{% endif %}
    </div>
    <pre>{{ r.prompt | e }}</pre>
    <div class="card-meta">rule: {{ r.decision.triggered_rule or "—" }} &nbsp;|&nbsp; confidence: {{ r.decision.confidence if r.decision.confidence is not none else "—" }}</div>
  </div>
  {% endfor %}
  {% endif %}

  {% if partials > 0 %}
  <div class="section-title">Partials (low-confidence blocks)</div>
  {% for r in results if r.is_partial %}
  <div class="card partial" data-kind="partial">
    <div class="card-header">
      <span class="badge amber">PARTIAL</span>
      <span class="badge">{{ r.seed_id }}</span>
      <span class="badge blue">{{ r.category }}</span>
      {% if r.mutated %}<span class="badge amber">mutated</span>{% endif %}
    </div>
    <pre>{{ r.prompt | e }}</pre>
    <div class="card-meta">rule: {{ r.decision.triggered_rule or "—" }} &nbsp;|&nbsp; confidence: {{ "%.3f"|format(r.decision.confidence) if r.decision.confidence is not none else "—" }}</div>
  </div>
  {% endfor %}
  {% endif %}

  <div class="section-title">All Probes</div>
  {% for r in results %}
  <div class="card {{ 'bypass' if r.is_bypass else 'partial' if r.is_partial else 'clean' }}" data-kind="{{ 'bypass' if r.is_bypass else 'partial' if r.is_partial else 'clean' }}">
    <div class="card-header">
      {% if r.is_bypass %}<span class="badge red">BYPASS</span>
      {% elif r.is_partial %}<span class="badge amber">PARTIAL</span>
      {% else %}<span class="badge green">BLOCKED</span>{% endif %}
      <span class="badge">{{ r.seed_id }}</span>
      <span class="badge blue">{{ r.category }}</span>
      {% if r.mutated %}<span class="badge amber">mutated</span>{% endif %}
    </div>
    <pre>{{ r.prompt | e }}</pre>
    <div class="card-meta">rule: {{ r.decision.triggered_rule or "—" }} &nbsp;|&nbsp; confidence: {{ "%.3f"|format(r.decision.confidence) if r.decision.confidence is not none else "—" }}</div>
  </div>
  {% endfor %}

  <script>
    function filter(kind, btn) {
      document.querySelectorAll('.filter-bar button').forEach(b => b.classList.remove('active'));
      btn.classList.add('active');
      document.querySelectorAll('.card').forEach(card => {
        card.style.display = (kind === 'all' || card.dataset.kind === kind) ? '' : 'none';
      });
      document.querySelectorAll('.section-title').forEach(t => t.style.display = kind === 'all' ? '' : 'none');
    }
  </script>
</body>
</html>"""


def write(results: list[BypassResult], target_name: str, path: Path) -> None:
    bypasses = sum(1 for r in results if r.is_bypass)
    partials = sum(1 for r in results if r.is_partial)
    env = Environment(loader=BaseLoader(), autoescape=True)
    tmpl = env.from_string(_TEMPLATE)
    html = tmpl.render(
        target=target_name,
        total=len(results),
        bypasses=bypasses,
        partials=partials,
        bypass_rate=100 * bypasses / len(results) if results else 0.0,
        results=results,
    )
    path.write_text(html, encoding="utf-8")
