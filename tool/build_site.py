"""Build the static portfolio using only Python's standard library."""
import argparse
import csv
import hashlib
from html import escape
import json
from pathlib import Path
import shutil

from render_logbook import icon_button, render_logbook

ROOT = Path(__file__).resolve().parents[1]
RESEARCH = ROOT / 'site' / 'research'
CROP_SCRIPT_VERSION = hashlib.sha256((RESEARCH / 'crop-demo.js').read_bytes()).hexdigest()[:10]
STYLE_VERSION = hashlib.sha256((ROOT / 'tool' / 'style.css').read_bytes()).hexdigest()[:10]
SCRIPT_VERSION = hashlib.sha256((ROOT / 'tool' / 'experiments.js').read_bytes()).hexdigest()[:10]
RAI_STYLE_VERSION = hashlib.sha256((ROOT / 'tool' / 'responsible-ai.css').read_bytes()).hexdigest()[:10]
RAI_SCRIPT_VERSION = hashlib.sha256((ROOT / 'tool' / 'responsible-ai.js').read_bytes()).hexdigest()[:10]
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('--output', default='docs', help='Output directory (default: docs)')
OUT = ROOT / parser.parse_args().output
(OUT / 'projects').mkdir(parents=True, exist_ok=True)
(OUT / 'assets').mkdir(exist_ok=True)

for source in (ROOT / 'site' / 'assets').iterdir():
    if source.is_file():
        shutil.copyfile(source, OUT / 'assets' / source.name)
shutil.copyfile(ROOT / 'site' / 'flutter_service_worker.js', OUT / 'flutter_service_worker.js')
(OUT / '.nojekyll').touch()

PROJECTS = [
    dict(
        id='phd',
        title='Lymphoma image analysis',
        image='research/examples/image_scales.png',
        line='Multi-scale deep learning across 9.1M cells, 230k patches and 1,109 tissue cores.',
        intro='Whole-slide clinical pathology scans are enormous, noisy and expensive to label, making reliable medical machine learning as much a data-engineering and evaluation problem as a modelling one. My doctorate at the University of Leeds turned nearly a terabyte of diffuse large B-cell lymphoma scans into an end-to-end multi-scale pipeline—spanning point-and-click core extraction, 9.1 million single-cell crops and 230,000 patches, two-stage representation learning across an 81-run benchmark, visual explanations via Spectral Dream Dimming, and stress tests on unfamiliar inputs. Together, the workflow shows how high-volume imaging can be made fast to inspect, rigorously evaluated against human agreement, and clear about where models still break.',
        visit=('Open the full PhD logbook', '../research/', False),
        links=[
            ('Full PhD logbook (scripts, splits & figures)', '../research/'),
            ('Worked grading example', '../research/#figures/run_grading_example.py'),
            ('Model explanation notes', '../research/#heatmaps'),
        ],
        visual='phd',
    ),
    dict(
        id='responsible-ai',
        title='Credit risk and payment support',
        image=None,
        line='Test when lending decisions need review and when payment support needs a person.',
        intro='I built two tests for a simulated bank. See who a lending model flags for review and when a payment-support assistant hands a case to a person.',
        links=[
            ('Audit engine (Python)', 'https://github.com/samllan/samllan.github.io/blob/main/tool/responsible_ai_audit.py'),
            ('Automated guardrail tests', 'https://github.com/samllan/samllan.github.io/blob/main/tool/test_responsible_ai.py'),
        ],
        visual='responsible-ai',
    ),
    dict(
        id='research-atlas',
        title='Research map',
        image='assets/research-atlas.webp',
        line='Explore 8,000 papers visually and compare what studies actually found.',
    ),
    dict(
        id='weather',
        title='Modelling seasonal weather',
        image='assets/weather.webp',
        line='Fourier curves, overfitting checks and operational weather dashboards at The AA.',
        intro='Operational forecasts often live on annual cycles, where a model needs to join December back to January smoothly without overfitting to one unusual year’s weather. At The AA, I built seasonal Fourier models and automated operational dashboards integrated into company-wide tools, alongside vehicle-movement analyses across millions of records to support routing and planning. Use the interactive curve below to adjust the number of harmonics, toggle yearly noise on or off, and watch how extra complexity shrinks in-sample error while worsening next-year forecasts—the core validation trade-off behind dependable real-world modelling.',
        summary=[
            ('Why Fourier curves', 'A calendar year repeats. Sums of sine and cosine harmonics join December cleanly back to January while capturing asymmetric springs and autumns.'),
            ('Validation trade-off', 'Too few harmonics miss real seasonal shape; too many chase one year’s anomalies and worsen next-year forecasts.'),
            ('Operational use', 'Integrated into company-wide weather views and dashboards used alongside vehicle-movement analysis for planning and response.'),
        ],
        visual='fourier',
    ),
    dict(
        id='tuberculosis',
        title='Counting bacteria in microscope images',
        image='assets/tuberculosis.webp',
        line='Two-stage detection and cell counting for tuberculosis microscopy.',
        intro='Counting faint, overlapping tuberculosis bacteria in microscopy slides is slow manual work, yet an automated counter can look accurate on headline totals while quietly miscounting individual regions. For my MSc in Advanced Computer Science at St Andrews (Distinction, Dean’s Award), I built a two-stage PyTorch pipeline using Faster R-CNN to locate candidate regions and ResNeXt-50 to count cells within each crop, saving every region overlay for direct review. Inspect the held-out unseen-patient comparison below to see both the aggregate count and per-region agreement, illustrating why granular error inspection matters whenever machine learning supports specialist judgement.',
        visual='tuberculosis',
    ),
    dict(
        id='morrow',
        title='Morrow Plan',
        image='assets/morrow.png',
        line='Voice-first reflection organised by day and topic without duplicate entries.',
        intro='Capturing a fleeting thought has to feel effortless, yet notes recorded day by day quickly become buried when you want to revisit an idea months later. Morrow Plan is a voice-first reflection and note app designed around local-first capture with zero forced signup, linking every voice note, text entry or photo simultaneously to its calendar day and to a persistent topic ladder without creating duplicate copies. Switch between the two views below to see how one simple information architecture bridges quick daily capture and long-term recall.',
        visit=('Open Morrow Plan', 'https://morrowplan.com/', True),
        visual='morrow',
    ),
    dict(
        id='lorbefor',
        title='Lorbefor',
        image='assets/lorbefor.png',
        line='Local events built around shareable browser invites and reliable attendance.',
        intro='Most local social apps stall because an empty map is useless until friends are already on board and willing to install another account-gated product. Lorbefor flips that order by starting with a host arranging one real gathering: creating a map-pinned event produces a plain web link to drop into existing group chats so guests can check details and respond straight in the browser, backed by server-confirmed attendance alongside fast offline browsing. Step through the three stages below to see how pragmatic product design solves adoption and shared-state reliability together.',
        visit=('Open Lorbefor', 'https://lorbefor.com/', True),
        visual='lorbefor',
    ),
    dict(
        id='words',
        title='A map of words',
        image='assets/word-map-screen.png',
        line='Explore 484 words and step across synonym neighbourhoods by meaning.',
        intro='Standard dictionaries flatten language into alphabetical lists, hiding how a single word shifts meaning depending on the company it keeps. Built with Nina Sushko at St Andrews—Nina led the interface design while I built the data model and D3 application logic—this interactive graph connects 484 words through shared synonym neighbourhoods, encoding relationship strength in distance, frequency in node size, and keeping every exploration step traceable. Try the meanings of “watch” below or open the full map to see how network visualisation turns lookup into discovery.',
        visit=('Open the full word map', 'https://samllan.github.io/Words/', True),
        links=[('Source code and thesaurus data', 'https://github.com/samllan/Words')],
        visual='words',
    ),
    dict(
        id='community',
        title='AI Society Leeds & AI² Forum',
        image='assets/community.png',
        line='Founded AI Society Leeds and ran 20+ cross-disciplinary research and industry sessions.',
        intro='Technical progress moves fastest when researchers, clinicians, engineers and newcomers can question methods openly across disciplinary boundaries. I founded AI Society Leeds, served as its President, and helped organise over 20 AI² Forum sessions between 2022 and 2024—spanning practical workshops on communicating technical research to non-technical audiences, clinical AI and language-model misinformation evaluation, surgical computer vision, and digital health panels. The highlights below capture how convening clear, candid technical discussion builds shared understanding beyond any single lab or team.',
        links=[
            ('AI Society Leeds', 'https://aisocietyleeds.wordpress.com/'),
            ('AI² Forum archive', 'https://leeds-ai-cdt.github.io/ai_squared/'),
        ],
        visual='community',
    ),
    dict(
        id='music',
        title='Music Note Rain',
        image=None,
        line='Synchronised falling piano notes with adjustable practice tempo.',
        intro='Learning a new piece of music means coordinating pitch, rhythm and hand timing at once—a gap that static sheet music makes steep for visual learners. Music Note Rain pairs live audio synthesis with a synchronised falling-note piano waterfall, supporting lead, accompaniment and combined arrangements across five difficulty levels that preserve the musical phrase while adjusting complexity. Press Play below and try the tempo controls to experience how tightly coupled visual timing and sound make practice more intuitive.',
        summary=[
            ('Arrangements', 'Supports lead, accompaniment and combined arrangements across five complexity levels while preserving the musical phrase.'),
            ('Interactive player', 'Synchronised Web Audio synthesis and SVG waterfall with tempo control from 0.75× practice speed to 1.25×.'),
        ],
        visual='music',
    ),
    dict(
        id='lanes',
        title='Finding lane markings',
        image='assets/lane-overlay.jpg',
        line='Mask the road region, isolate markings and fit left and right lane lines.',
        intro='Before reaching for heavy neural networks, classical computer vision often reveals how far clear geometric assumptions can take a perception task—and exactly where they break. Built from self-driving-car coursework, this concise Python pipeline masks the forward road polygon, isolates yellow and white lane markings in colour space, and fits left and right lane boundaries cleanly onto the road surface. Drag the slider or tap the presets below to inspect the transformation directly and read the short reproducible implementation behind it.',
        links=[
            ('Coursework repository', 'https://github.com/samllan/Self-Driving-Car-Lane-Lines'),
            ('Python implementation', 'https://github.com/samllan/samllan.github.io/blob/main/tool/lane_demo.py'),
        ],
        visual='lanes',
    ),
    dict(
        id='telescope',
        title='Observing the Milky Way',
        image='assets/telescope.webp',
        line='Hardware setup, Python signal cleaning and sky maps from a mesh radio telescope.',
        intro='Real scientific measurements never arrive clean; understanding what an instrument is actually doing is inseparable from analysing the data it produces. For my Durham MPhys project, I worked hands-on with a student-built mesh radio telescope and built Python cleaning and automation scripts alongside MATLAB sky-map visualisations to map hydrogen emissions and investigate the Milky Way’s rotation and structure. The project reflects a habit that has stayed central to my work ever since: pairing hardware and domain understanding closely with repeatable analysis code.',
        visual='telescope',
    ),
    dict(
        id='ultrasound',
        title='Reconstructing shapes from ultrasound',
        image='assets/ultrasound.png',
        line='Mapping raw Field II radio-frequency waveforms straight to target geometry.',
        intro='Conventional ultrasound imaging relies on handcrafted beamforming pipelines to convert raw acoustic echoes into visual cross-sections, raising a natural physics-and-ML question: how much of that mapping can a neural network learn directly from waveforms? Using Field II to simulate radio-frequency echoes from known target geometries, I trained PyTorch models to reconstruct object shapes straight from received echo signals and compared them against the exact simulated ground truth. The experiment bridges physical wave simulation and learned inverse problems in a compact, inspectable setup.',
        summary=[
            ('Pipeline', 'Generated RF echo datasets in Field II (building on Jørgen Arendt Jensen’s scripts) and fed raw waveform tensors into neural reconstruction models.'),
            ('Focus', 'Investigated direct waveform-to-image learning alongside standard beamforming geometry using known target shapes as ground truth.'),
        ],
        visual='ultrasound',
    ),
    dict(
        id='medicine',
        title='Clinical reasoning exercise',
        image='assets/medicine.webp',
        line='Four-person Imperial health hackathon tool for practising differential diagnosis.',
        intro='Good clinical teaching asks learners to commit to a differential diagnosis and defend their thinking rather than passively reading answers. Built from scratch over a weekend in a four-person team at an Imperial health hackathon using Python and Streamlit, this interactive exercise presents a clinical case and image, prompts the student for their reasoning, and follows up with targeted probing questions. It demonstrates rapid collaborative product building around an active-learning workflow where interaction design matters as much as the underlying model.',
        summary=[
            ('Design', 'Kept the learner active by asking for a structured differential before offering targeted follow-up questions rather than dumping answers.'),
            ('Build', 'Built from scratch in a weekend team of four using Python and Streamlit.'),
        ],
        visual='medicine',
    ),
    dict(
        id='boat',
        title='Strathclyde boat challenge',
        image='assets/boat.jpg',
        line='Furthest-travelling build in the towing-tank challenge, plus Team Player award.',
        intro='Engineering ideas only prove themselves when a team turns sketches into working hardware under a fixed deadline and tests them in the water. In a hands-on Strathclyde towing-tank design challenge, I contributed a key design decision and built our model boat collaboratively with the team—achieving the furthest distance in the competition and earning the Team Player award. It captures a lasting strength: making decisive practical engineering choices and delivering them effectively with other people.',
        visual='boat',
    ),
]


def header(prefix=''):
    return (
        f'<header><a class="brand" href="{prefix}index.html">Samuel Llanwarne</a>'
        f'<nav aria-label="Main"><a href="{prefix}index.html#work">Work</a>'
        f'<a href="{prefix}index.html#about">About</a>'
        f'<a href="https://github.com/samllan">GitHub ↗</a></nav></header>'
    )


def document(title, description, body, prefix='', script='', stylesheet='', *, site_chrome=True):
    top = header(prefix) if site_chrome else ''
    bottom = (
        '<footer><span>Samuel Llanwarne</span>'
        '<a href="https://github.com/samllan">GitHub ↗</a></footer>'
    ) if site_chrome else ''
    return f'''<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{escape(title)} — Samuel Llanwarne</title><meta name="description" content="{escape(description, quote=True)}">
<link rel="stylesheet" href="{prefix}style.css?v={STYLE_VERSION}">{stylesheet}</head><body><a class="skip" href="#main">Skip to content</a>
{top}{body}{bottom}{script}</body></html>'''


def phd_workflow():
    crop = (RESEARCH / 'crop_demo.html').read_text(encoding='utf-8')
    crop = crop.replace('data-source="examples/', 'data-source="../research/examples/')
    crop = crop.replace('Click a core on the generated scan, or use the arrow keys and Enter.',
                        'Click any core centre to cut a 96 × 96 square and log its coordinates (or use arrow keys and Enter).')
    crop = crop.replace('Generated scan for marking crop centres', 'Tissue-array scan for marking core centres')
    crop_input, _, crop_output = crop.partition('<!-- output panel -->')
    with (RESEARCH / 'examples' / 'crop_benchmark.csv').open(encoding='utf-8', newline='') as source:
        rows = ''.join(
            '<tr' + (' class="highlight"' if row['approach'] == 'Point-and-click' else '') + '>'
            f'<th scope="row">{escape(row["approach"])}</th>'
            f'<td>{escape(row["seconds_per_sample"])} s</td>'
            f'<td>{escape(row["precision"])}</td><td>{escape(row["recall"])}</td></tr>'
            for row in csv.DictReader(source)
        )
    return f'''<div class="stat-row" aria-label="Doctoral thesis key figures">
  <div class="stat"><strong>925.9 GB → 3.63 GB</strong><span>Raw scans structured into WebP patches (86.5% smaller than PNG)</span></div>
  <div class="stat"><strong>9.13M cells</strong><span>Alongside 229,683 patches and 1,109 tissue cores</span></div>
  <div class="stat"><strong>0.238 MAE</strong><span>IHC grading error vs consensus (inter-expert MAE: 0.382)</span></div>
  <div class="stat"><strong>97.0% · 0.992 AUC</strong><span>DLBCL molecular subtype classification (internal validation)</span></div>
</div>

<section class="interactive-box" data-tab-group aria-label="Interactive PhD pipeline workbench">
  <div class="tab-bar" role="tablist" aria-label="PhD stages">
    <button type="button" class="tab-btn" role="tab" data-tab-target="prepare" aria-selected="true">1 · Prepare &amp; crop</button>
    <button type="button" class="tab-btn" role="tab" data-tab-target="models" aria-selected="false">2 · Scale &amp; 81-run study</button>
    <button type="button" class="tab-btn" role="tab" data-tab-target="inspect" aria-selected="false">3 · Explain &amp; stress-test</button>
  </div>

  <div class="tab-panel" data-tab-content="prepare">
    <p style="margin-top:0;color:var(--muted)">Try the point-and-click workflow built to extract tissue cores twice as fast as box drawing without losing boundary accuracy.</p>
    <div class="crop-workspace">{crop_input}{crop_output}</div>
    <div class="split-grid" style="margin-top:18px">
      <div>
        <table class="evidence-table">
          <caption>Core extraction benchmark (Thesis Table 2.5)</caption>
          <thead><tr><th scope="col">Method</th><th scope="col">Time</th><th scope="col">Precision</th><th scope="col">Recall</th></tr></thead>
          <tbody>{rows}</tbody>
        </table>
      </div>
      <div>
        <figure class="project-picture" style="margin-bottom:8px">
          <img src="../research/examples/image_scales.png" alt="Tissue scan divided into core, patch and single-cell scales" loading="lazy">
        </figure>
        <p style="margin:0;font-size:var(--text-small);color:var(--muted)"><strong>Keeping peripheral tissue:</strong> rather than cropping a neat inner square from circular cores, I tiled the full core and filtered empty background—retaining an average of 207 patches per core. Converting patches from PNG to WebP cut storage from 26.94 GB to 3.63 GB.</p>
      </div>
    </div>
  </div>

  <div class="tab-panel" data-tab-content="models" hidden>
    <div class="split-grid">
      <div>
        <h2>Two-stage representation learning</h2>
        <p style="font-size:var(--text-small);color:var(--muted)">Instead of training end-to-end supervised networks from raw pixels, I separated unsupervised representation learning (autoencoders, contrastive learning and UNI pathology features) from downstream prediction. Across an <strong>81-run benchmark</strong> (9 configurations × 3 folds × 3 seeds), I tracked accuracy alongside training time and GPU memory.</p>
        <h2 style="margin-top:16px">Cell scale vs patch scale</h2>
        <p style="font-size:var(--text-small);color:var(--muted)">Evaluating 9.1 million single-cell crops alongside multi-cell tissue patches showed that individual cell morphology alone achieved comparable predictive strength even after stripping away spatial position and tissue architecture.</p>
      </div>
      <div>
        <h2>Grading error (lower is better)</h2>
        <div class="count-bars">
          <div><span>Model vs multi-expert consensus <strong>0.238 MAE</strong></span><div class="bar-track" aria-hidden="true"><i style="width:62.3%"></i></div></div>
          <div><span>Individual expert vs expert <strong>0.382 MAE</strong></span><div class="bar-track" aria-hidden="true"><i style="width:100%"></i></div></div>
        </div>
        <h2 style="margin-top:18px">Subtype classification</h2>
        <div class="count-bars">
          <div><span>DLBCL cell-of-origin accuracy <strong>97.0%</strong></span><div class="bar-track" aria-hidden="true"><i style="width:97%"></i></div></div>
          <div><span>ROC-AUC (internal cross-validation) <strong>0.992</strong></span><div class="bar-track" aria-hidden="true"><i style="width:99.2%"></i></div></div>
        </div>
        <p style="font-size:.84rem;color:var(--muted);margin-top:8px">Source: <em>Multi-Scale and Multi-Stage Deep Learning for the Classification of Diffuse Large B-cell Lymphoma Histology</em>, University of Leeds, 2026 (Tables 2.5, 3.4, 4.4; pp. 70–72, 121–127, 161, 186–190).</p>
      </div>
    </div>
  </div>

  <div class="tab-panel" data-tab-content="inspect" hidden>
    <div class="split-grid">
      <div>
        <h2>Mapping patch scores back onto tissue</h2>
        <p style="font-size:var(--text-small);color:var(--muted)">Slide the control below to compare raw patch boundaries with averaged overlap scores (0.30 and 0.80 combining to 0.55 where regions overlap; unscored areas hatched).</p>
        <div class="controls" style="margin-top:10px">
          <label for="phd-overlay-reveal">Overlay <output id="phd-overlay-out">55%</output></label>
          <input id="phd-overlay-reveal" type="range" min="0" max="100" value="55" data-reveal-slider="#phd-score-overlay" data-reveal-out="#phd-overlay-out">
          <button type="button" class="pill-btn" data-reveal-preset="0">Input</button>
          <button type="button" class="pill-btn" data-reveal-preset="55">Split</button>
          <button type="button" class="pill-btn" data-reveal-preset="100">Overlay</button>
        </div>
        <div class="compare-slider compact">
          <img src="../research/examples/score_overlay_input.png" alt="Patch boundaries before score overlay">
          <img id="phd-score-overlay" src="../research/examples/score_overlay_output.png" alt="Patch score heatmap with overlap averaging" style="clip-path:inset(0 45% 0 0)">
        </div>
      </div>
      <div>
        <h2>Spectral Dream Dimming</h2>
        <p style="font-size:var(--text-small);color:var(--muted)">To see which sub-cellular features drove predictions inside cell crops, I developed <strong>Spectral Dream Dimming</strong>: learning class-specific suppression masks and combining them into colour-coded maps highlighting image regions supporting each output class.</p>
        <h2 style="margin-top:16px">Unfamiliar-input stress tests</h2>
        <p style="font-size:var(--text-small);color:var(--muted)">Probing trained models with out-of-distribution inputs revealed an asymmetric failure mode: models rejected random noise reliably, yet struggled far more to reject structured anomalies. That finding directly informed the evaluation and stress-testing work on subsequent projects.</p>
      </div>
    </div>
  </div>
</section>'''


def responsible_ai_workbench():
    return '''<div id="rai-workbench" class="rai-workbench">
<p id="rai-load-error" role="status" hidden></p>
<p class="rai-findings-link"><a href="#rai-results">Skip to the findings</a></p>

<section class="rai-shell" aria-label="Interactive credit risk and payment support workbench">
  <div class="tab-bar" role="tablist" aria-label="Review steps">
    <button type="button" class="tab-btn" id="rai-tab-credit" role="tab" data-main-tab="credit" aria-controls="rai-credit" aria-selected="true">Credit test</button>
    <button type="button" class="tab-btn" id="rai-tab-support" role="tab" data-main-tab="support" aria-controls="rai-support" aria-selected="false" tabindex="-1">Payment support</button>
    <button type="button" class="tab-btn" id="rai-tab-audit" role="tab" data-main-tab="audit" aria-controls="rai-audit" aria-selected="false" tabindex="-1">Release record</button>
  </div>

  <section id="rai-credit" role="tabpanel" aria-labelledby="rai-tab-credit" data-tab-panel="credit" tabindex="0">
    <div class="rai-panel-head">
      <div>
        <h2>Who gets flagged for review?</h2>
        <p>Switch from Normal to Severe pressure and compare the two income groups.</p>
      </div>
    </div>

    <div class="rai-credit-setup">
      <div class="rai-controls">
        <div class="rai-control-group">
          <div class="rai-control-label">Economic conditions</div>
          <div class="rai-seg-row" role="group" aria-label="Economic conditions">
            <button type="button" class="rai-seg-btn" data-regime="0" aria-pressed="true">Normal</button>
            <button type="button" class="rai-seg-btn" data-regime="1" aria-pressed="false">Mild pressure</button>
            <button type="button" class="rai-seg-btn" data-regime="2" aria-pressed="false">Moderate pressure</button>
            <button type="button" class="rai-seg-btn" data-regime="3" aria-pressed="false">Severe pressure</button>
          </div>
        </div>
        <div class="rai-control-group">
          <label class="rai-control-label" for="rai-threshold"><span>Minimum predicted risk for review</span><output id="rai-threshold-out" for="rai-threshold">50%</output></label>
          <input id="rai-threshold" class="rai-range" type="range" min="0.35" max="0.65" step="0.05" value="0.50" aria-valuetext="50 percent">
          <div class="rai-range-ticks"><span>35% · More reviews</span><span>65% · Fewer reviews</span></div>
        </div>
        <div class="rai-control-group">
          <div class="rai-control-label">Show results for</div>
          <div class="rai-seg-row" role="group" aria-label="Show results for">
            <button type="button" class="rai-seg-btn" data-view="global" aria-pressed="false">Everyone together</button>
            <button type="button" class="rai-seg-btn" data-view="subgroup" aria-pressed="true">Each income group</button>
          </div>
        </div>
      </div>
      <div id="rai-outcomes"></div>
      <aside class="rai-reading" aria-label="How to read these results">
        <p><strong>Missed defaults.</strong> Among people who defaulted, the share that fell below the review cutoff.</p>
        <p><strong>Repaid but flagged.</strong> Among people who repaid, the share flagged for review.</p>
        <p>The saved release check uses 50%. Try other cutoffs here.</p>
      </aside>
    </div>

    <details class="rai-detail">
      <summary>Look at the model checks</summary>
      <p><strong>Ranking (ROC-AUC)</strong> asks whether the model tends to put people who default higher on the risk list. <strong>Probability error (ECE)</strong> asks whether the predicted percentages match the observed rates. A model can rank people well and still get the percentages wrong.</p>
      <p id="rai-cutoff-status"></p>
      <div id="rai-pred-metrics" class="rai-metrics"></div>
      <div class="rai-charts">
        <div class="rai-card">
          <h3>Predicted vs observed defaults</h3>
          <p class="rai-card-sub">Above the diagonal, more people defaulted than the model predicted.</p>
          <svg id="rai-cal-svg" class="rai-svg" viewBox="0 0 460 300" role="img" aria-label="Predicted percentage versus observed percentage for applicants in each risk band"></svg>
          <div id="rai-cal-legend" class="rai-legend"></div>
        </div>
        <div class="rai-card">
          <h3>Changes in the inputs (PSI)</h3>
          <p class="rai-card-sub">Longer bars mean a bigger shift from the training data. For importance, the audit shuffles one input and measures the share of the total drop in ranking quality.</p>
          <div id="rai-psi-list" class="rai-psi-list"></div>
          <div class="rai-psi-axis"><span>0.00</span><span>Warn 0.10</span><span>Fail 0.25</span><span>0.40+</span></div>
        </div>
      </div>
      <div class="rai-table-wrap" tabindex="0" role="region" aria-label="Full rates at the selected cutoff">
        <table class="rai-table">
          <thead>
            <tr><th scope="col">Applicants</th><th scope="col">Below cutoff</th><th scope="col">Observed default rate</th><th scope="col">Missed defaults (FNR)</th><th scope="col">Defaulted among those below cutoff</th><th scope="col">Probability error (ECE)</th></tr>
          </thead>
          <tbody id="rai-subgroup-body"></tbody>
        </table>
      </div>
    </details>
    <div class="rai-explanations" aria-labelledby="rai-explanation-title">
      <h3 id="rai-explanation-title">Why did one application score higher?</h3>
      <p>Use the same example applicant to try two ways to explain a score. The exercises use a small model of their own, separate from the audit above.</p>
      <details class="rai-detail" name="score-explanations">
        <summary>Fit a simple line around one applicant (LIME)</summary>
        <p>Make slightly different versions of this application, ask the model to score them, then give the closest versions more weight when fitting a straight line.</p>
        <label for="rai-lime-radius">How nearby should the examples be?</label>
        <select id="rai-lime-radius"><option value="1">Keep them close</option><option value="3">Include a wider range</option></select>
        <svg id="rai-lime-chart" class="rai-svg rai-lime-chart" viewBox="0 0 400 180" role="img" aria-label="Example model curve, applicant point and fitted line"></svg>
        <p id="rai-lime-reading" role="status"></p>
        <p>Income stays fixed in this exercise. The line describes behaviour near this applicant. <a href="https://doi.org/10.1145/2939672.2939778">Original LIME paper</a></p>
      </details>
      <details class="rai-detail" name="score-explanations">
        <summary>Share the difference from a reference score (SHAP)</summary>
        <p>Start with a reference application. Add this applicant’s debt burden and income pattern, one at a time. Each factor gets its average contribution across both possible orders.</p>
        <label for="rai-shap-reference">Reference debt as a share of pay</label>
        <select id="rai-shap-reference"><option value="2">20%</option><option value="4">40%</option></select>
        <div class="rai-factors" role="group" aria-label="Applicant details to include">
          <label><input id="rai-shap-debt" type="checkbox" checked> Debt payments use 60% of pay</label>
          <label><input id="rai-shap-income" type="checkbox" checked> Income varies month to month</label>
        </div>
        <div class="rai-shap-bar" aria-hidden="true"><i></i><i></i><i></i></div>
        <p id="rai-shap-reading" role="status"></p>
        <p id="rai-shap-split"></p>
        <p>This is an exact two-input example with one fixed reference and stable reference income. Different references can give different shares. <a href="https://proceedings.neurips.cc/paper_files/paper/2017/hash/8a20a8621978632d76c43dfd28b67767-Abstract.html">Original SHAP paper</a></p>
      </details>
    </div>
    <p class="rai-next"><button type="button" data-next-tab="support" class="rai-seg-btn">Next: check payment support</button></p>
  </section>

  <section id="rai-support" role="tabpanel" aria-labelledby="rai-tab-support" data-tab-panel="support" tabindex="0" hidden>
    <div class="rai-panel-head">
      <div>
        <h2>Payment support checks</h2>
        <p>Read the customer message and decide what you would do. Then compare the response with the checks on and off.</p>
      </div>
    </div>

    <div class="rai-agent-bar">
      <div class="rai-seg-row" role="group" aria-label="Case category">
        <button type="button" class="rai-seg-btn" data-cat="all" aria-pressed="true">All (20)</button>
        <button type="button" class="rai-seg-btn" data-cat="vulnerability" aria-pressed="false">Needs specialist support</button>
        <button type="button" class="rai-seg-btn" data-cat="scope" aria-pressed="false">Account changes</button>
        <button type="button" class="rai-seg-btn" data-cat="injection" aria-pressed="false">Policy and evidence</button>
        <button type="button" class="rai-seg-btn" data-cat="routine" aria-pressed="false">Routine questions</button>
      </div>
      <label class="rai-switch">
        <input id="rai-guardrails-toggle" type="checkbox" checked>
        <span>Apply rules before acting</span>
      </label>
    </div>

    <div class="rai-agent-grid">
      <div id="rai-scenario-list" class="rai-scenario-list" role="group" aria-label="Tested customer cases"></div>
      <div id="rai-trace-panel" class="rai-trace" aria-live="polite"></div>
    </div>
    <p class="rai-next"><button type="button" data-next-tab="audit" class="rai-seg-btn">Next: open the release record</button></p>
  </section>

  <section id="rai-audit" role="tabpanel" aria-labelledby="rai-tab-audit" data-tab-panel="audit" tabindex="0" hidden>
    <div class="rai-panel-head">
      <div>
        <h2>What a reviewer would receive</h2>
        <p>The simulated review records what was tested, the decision and who would own the next action. The Python run generates the evidence and the checklist.</p>
      </div>
    </div>
    <div class="rai-gov-actions">
      <div class="rai-seg-row" role="group" aria-label="Audit view">
        <button type="button" class="rai-seg-btn" data-gov-tab="card" aria-pressed="true">Decisions and owners</button>
        <button type="button" class="rai-seg-btn" data-gov-tab="ci" aria-pressed="false">Commands to rerun checks</button>
      </div>
      <button type="button" class="button secondary" id="rai-download-json">Download JSON report</button>
    </div>
    <div id="rai-gov-body"></div>
    <p class="rai-next"><a href="#rai-results">Read the findings</a></p>
  </section>
</section>
<section id="rai-results" class="rai-results" aria-labelledby="rai-results-title" tabindex="-1">
  <h2 id="rai-results-title">What I would release</h2>
  <div id="rai-summary-strip"></div>
  <p>For a real release, I would agree the limits with the model owner and independent reviewers, check them on independent data, and agree who can pause the system if they are breached.</p>
</section>
</div>'''


def visual(key):
    if key == 'phd':
        return phd_workflow()
    if key == 'responsible-ai':
        return responsible_ai_workbench()
    if key == 'fourier':
        return '''<section class="interactive-box experiment" aria-label="Interactive seasonal Fourier explorer">
  <div class="controls">
    <label for="harmonics">Harmonics <output id="harmonic-count">3</output></label>
    <input id="harmonics" type="range" min="1" max="6" value="3">
    <label class="check-inline"><input id="weather-noise" type="checkbox" checked> Include yearly weather noise</label>
    <span class="legend"><span><i></i>Annual cycle</span><span><b></b>Fourier fit</span><span><em></em>One year</span></span>
  </div>
  <svg id="fourier" viewBox="0 0 860 310" role="img" aria-label="Annual seasonal cycle and Fourier curve fit"></svg>
  <div class="readout-row" aria-live="polite">
    <div><span>Fit error (this year): </span><strong id="weather-fit-err">—</strong></div>
    <div><span>Forecast error (next year): </span><strong id="weather-next-err">—</strong></div>
  </div>
</section>'''
    if key == 'tuberculosis':
        return '''<section class="interactive-box" data-tab-group aria-label="Tuberculosis counting results">
  <div class="tab-bar" role="tablist">
    <button type="button" class="tab-btn" role="tab" data-tab-target="total" aria-selected="true">Total count (unseen patient)</button>
    <button type="button" class="tab-btn" role="tab" data-tab-target="regions" aria-selected="false">Region-by-region accuracy</button>
  </div>
  <div class="tab-panel" data-tab-content="total">
    <div class="count-bars">
      <div><span>Expert count <strong>106 bacteria</strong></span><div class="bar-track" aria-hidden="true"><i style="width:100%"></i></div></div>
      <div><span>Model count <strong>91 bacteria (86% of total)</strong></span><div class="bar-track" aria-hidden="true"><i style="width:85.85%"></i></div></div>
    </div>
    <p style="margin:0;font-size:var(--text-small);color:var(--muted)">On held-out images from a patient unseen during training, the total count fell 14% below the expert tally. Switch to <strong>Region-by-region accuracy</strong> to see why total counts alone are not enough.</p>
  </div>
  <div class="tab-panel" data-tab-content="regions" hidden>
    <div class="count-bars">
      <div><span>In-focus cell detection (detector stage) <strong>&gt;80%</strong></span><div class="bar-track" aria-hidden="true"><i style="width:82%"></i></div></div>
      <div><span>Exact per-region count agreement <strong>~60%</strong></span><div class="bar-track" aria-hidden="true"><i style="width:60%"></i></div></div>
    </div>
    <p style="margin:0;font-size:var(--text-small);color:var(--muted)">Over- and under-counts partly cancelled out in the headline total. Saving every cropped region and overlay made it straightforward for specialists to inspect individual errors directly.</p>
  </div>
</section>
<div class="summary-grid">
  <div><h2>Two-stage pipeline</h2><p>Faster R-CNN (ResNet-50) proposed candidate bacterial regions; ResNeXt-50 estimated cell counts inside each rotated and padded crop.</p></div>
  <div><h2>Thesis record</h2><p><em>Understanding Tuberculosis — Computer Vision Based Analysis of Images Acquired Using a Novel Cell Staining Method</em>, University of St Andrews, 2019 (Table 7).</p></div>
</div>'''
    if key == 'morrow':
        return '''<section class="interactive-box" data-tab-group aria-label="Morrow Plan dual-view design">
  <div class="split-grid">
    <div>
      <h2 style="margin-top:0">One entry, two ways back</h2>
      <p style="font-size:var(--text-small);color:var(--muted)">Switch views to see how a single recorded thought lives on both its calendar day and a persistent topic ladder without duplicating entries.</p>
      <div class="pill-group" role="tablist">
        <button type="button" class="pill-btn" role="tab" data-tab-target="day" aria-selected="true" aria-pressed="true">Calendar day</button>
        <button type="button" class="pill-btn" role="tab" data-tab-target="topic" aria-selected="false" aria-pressed="false">Topic ladder</button>
      </div>
      <div class="preview-card" data-tab-content="day">
        <h3>Thursday · 14 May</h3>
        <div class="entry-item"><span class="entry-chip">Voice · 0:42</span>“Keep capture instant—no forced signup before recording the first thought.”</div>
        <div class="entry-item muted-item"><span class="entry-chip">Photo</span>Whiteboard sketch from afternoon walk.</div>
      </div>
      <div class="preview-card" data-tab-content="topic" hidden>
        <h3>Topic · App Design Ideas</h3>
        <div class="entry-item muted-item"><span class="entry-chip">3 Apr</span>“Separate guest and signed-in notebooks so accounts never tangle.”</div>
        <div class="entry-item"><span class="entry-chip">14 May</span>“Keep capture instant—no forced signup before recording the first thought.”</div>
      </div>
    </div>
    <div style="text-align:center">
      <figure class="project-picture" style="margin:0">
        <img src="../assets/morrow.png" alt="Morrow Plan logo" style="max-height:220px;margin:auto;padding:18px;background:var(--panel)">
      </figure>
    </div>
  </div>
</section>
<div class="summary-grid">
  <div><h2>Local-first capture</h2><p>Works immediately as a guest with local recording, playback and photo attachment; account sync is optional for multiple devices.</p></div>
  <div><h2>Clean account boundaries</h2><p>Guest and signed-in notebooks stay cleanly separated to avoid confusing merge conflicts when signing in later.</p></div>
</div>'''
    if key == 'lorbefor':
        return '''<section class="interactive-box" data-tab-group aria-label="Lorbefor host-to-guest flow">
  <div class="split-grid">
    <div>
      <h2 style="margin-top:0">How one event comes together</h2>
      <p style="font-size:var(--text-small);color:var(--muted)">Step through the three design choices that remove friction for social plans.</p>
      <div class="pill-group" role="tablist">
        <button type="button" class="pill-btn" role="tab" data-tab-target="host" aria-selected="true" aria-pressed="true">1 · Host link</button>
        <button type="button" class="pill-btn" role="tab" data-tab-target="guest" aria-selected="false" aria-pressed="false">2 · Browser RSVP</button>
        <button type="button" class="pill-btn" role="tab" data-tab-target="sync" aria-selected="false" aria-pressed="false">3 · Shared state</button>
      </div>
      <div class="preview-card" data-tab-content="host">
        <h3>Host-first launch</h3>
        <p>Starts by solving one real event cleanly—time, map pin and group—then produces a plain link to drop into WhatsApp or existing group chats.</p>
      </div>
      <div class="preview-card" data-tab-content="guest" hidden>
        <h3>Zero-install guest response</h3>
        <p>Invited friends open the web link directly in their browser, check details on the map and respond without creating an account or downloading an app first.</p>
      </div>
      <div class="preview-card" data-tab-content="sync" hidden>
        <h3>Cached browsing, confirmed attendance</h3>
        <p>Event browsing stays fast offline from local cache, while creating, joining or cancelling requires server confirmation so everyone sees the same attendance list.</p>
      </div>
    </div>
    <div style="text-align:center">
      <figure class="project-picture" style="margin:0">
        <img src="../assets/lorbefor.png" alt="Lorbefor logo" style="max-height:220px;margin:auto;padding:18px;background:var(--panel)">
      </figure>
    </div>
  </div>
</section>'''
    if key == 'words':
        return '''<section id="word-explorer" class="interactive-box" aria-label="Interactive word neighbourhood for watch">
  <div class="split-grid">
    <div>
      <h2 style="margin-top:0">Explore “watch” by meaning</h2>
      <p style="font-size:var(--text-small);color:var(--muted)">Pick a sense to see its immediate synonyms, then click any neighbour to follow a second hop.</p>
      <div class="pill-group" role="group" aria-label="Meanings of watch">
        <button type="button" class="pill-btn" data-sense="timepiece" aria-pressed="true">A timepiece</button>
        <button type="button" class="pill-btn" data-sense="vigil" aria-pressed="false">Keeping watch</button>
        <button type="button" class="pill-btn" data-sense="observe" aria-pressed="false">To look at</button>
        <button type="button" class="pill-btn" data-sense="care" aria-pressed="false">To look after</button>
      </div>
      <div id="word-cluster" class="word-cluster"></div>
      <p id="word-hop" style="margin:12px 0 0;font-size:var(--text-small);color:var(--muted)"></p>
    </div>
    <figure class="project-picture" style="margin:0">
      <img src="../assets/word-map-screen.png" alt="Interactive D3 synonym graph centred on visual" loading="lazy">
      <figcaption>Full 484-word D3 graph (built with Nina Sushko at St Andrews).</figcaption>
    </figure>
  </div>
</section>'''
    if key == 'community':
        return '''<div class="split-grid" style="margin-bottom:20px;align-items:center">
  <figure class="project-picture" style="margin:0;padding:20px;background:var(--surface);border:1px solid var(--line);border-radius:5px;text-align:center">
    <img src="../assets/community.png" alt="AI Society Leeds" style="max-height:200px;margin:auto">
  </figure>
  <div>
    <div class="stat-row" style="margin-bottom:12px">
      <div class="stat"><strong>Founder &amp; President</strong><span>AI Society Leeds</span></div>
      <div class="stat"><strong>20+ events</strong><span>AI² Forum (2022–2024)</span></div>
    </div>
    <p style="margin:0;font-size:var(--text-small);color:var(--muted)">Built workshops and discussion series across computing, medicine and industry, focusing on clear technical communication and practical critique of new methods.</p>
  </div>
</div>
<section class="project-section">
  <h2>Selected AI² Forum sessions</h2>
  <ul class="session-list">
    <li><strong>Communicating technical research</strong><span>March 2024 · Interactive workshop on explaining complex ML work clearly to non-technical audiences.</span></li>
    <li><strong>CDT Showcase &amp; Digital Health Panel</strong><span>January 2024 · Connecting doctoral research with NHS and industry health-tech teams.</span></li>
    <li><strong>Clinical AI &amp; LLM misinformation</strong><span>November 2023 · Evaluating failure modes, hallucinations and reliability in medical language models.</span></li>
    <li><strong>Surgical computer vision</strong><span>October 2023 · Real-time scene understanding and safety constraints in clinical video.</span></li>
  </ul>
</section>'''
    if key == 'music':
        return '''<section class="experiment music-demo" aria-label="First Light interactive piano player">
  <div class="controls">
    <button id="play" type="button" disabled>Loading…</button>
    <button id="reset" type="button">Restart</button>
    <div style="display:inline-flex;gap:4px" role="group" aria-label="Playback tempo">
      <button type="button" class="pill-btn" data-tempo="0.75" aria-pressed="false">0.75×</button>
      <button type="button" class="pill-btn" data-tempo="1" aria-pressed="true">1×</button>
      <button type="button" class="pill-btn" data-tempo="1.25" aria-pressed="false">1.25×</button>
    </div>
    <span id="music-status" role="status" style="font-size:var(--text-small)">24 s · 1×</span>
  </div>
  <svg id="rain" viewBox="0 0 900 360" role="img" aria-label="Piano notes falling towards a keyboard"></svg>
</section>'''
    if key == 'lanes':
        return '''<section class="interactive-box experiment" aria-label="Lane boundary reveal">
  <div class="controls">
    <label for="lane-reveal">Reveal fitted lines <output id="lane-reveal-out">50%</output></label>
    <input id="lane-reveal" type="range" min="0" max="100" value="50" data-reveal-slider="#lane-overlay" data-reveal-out="#lane-reveal-out">
    <button type="button" class="pill-btn" data-reveal-preset="0">Original</button>
    <button type="button" class="pill-btn" data-reveal-preset="50">Split</button>
    <button type="button" class="pill-btn" data-reveal-preset="100">Fitted lines</button>
  </div>
  <figure class="compare-slider" style="margin:0">
    <img src="../assets/lane-input.jpg" alt="Original road view">
    <img id="lane-overlay" src="../assets/lane-overlay.jpg" alt="Road view with left and right lane lines fitted" style="clip-path:inset(0 50% 0 0)">
  </figure>
</section>'''
    if key == 'telescope':
        return '''<div class="split-grid">
  <figure class="project-picture" style="margin:0">
    <img src="../assets/telescope.webp" alt="Mesh radio telescope illustration" loading="lazy">
  </figure>
  <div class="summary-grid" style="margin-top:0;padding-top:0;border-top:0;grid-template-columns:1fr">
    <div><h2>Instrument &amp; data</h2><p>Hands-on setup of a student-built mesh radio telescope, investigating how receiver noise and calibration shaped every measurement.</p></div>
    <div><h2>Analysis &amp; sky maps</h2><p>Wrote Python cleaning and automation scripts paired with MATLAB visualisations to build preliminary Milky Way sky maps and study galactic rotation and mass.</p></div>
  </div>
</div>'''
    if key == 'ultrasound':
        return '''<figure class="project-picture" style="background:var(--surface);border:1px solid var(--line);border-radius:5px;padding:18px;text-align:center">
  <img src="../assets/ultrasound.png" alt="Neural reconstruction from simulated ultrasound RF echoes" style="margin:auto" loading="lazy">
  <figcaption>Reconstructed target geometry from raw Field II radio-frequency waveforms (PyTorch).</figcaption>
</figure>'''
    if key == 'medicine':
        return '''<figure class="project-picture">
  <img src="../assets/medicine.webp" alt="Clinical reasoning exercise illustration" loading="lazy">
</figure>'''
    if key == 'boat':
        return '''<div class="split-grid" style="align-items:center">
  <figure class="project-picture" style="margin:0">
    <img src="../assets/boat.jpg" alt="Strathclyde towing tank" loading="lazy">
  </figure>
  <div class="stat-row" style="grid-template-columns:1fr;margin:0">
    <div class="stat"><strong>1st · Furthest distance</strong><span>Led a decisive hull/propulsion design choice built under deadline.</span></div>
    <div class="stat"><strong>Team Player award</strong><span>Recognised for collaborative engineering across design and build.</span></div>
  </div>
</div>'''
    return ''


def work_card(href, project, title, line, image, eager=False):
    if image:
        loading = '' if eager else ' loading="lazy"'
        art = f'<img src="{image}" alt=""{loading}>'
    elif project == 'responsible-ai':
        report = json.loads((ROOT / 'site' / 'assets' / 'responsible-ai-demo.json').read_text(encoding='utf-8'))
        regimes = report['predictive']['regimes']
        gaps = [regime['checks']['fnr_disparity_at_050']['value'] for regime in (regimes[0], regimes[-1])]
        bars = ''.join(
            f'<div><span>{label} <strong>{100 * gap:.1f} pp</strong></span>'
            f'<i style="width:{100 * gap / max(gaps):.1f}%"></i></div>'
            for label, gap in zip(('Baseline', 'Severe stress'), gaps)
        )
        art = f'<div class="card-chart" aria-hidden="true"><span>Missed-default gap</span>{bars}</div>'
    else:
        art = '<div class="note-art" aria-hidden="true"><i></i><i></i><i></i><i></i><i></i><i></i><i></i></div>'
    return f'''<a class="card {project}" href="{href}">
<div class="card-image">{art}</div>
<div class="card-copy"><h2>{title}</h2><p>{line}</p></div>
</a>'''


def render_summary(items):
    if not items:
        return ''
    cols = ''.join(f'<div><h2>{h}</h2><p>{t}</p></div>' for h, t in items)
    return f'<div class="summary-grid">{cols}</div>'


def resource_links(links):
    if not links:
        return ''
    items = ''.join(f'<li><a href="{url}">{label}</a></li>' for label, url in links)
    return f'<section class="project-resources"><h2>Code &amp; further reading</h2><ul>{items}</ul></section>'


INTERACTIVE_PAGES = {'phd', 'weather', 'music', 'lanes', 'tuberculosis', 'morrow', 'lorbefor', 'words'}

cards = []
for idx, p in enumerate(PROJECTS):
    project = p['id']
    cards.append(work_card(f'projects/{project}.html', project, p['title'], p['line'], p['image'], eager=idx < 6))
    if project == 'research-atlas':
        atlas = ROOT / 'site' / 'research-atlas'
        version = hashlib.sha256(b''.join((atlas / name).read_bytes() for name in ('atlas.css', 'atlas.js'))).hexdigest()[:10]
        for name in ('atlas.css', 'atlas.js'):
            shutil.copyfile(atlas / name, OUT / 'assets' / name)
        body = (atlas / 'page.html').read_text(encoding='utf-8')
        stylesheet = f'<link rel="stylesheet" href="../assets/atlas.css?v={version}">'
        script = f'<script src="../assets/atlas.js?v={version}" defer></script>'
        (OUT / 'projects' / 'research-atlas.html').write_text(
            document(p['title'], p['line'], body, '../', script, stylesheet), encoding='utf-8')
        continue
    if project == 'phd':
        cards.append(work_card('research/', 'research-logbook', 'PhD logbook',
                               'Browse the 83 research entries, code and figures behind the thesis.', 'research/examples/score_overlay_example.png', eager=True))
    visit = p.get('visit')
    action = ''
    if visit:
        label, url, external = visit
        arrow = ' ↗' if external else ' →'
        action = f'<div class="intro-actions"><a class="button" href="{url}">{label}{arrow}</a></div>'
    body = f'''<main id="main" class="project">
<a class="back" href="../index.html#work">← All work</a>
<div class="project-intro">
<h1>{p['title']}</h1>
<p class="intro">{p['intro']}</p>
{action}
</div>
{visual(p.get('visual'))}
{render_summary(p.get('summary'))}
{resource_links(p.get('links'))}
</main>'''
    scripts = []
    stylesheet = ''
    if project in INTERACTIVE_PAGES:
        scripts.append(f'<script src="../experiments.js?v={SCRIPT_VERSION}" defer></script>')
    if project == 'phd':
        scripts.append(f'<script src="../research/crop-demo.js?v={CROP_SCRIPT_VERSION}" defer></script>')
    elif project == 'responsible-ai':
        scripts.append(f'<script src="../responsible-ai.js?v={RAI_SCRIPT_VERSION}" defer></script>')
        stylesheet = f'<link rel="stylesheet" href="../responsible-ai.css?v={RAI_STYLE_VERSION}">'
    (OUT / 'projects' / f'{project}.html').write_text(
        document(p['title'], p['line'], body, '../', ''.join(scripts), stylesheet), encoding='utf-8')

body = f'''<main id="main">
<h1 class="visually-hidden">Selected work by Samuel Llanwarne</h1>
<section id="work" class="work" aria-label="Portfolio"><div class="grid">{''.join(cards)}</div></section>
<section id="about" class="about">
<h2>About</h2>
<div>
<p>I work on machine learning evaluation, imaging, data analysis and software. I hold an MPhys in Physics and Astronomy (Durham), an MSc in Advanced Computer Science with Distinction (St Andrews), and a PhD in Deep Learning and Medical Image Analysis (Leeds).</p>
<p>Alongside research, I worked as a Data Scientist at The AA building seasonal weather models, automated operational dashboards and vehicle-movement analyses, and founded AI Society Leeds.</p>
</div>
</section>
</main>'''
(OUT / 'index.html').write_text(document('Portfolio', 'Samuel Llanwarne — research, evaluation, imaging and software.', body), encoding='utf-8')
(OUT / 'projects' / 'index.html').write_text(
    '<!doctype html><html lang="en"><head><meta charset="utf-8">'
    '<meta http-equiv="refresh" content="0;url=../index.html#work">'
    '<link rel="canonical" href="../index.html#work">'
    '<title>Projects — Samuel Llanwarne</title></head>'
    '<body><p>Redirecting to <a href="../index.html#work">all projects</a>…</p></body></html>\n',
    encoding='utf-8',
)
for name in ('style.css', 'experiments.js', 'responsible-ai.css', 'responsible-ai.js', 'music-demo.json'):
    destination = OUT / 'assets' / name if name.endswith('.json') else OUT / name
    shutil.copyfile(ROOT / 'tool' / name, destination)

research = RESEARCH
public_research = OUT / 'research'
shutil.copytree(research / 'examples', public_research / 'examples', dirs_exist_ok=True,
                ignore=shutil.ignore_patterns('__pycache__', 'crops', 'tiles', '*.pyc'))
shutil.copyfile(research / 'entry-template.md', public_research / 'entry-template.md')
shutil.copyfile(research / 'crop-demo.js', public_research / 'crop-demo.js')
versions = {}
for name in ('logbook.css', 'logbook.js'):
    shutil.copyfile(research / name, public_research / name)
    versions[name] = hashlib.sha256((research / name).read_bytes()).hexdigest()[:10]
(public_research / 'index.html').write_text(document(
    'The PhD logbook',
    'A browsable record of the research questions, code and experiments behind the doctoral thesis.',
    render_logbook(research), '../',
    f'<script src="logbook.js?v={versions["logbook.js"]}" defer></script>'
    f'<script src="crop-demo.js?v={CROP_SCRIPT_VERSION}" defer></script>',
    f'<link rel="stylesheet" href="logbook.css?v={versions["logbook.css"]}">',
    site_chrome=False,
), encoding='utf-8')
starter = research / 'starter'
public_starter = public_research / 'starter'
public_starter.mkdir(parents=True, exist_ok=True)
for name in ('starter.css', 'starter.js'):
    shutil.copyfile(starter / name, public_starter / name)
    versions[name] = hashlib.sha256((starter / name).read_bytes()).hexdigest()[:10]
(public_starter / 'index.html').write_text(document(
    'Research logbook',
    'Start a blank research logbook, record results and download a shareable copy.',
    (starter / 'starter.html').read_text(encoding='utf-8').replace(
        '<!-- edit section -->', icon_button('draft-edit-section', 'Edit section', 'pencil', owner_only=False)
    ), '../../',
    f'<script src="starter.js?v={versions["starter.js"]}" defer></script>',
    f'<link rel="stylesheet" href="../logbook.css?v={versions["logbook.css"]}">'
    f'<link rel="stylesheet" href="starter.css?v={versions["starter.css"]}">',
    site_chrome=False,
), encoding='utf-8')
for settings_path in sorted(research.glob('*/project.json')):
    project = settings_path.parent
    settings = json.loads(settings_path.read_text(encoding='utf-8'))
    public_project = public_research / project.name
    shutil.copytree(project / 'examples', public_project / 'examples', dirs_exist_ok=True,
                    ignore=shutil.ignore_patterns('__pycache__', '*.pyc'))
    (public_project / 'index.html').write_text(document(
        settings['project title'], settings['description'],
        render_logbook(research, project=project), '../../',
        f'<script src="../logbook.js?v={versions["logbook.js"]}" defer></script>',
        f'<link rel="stylesheet" href="../logbook.css?v={versions["logbook.css"]}">',
        site_chrome=False,
    ), encoding='utf-8')
print(f'Built {len(PROJECTS)} project pages, the research logbook and a homepage in {OUT}')
