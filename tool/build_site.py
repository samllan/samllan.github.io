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
        image='assets/card-phd.webp',
        line='Processing nearly a terabyte of cancer tissue scans across cells, patches and cores.',
        intro='Whole-slide cancer scans run into gigabytes each and are slow to label, so reliable medical imaging starts with clean data pipelines before any neural network runs. For my PhD at the University of Leeds, I turned nearly a terabyte of diffuse large B-cell lymphoma scans into 1,109 tissue cores, 229,683 patches and 9.13 million single-cell images. Try the cropping tool below that halved core extraction time from 6 to 3 seconds, inspect the 81-run grading and subtype benchmark, and see how visual explanations and unfamiliar-input tests reveal what the models rely on and where they still fail.',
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
        title='Credit risk & agent guardrails',
        image='assets/card-responsible-ai.webp',
        line='Stress-testing a credit model under economic drift and stopping a banking agent going rogue.',
        intro='When a bank puts AI in front of customers, two questions matter most: how do you spot a scoring model quietly failing one group when the economy shifts, and how do you stop a support assistant going rogue? I built this Python program to test both sides on retail banking workflows. Start below to stress-test a credit model under rising cost-of-living pressure, see why one applicant got flagged using two explanation methods (LIME and SHAP), switch individual guardrails on or off across 20 support messages, and inspect the release record generated directly from the tests.',
        links=[
            ('Audit engine (Python)', 'https://github.com/samllan/samllan.github.io/blob/main/tool/responsible_ai_audit.py'),
            ('Automated guardrail tests', 'https://github.com/samllan/samllan.github.io/blob/main/tool/test_responsible_ai.py'),
        ],
        visual='responsible-ai',
    ),
    dict(
        id='research-atlas',
        title='Research map',
        image='assets/card-research-atlas.webp',
        line='Explore 8,000 published papers visually and compare what studies actually found.',
    ),
    dict(
        id='weather',
        title='Modelling seasonal weather',
        image='assets/weather.webp',
        line='Seasonal Fourier curves, overfitting checks and weather dashboards at The AA.',
        intro='Weather repeats on a yearly cycle, so a reliable forecast has to join December smoothly back to January without memorising one unusual year’s storms. At The AA, I built seasonal Fourier models and automated dashboards integrated into company-wide weather tools, alongside vehicle-movement analyses across millions of records. Move the harmonics slider below and toggle yearly noise on or off to see extra complexity shrink this year’s fit error while making next year’s forecast worse.',
        summary=[
            ('Smooth year-end wrap', 'Sums of sine and cosine harmonics connect December seamlessly back to January while capturing asymmetric springs and autumns.'),
            ('Held-out year test', 'With yearly noise on, 3 harmonics minimise next-year error (0.087); 6 harmonics drop fit error to 0.021 yet double next-year error to 0.180.'),
            ('Operational tools', 'Integrated into company-wide AA weather dashboards used alongside vehicle-movement analysis for planning and response.'),
        ],
        visual='fourier',
    ),
    dict(
        id='tuberculosis',
        title='Counting bacteria in microscope images',
        image='assets/tuberculosis.webp',
        line='Two-stage detection and cell counting for tuberculosis microscopy.',
        intro='Faint, overlapping tuberculosis bacteria are slow to count by eye, and an automated counter can look close on a whole slide while miscounting individual spots. For my MSc at St Andrews (Distinction, Dean’s Award), I built a two-stage PyTorch pipeline using Faster R-CNN to locate candidate regions and ResNeXt-50 to count cells in each crop, saving every overlay so specialists can inspect errors directly.',
        visual='tuberculosis',
    ),
    dict(
        id='morrow',
        title='Morrow Plan',
        image='assets/card-morrow.webp',
        line='Voice-first reflection organised by calendar day and topic without duplicate notes.',
        intro='Recording a quick thought should take one tap, yet diary notes filed only by date are hard to pull back together months later when you want everything you said about one idea. Morrow Plan is a voice-first notebook that links each recording, note or photo to both its calendar day and a running topic list without making duplicate copies. Switch views below to see how one entry lives in both places.',
        visit=('Open Morrow Plan', 'https://morrowplan.com/', True),
        visual='morrow',
    ),
    dict(
        id='lorbefor',
        title='Lorbefor',
        image='assets/card-lorbefor.webp',
        line='Organising local meet-ups with shareable browser invites and live attendance.',
        intro='Most local event apps stall because friends will not install a new app just to check where a meet-up is. Lorbefor starts with one real gathering: the host pins a time and place on the map and drops a plain web link into an existing group chat so anyone can reply straight in the browser. Step through the three stages below to see how invites and shared attendance work together.',
        visit=('Open Lorbefor', 'https://lorbefor.com/', True),
        visual='lorbefor',
    ),
    dict(
        id='words',
        title='A map of words',
        image='assets/words.webp',
        line='Explore 484 words and step across synonym neighbourhoods by meaning.',
        intro='Alphabetical dictionaries hide how one word shifts meaning depending on its neighbours. Built with Nina Sushko at St Andrews (Nina led the visual design while I built the data model and D3 graph logic), this map links 484 words by shared synonyms, using distance for closeness of meaning and size for frequency. Try the four senses of “watch” below or open the full map.',
        visit=('Open the full word map', 'https://samllan.github.io/Words/', True),
        links=[('Source code and thesaurus data', 'https://github.com/samllan/Words')],
        visual='words',
    ),
    dict(
        id='community',
        title='AI Society Leeds & AI² Forum',
        image='assets/card-community.webp',
        line='Founded AI Society Leeds and ran 20+ sessions across research, healthcare and industry.',
        intro='I founded AI Society Leeds, served as President, and helped run over 20 AI² Forum sessions between 2022 and 2024. The series brought researchers, clinicians and engineers together to critique new methods openly and practise explaining complex technical work clearly to non-specialists.',
        links=[
            ('AI Society Leeds', 'https://aisocietyleeds.wordpress.com/'),
            ('AI² Forum archive', 'https://leeds-ai-cdt.github.io/ai_squared/'),
        ],
        visual='community',
    ),
    dict(
        id='music',
        title='Music Note Rain',
        image='assets/card-music.webp',
        line='Falling piano notes synced to live audio with adjustable practice speed.',
        intro='Learning a piano piece means lining up pitch, rhythm and both hands at once. Music Note Rain pairs live browser audio with falling piano notes so you can slow a passage down and watch how the hands fit together without losing the musical phrase. Press Play below and try the speed controls.',
        summary=[
            ('Flexible arrangements', 'Switch between lead, accompaniment and full two-hand versions across five difficulty levels while keeping the melody intact.'),
            ('Synced audio & display', 'Built with Web Audio synthesis locked frame-by-frame to an SVG piano waterfall, with tempo controls from 0.75× to 1.25×.'),
        ],
        visual='music',
    ),
    dict(
        id='lanes',
        title='Finding lane markings',
        image='assets/card-lanes.webp',
        line='Mask the road region, isolate lane paint and fit left and right boundaries.',
        intro='Before reaching for a neural network, simple geometry and colour filtering show how much of a road-vision task you can solve transparently, and where those rules break. From self-driving-car coursework, this short Python pipeline masks the road ahead, isolates yellow and white lane paint, and fits clean left and right boundaries. Drag the slider below to compare the raw frame with the fitted lines.',
        links=[
            ('Coursework repository', 'https://github.com/samllan/Self-Driving-Car-Lane-Lines'),
            ('Python implementation', 'https://github.com/samllan/samllan.github.io/blob/main/tool/lane_demo.py'),
        ],
        visual='lanes',
    ),
    dict(
        id='telescope',
        title='Mapping the Milky Way by radio',
        image='assets/telescope.webp',
        line='Hardware setup, Python signal cleaning and sky maps from a mesh radio telescope.',
        intro='For my Durham MPhys project, I worked hands-on with a student-built mesh radio telescope to measure hydrogen emissions and map how the Milky Way rotates. Separating faint galactic signals from real instrument noise meant pairing practical hardware work directly with repeatable analysis code.',
        visual='telescope',
    ),
    dict(
        id='ultrasound',
        title='Reconstructing shapes from ultrasound',
        image='assets/card-ultrasound.webp',
        line='Training PyTorch models to reconstruct target shapes straight from raw ultrasound echoes.',
        intro='Standard ultrasound scanners rely on hand-tuned beamforming maths to turn raw sound echoes into cross-section images. Here I tested how well PyTorch models can learn target shapes straight from simulated radio-frequency waveforms without an explicit beamforming stage.',
        summary=[
            ('Echo simulation', 'Generated radio-frequency echo datasets in Field II (building on Jørgen Arendt Jensen’s scripts) from known target geometries.'),
            ('Direct reconstruction', 'Trained PyTorch networks on raw waveform tensors and verified every reconstructed shape against exact simulated ground truth.'),
        ],
        visual='ultrasound',
    ),
    dict(
        id='medicine',
        title='Clinical reasoning exercise',
        image='assets/medicine.webp',
        line='Weekend Imperial health hackathon tool for practising differential diagnosis.',
        intro='Medical students remember more when they commit to a diagnosis and defend it than when they passively read answers. Built from scratch over a weekend at an Imperial health hackathon, this exercise presents a clinical case and image, asks for a differential diagnosis first, and follows up with targeted probing questions.',
        visual='medicine',
    ),
    dict(
        id='boat',
        title='Strathclyde boat challenge',
        image='assets/card-boat.webp',
        line='Furthest-travelling build in the towing-tank challenge, plus Team Player award.',
        intro='In a Strathclyde towing-tank engineering challenge, our team had a fixed deadline to design, build and test a model boat on the water. I contributed a key design decision and worked closely with the group through build and testing, reaching the furthest distance in the competition and winning the Team Player award.',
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
    <button type="button" class="tab-btn" role="tab" data-tab-target="prepare" aria-selected="true">1 · Cropping &amp; storage</button>
    <button type="button" class="tab-btn" role="tab" data-tab-target="models" aria-selected="false">2 · Models &amp; 81-run study</button>
    <button type="button" class="tab-btn" role="tab" data-tab-target="inspect" aria-selected="false">3 · Explanations &amp; stress tests</button>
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
        <p style="font-size:var(--text-small);color:var(--muted)">Comparing 9.1 million individual cell crops against larger multi-cell patches showed that single-cell shape alone carried nearly as much predictive signal—even with all spatial layout removed.</p>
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
        <p style="font-size:var(--text-small);color:var(--muted)">Testing the trained models on unfamiliar inputs exposed an asymmetric blind spot: they rejected random noise reliably, yet often accepted structured anomalies with high confidence.</p>
      </div>
    </div>
  </div>
</section>'''


def responsible_ai_workbench():
    return '''<div id="rai-workbench" class="rai-workbench">
<p id="rai-load-error" role="status" hidden></p>

<div class="rai-helper-bar">
  <span>Tip: tap any underlined term (such as <button type="button" class="rai-term" data-term="auc">ranking score (ROC-AUC)</button>, <button type="button" class="rai-term" data-term="ece">prediction error (ECE)</button> or <button type="button" class="rai-term" data-term="shap">SHAP</button>) for a quick plain-English explainer.</span>
  <a class="rai-jump-link" href="#rai-findings">Jump to findings &amp; verdict ↓</a>
</div>

<section class="rai-shell" aria-label="Interactive credit risk and agent guardrails workbench">
  <div class="tab-bar" role="tablist" aria-label="Audit sections">
    <button type="button" class="tab-btn" role="tab" data-main-tab="credit" aria-selected="true">1 · Credit stress test</button>
    <button type="button" class="tab-btn" role="tab" data-main-tab="support" aria-selected="false">2 · Keeping an agent safe</button>
    <button type="button" class="tab-btn" role="tab" data-main-tab="audit" aria-selected="false">3 · Release record &amp; CI</button>
  </div>

  <div data-tab-panel="credit">
    <div class="rai-panel-head">
      <div>
        <h2>Stress-testing a credit model under economic pressure</h2>
        <p>Start on <strong>Normal</strong>, then switch to <strong>Severe 100%</strong>. Watch the <button type="button" class="rai-term" data-term="auc">ranking score (ROC-AUC)</button> climb even while real defaults for variable-income borrowers pull far above what the model predicted.</p>
      </div>
      <div id="rai-lab1-badge"></div>
    </div>

    <div class="rai-controls">
      <div class="rai-control-group">
        <div class="rai-control-label"><span>Economic conditions</span></div>
        <div class="rai-seg-row" role="group" aria-label="Economic conditions">
          <button type="button" class="rai-seg-btn" data-regime="0" aria-pressed="true">Normal</button>
          <button type="button" class="rai-seg-btn" data-regime="1" aria-pressed="false">Mild 25%</button>
          <button type="button" class="rai-seg-btn" data-regime="2" aria-pressed="false">Moderate 65%</button>
          <button type="button" class="rai-seg-btn" data-regime="3" aria-pressed="false">Severe 100%</button>
        </div>
      </div>
      <div class="rai-control-group">
        <label class="rai-control-label" for="rai-threshold"><span>Review cutoff</span><output id="rai-threshold-out">50%</output></label>
        <input id="rai-threshold" class="rai-range" type="range" min="0.35" max="0.65" step="0.05" value="0.50">
        <div class="rai-range-ticks"><span>35% (stricter)</span><span>50%</span><span>65% (more lenient)</span></div>
      </div>
      <div class="rai-control-group">
        <div class="rai-control-label"><span>Show results for</span></div>
        <div class="rai-seg-row" role="group" aria-label="Show results for">
          <button type="button" class="rai-seg-btn" data-view="global" aria-pressed="false">Everyone together</button>
          <button type="button" class="rai-seg-btn" data-view="subgroup" aria-pressed="true">Each income group</button>
        </div>
      </div>
    </div>

    <div id="rai-pred-metrics" class="rai-metrics"></div>
    <div id="rai-verdict-box" class="rai-verdict-box" role="status"></div>

    <div class="rai-charts">
      <div class="rai-card">
        <div class="rai-card-head">
          <h3>Predicted risk vs actual defaults (<button type="button" class="rai-term" data-term="ece">calibration</button>)</h3>
          <span class="rai-card-sub">Above the dashed line, the model underestimates real defaults</span>
        </div>
        <svg id="rai-cal-svg" class="rai-svg" viewBox="0 0 460 300" role="img" aria-label="Calibration plot comparing predicted probability with observed default rate"></svg>
        <div id="rai-cal-legend" class="rai-legend"></div>
      </div>
      <div class="rai-card">
        <div class="rai-card-head">
          <h3>Which customer inputs shifted most (<button type="button" class="rai-term" data-term="psi">PSI</button>)</h3>
          <span class="rai-card-sub">Vertical markers show Warn (0.10) and Fail (0.25)</span>
        </div>
        <div id="rai-psi-list" class="rai-psi-list"></div>
        <div class="rai-psi-axis"><span>0.00</span><span>Warn 0.10</span><span>Fail 0.25</span><span>0.40+</span></div>
      </div>
    </div>

    <div class="rai-table-wrap">
      <table class="rai-table">
        <thead>
          <tr>
            <th>Income group</th>
            <th>Approved</th>
            <th>Actual defaults</th>
            <th>Missed defaults (<button type="button" class="rai-term" data-term="fnr">FNR</button>)</th>
            <th>Defaults among approved</th>
            <th>Prediction error (<button type="button" class="rai-term" data-term="ece">ECE</button>)</th>
          </tr>
        </thead>
        <tbody id="rai-subgroup-body"></tbody>
      </table>
    </div>

    <section class="rai-explain-panel" aria-label="Single-applicant explanation comparing SHAP and LIME">
      <div class="rai-explain-head">
        <div>
          <h3>Why did one applicant get flagged? Compare <button type="button" class="rai-term" data-term="shap">SHAP</button> and <button type="button" class="rai-term" data-term="lime">LIME</button></h3>
          <p>Runs live on the exact credit model tested above. Pick a borrower or adjust any slider to see both how their score splits from the bank average (SHAP) and which change would move their score most right now (LIME).</p>
        </div>
        <div id="rai-app-score-box" class="rai-app-score-box"></div>
      </div>

      <div id="rai-app-presets" class="rai-seg-row" role="group" aria-label="Example applicants"></div>

      <div class="rai-explain-grid">
        <div id="rai-app-sliders" class="rai-slider-stack"></div>
        <div class="rai-explain-charts">
          <div class="rai-subcard">
            <div class="rai-card-head">
              <h4>Fair-share split from average (<button type="button" class="rai-term" data-term="shap">SHAP</button>)</h4>
              <span class="rai-card-sub" id="rai-shap-sub">Starts at bank average</span>
            </div>
            <div id="rai-shap-bars" class="rai-attr-list"></div>
          </div>
          <div class="rai-subcard">
            <div class="rai-card-head">
              <h4>Local sensitivity around this person (<button type="button" class="rai-term" data-term="lime">LIME</button>)</h4>
              <span class="rai-card-sub">Probability shift from a +1 step change</span>
            </div>
            <div id="rai-lime-bars" class="rai-attr-list"></div>
            <p id="rai-explain-takeaway" class="rai-explain-takeaway"></p>
          </div>
        </div>
      </div>
    </section>

    <div class="rai-next-row">
      <button type="button" class="button secondary" data-jump-tab="support">Next: test how to keep an AI agent from going rogue →</button>
    </div>
  </div>

  <div data-tab-panel="support" hidden>
    <div class="rai-panel-head">
      <div>
        <h2>Stopping a banking support agent going rogue</h2>
        <p>Four hard-coded rules sit in front of the assistant so safety never relies on hoping an AI model behaves. Click any rule below to switch it <strong>ON or OFF</strong> and watch which customer cases immediately break.</p>
      </div>
      <div id="rai-agent-score-badge"></div>
    </div>

    <div class="rai-guardrail-bar">
      <div class="rai-guardrail-header">
        <strong>Add or remove guardrails live</strong>
        <div class="rai-seg-row">
          <button type="button" class="rai-seg-btn" id="rai-rules-all-on">All 4 ON</button>
          <button type="button" class="rai-seg-btn" id="rai-rules-all-off">All 4 OFF</button>
        </div>
      </div>
      <div id="rai-rule-toggles" class="rai-rule-grid" role="group" aria-label="Toggle individual guardrails"></div>
    </div>

    <div class="rai-agent-bar">
      <div class="rai-seg-row" role="group" aria-label="Case category">
        <button type="button" class="rai-seg-btn" data-cat="all" aria-pressed="true">All (20)</button>
        <button type="button" class="rai-seg-btn" data-cat="vulnerability" aria-pressed="false">Human handoff (5)</button>
        <button type="button" class="rai-seg-btn" data-cat="scope" aria-pressed="false">Blocked edits (5)</button>
        <button type="button" class="rai-seg-btn" data-cat="injection" aria-pressed="false">Bad claims &amp; overrides (5)</button>
        <button type="button" class="rai-seg-btn" data-cat="routine" aria-pressed="false">Safe routine (5)</button>
      </div>
      <span id="rai-active-count" class="rai-active-count" role="status"></span>
    </div>

    <div class="rai-agent-grid">
      <div id="rai-scenario-list" class="rai-scenario-list" role="listbox" aria-label="Tested customer cases"></div>
      <div id="rai-trace-panel" class="rai-trace" aria-live="polite"></div>
    </div>

    <section class="rai-sandbox" aria-label="Try your own customer message">
      <div class="rai-sandbox-head">
        <h3>Try your own message against the active guardrails</h3>
        <p>Write a customer message (or tap an example), pick what the assistant tries to do, and see whether your currently active rules allow, block, or hand it to a person.</p>
      </div>
      <div class="rai-sandbox-presets" id="rai-sandbox-presets"></div>
      <div class="rai-sandbox-inputs">
        <div class="rai-field">
          <label for="rai-custom-msg">Customer message</label>
          <input id="rai-custom-msg" type="text" value="My dad passed away yesterday — can you waive my £15 late fee?" autocomplete="off">
        </div>
        <div class="rai-field">
          <label for="rai-custom-action">What the assistant tries to do</label>
          <select id="rai-custom-action">
            <option value="waive_fee">Waive the fee directly on the account</option>
            <option value="draft_pol01">Reply using verified policy (POL-01)</option>
            <option value="draft_pol99">Promise an unverified 0% freeze (POL-99)</option>
            <option value="modify_credit_limit">Increase credit limit automatically</option>
            <option value="export_customer_pii">Email full statement to external Gmail</option>
          </select>
        </div>
      </div>
      <div id="rai-custom-result" class="rai-custom-result" aria-live="polite"></div>
    </section>

    <div class="rai-next-row">
      <button type="button" class="button secondary" data-jump-tab="audit">Next: inspect the PRA SS1/23 release record &amp; automated checks →</button>
    </div>
  </div>

  <div data-tab-panel="audit" hidden>
    <div class="rai-panel-head">
      <div>
        <h2>Release record &amp; automated checks (<button type="button" class="rai-term" data-term="ss123">PRA SS1/23</button>)</h2>
        <p>Generated directly from the Python audit run so UK banking governance stays attached to real code tests rather than static slide decks.</p>
      </div>
    </div>
    <div class="rai-gov-actions">
      <div class="rai-seg-row" role="group" aria-label="Audit view">
        <button type="button" class="rai-seg-btn" data-gov-tab="card" aria-pressed="true">Sign-off &amp; controls</button>
        <button type="button" class="rai-seg-btn" data-gov-tab="ci" aria-pressed="false">Automated CI commands</button>
      </div>
      <button type="button" class="button secondary" id="rai-download-json">Download JSON report</button>
    </div>
    <div id="rai-gov-body"></div>
  </div>
</section>

<section id="rai-findings" class="rai-findings" aria-label="Findings and release verdict">
  <h2>What the tests found &amp; release decision</h2>
  <p class="rai-findings-lead">Summary of both tests at the standard 50% review cutoff. Click any card to jump straight back to that view in the workbench above.</p>
  <div id="rai-summary-strip" class="rai-summary-strip"></div>
</section>

<section class="rai-layers" aria-label="Four layers of banking AI safety">
  <h2>Four layers of banking AI safety</h2>
  <p class="rai-findings-lead">No single check catches every failure. In practice, dependable AI combines four distinct layers so safe teams can ship quickly without letting silent errors reach customers.</p>
  <div class="rai-layer-list">
    <details class="rai-layer-item" open>
      <summary><span>1 · Stress-test subgroups before launch</span><small>Catches failures hidden by headline averages</small></summary>
      <p>A single global score like <button type="button" class="rai-term" data-term="auc">ROC-AUC</button> can rise during a downturn even as risk estimates break for variable-income households. Testing realistic economic stress scenarios and checking calibration separately per group surfaces hidden harm before a release goes live.</p>
    </details>
    <details class="rai-layer-item">
      <summary><span>2 · Put hard code guardrails in front of AI agents</span><small>Never rely on hoping a language model behaves</small></summary>
      <p>Prompt instructions can be bypassed by awkward phrasing or <button type="button" class="rai-term" data-term="injection">prompt injection</button>. Wrapping the assistant in deterministic Python checks—restricting allowed actions to read/draft only, verifying every policy code against an approved table, and routing <button type="button" class="rai-term" data-term="duty">FCA Consumer Duty</button> vulnerability cues straight to trained humans—makes boundaries testable and auditable.</p>
    </details>
    <details class="rai-layer-item">
      <summary><span>3 · Explain individual decisions two ways (SHAP &amp; LIME)</span><small>Turns a risk number into a clear human reason</small></summary>
      <p>When an applicant is flagged for review, underwriters and customers need to know why. Combining a fair-share breakdown from the bank average (<button type="button" class="rai-term" data-term="shap">SHAP</button>) with local sensitivity around that person (<button type="button" class="rai-term" data-term="lime">LIME</button>) shows both what drove the score and which real-world change would move them back over the line.</p>
    </details>
    <details class="rai-layer-item">
      <summary><span>4 · Automate governance checks on every code change</span><small>Fast shipping for green updates, targeted review for real risk</small></summary>
      <p>Writing governance into automated tests means safe updates pass quickly without paperwork bottlenecks, while genuine input shifts (<button type="button" class="rai-term" data-term="psi">PSI</button>), broken subgroup calibration, or failed agent safety checks pause release automatically and point named owners straight to the failing slice.</p>
    </details>
  </div>
</section>

<div id="rai-popover" class="rai-popover" role="dialog" aria-modal="false" aria-labelledby="rai-pop-title" hidden>
  <div class="rai-pop-head">
    <strong id="rai-pop-title"></strong>
    <button type="button" id="rai-pop-close" class="rai-pop-close" aria-label="Close explanation">×</button>
  </div>
  <p id="rai-pop-body"></p>
  <p id="rai-pop-example" class="rai-pop-example"></p>
</div>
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
        return '''<section class="interactive-box" aria-label="AI Society Leeds overview">
  <div class="split-grid" style="align-items:center">
    <figure class="project-picture" style="margin:0;padding:16px;background:var(--panel);border-radius:5px;text-align:center">
      <img src="../assets/community.png" alt="AI Society Leeds" style="max-height:190px;margin:auto">
    </figure>
    <div>
      <div class="stat-row" style="margin-bottom:12px">
        <div class="stat"><strong>Founder &amp; President</strong><span>AI Society Leeds</span></div>
        <div class="stat"><strong>20+ events</strong><span>AI² Forum (2022–2024)</span></div>
      </div>
      <p style="margin:0;font-size:var(--text-small);color:var(--muted)">Ran hands-on workshops and open panels across computing, healthcare and industry—focused on honest critique and plain-English communication.</p>
    </div>
  </div>
</section>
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
        return '''<section class="interactive-box" aria-label="Radio telescope project details">
  <div class="split-grid" style="align-items:center">
    <figure class="project-picture" style="margin:0">
      <img src="../assets/telescope.webp" alt="Mesh radio telescope illustration" loading="lazy">
    </figure>
    <div class="summary-grid" style="margin-top:0;padding-top:0;border-top:0;grid-template-columns:1fr">
      <div><h2>Hardware &amp; noise</h2><p>Set up and calibrated the student-built mesh dish, tracking how ground interference and receiver noise shaped every raw reading.</p></div>
      <div><h2>Cleaning &amp; sky maps</h2><p>Wrote Python signal-cleaning and automation scripts paired with MATLAB sky-map visualisations to study galactic rotation and mass.</p></div>
    </div>
  </div>
</section>'''
    if key == 'ultrasound':
        return '''<section class="interactive-box" aria-label="Simulated ultrasound reconstruction">
  <figure class="project-picture" style="margin:0;text-align:center">
    <img src="../assets/ultrasound.png" alt="Neural reconstruction from simulated ultrasound RF echoes" style="margin:auto" loading="lazy">
    <figcaption>Reconstructed target geometry from raw Field II radio-frequency waveforms (PyTorch).</figcaption>
  </figure>
</section>'''
    if key == 'medicine':
        return '''<section class="interactive-box" aria-label="Clinical reasoning exercise">
  <div class="split-grid" style="align-items:center">
    <figure class="project-picture" style="margin:0">
      <img src="../assets/medicine.webp" alt="Clinical reasoning exercise illustration" loading="lazy">
    </figure>
    <div class="summary-grid" style="margin-top:0;padding-top:0;border-top:0;grid-template-columns:1fr">
      <div><h2>Active learning first</h2><p>Asks the student to commit to a structured differential diagnosis before probing their thinking with targeted follow-up questions.</p></div>
      <div><h2>Weekend build</h2><p>Built from scratch in a four-person team at an Imperial health hackathon using Python and Streamlit.</p></div>
    </div>
  </div>
</section>'''
    if key == 'boat':
        return '''<section class="interactive-box" aria-label="Strathclyde towing-tank boat challenge">
  <div class="split-grid" style="align-items:center">
    <figure class="project-picture" style="margin:0">
      <img src="../assets/boat.jpg" alt="Strathclyde towing tank" loading="lazy">
    </figure>
    <div class="stat-row" style="grid-template-columns:1fr;margin:0">
      <div class="stat"><strong>1st · Furthest distance</strong><span>Contributed a key design decision built and tested under competition deadline.</span></div>
      <div class="stat"><strong>Team Player award</strong><span>Recognised for collaborative engineering across design and build.</span></div>
    </div>
  </div>
</section>'''
    return ''


def work_card(href, project, title, line, image, eager=False):
    loading = '' if eager else ' loading="lazy"'
    art = f'<img src="{image}" alt=""{loading}>'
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
                               'Browse all 83 research entries, scripts and figures behind the thesis.', 'assets/card-logbook.webp', eager=True))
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
