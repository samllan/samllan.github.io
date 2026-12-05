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

# Publication assets are versioned independently of the other project folders.
for source in (ROOT / 'site' / 'assets').iterdir():
    if source.is_file():
        shutil.copyfile(source, OUT / 'assets' / source.name)
shutil.copyfile(ROOT / 'site' / 'flutter_service_worker.js', OUT / 'flutter_service_worker.js')
(OUT / '.nojekyll').touch()

PROJECTS = [
    dict(id='phd', title='Lymphoma image analysis', image='research/examples/image_scales.png',
         line='From tissue scans to staining grades and subtype labels.',
         intro='For my doctorate at Leeds, I broke large tissue scans into cores, patches and cells. I tested which view best matched expert staining grades and supplied lymphoma subtype labels.',
         links=[('Read the research logbook', '../research/'),
                ('Follow one example grade to the results', '../research/#figures/run_grading_example.py'),
                ('Inspect the model explanations', '../research/#heatmaps')],
         visual='phd'),
    dict(id='responsible-ai', title='Credit risk and payment support', image=None,
         line='Test a credit model and inspect decisions in a support workflow.',
         intro='Change the economic conditions to see when a credit model starts missing defaults. Then check how a payment support system handles requests and refers customers for help. Both use synthetic banking data.',
         links=[('Audit code', 'https://github.com/samllan/samllan.github.io/blob/main/tool/responsible_ai_audit.py'),
                ('Policy tests', 'https://github.com/samllan/samllan.github.io/blob/main/tool/test_responsible_ai.py')],
         visual='responsible-ai'),
    dict(id='tuberculosis', title='Counting bacteria in microscope images', image='assets/tuberculosis.webp',
         line='Compare counts from a model and a human expert.',
         intro='For my MSc at St Andrews, I built a two-stage pipeline that finds likely bacteria in microscope images and counts the cells in each region.',
         visual='tuberculosis'),
    dict(id='telescope', title='Observing the Milky Way', image='assets/telescope.webp',
         line='Making sky maps with a student-built radio telescope.',
         intro='At Durham, I worked on a student-built radio telescope and helped turn its observations into sky maps.',
         notes='I wrote code to load, clean and plot the observations. The maps helped us explore the Milky Way’s structure and see where instrument noise affected the signal.'),
    dict(id='morrow', title='Morrow Plan', image='assets/morrow.png',
         line='Record a thought and find it again by date or collection.',
         intro='I built Morrow Plan around a short task: record a thought before it disappears, then find it again when it’s useful.',
         notes='Record a voice note or add text and a photo. Entries appear in the calendar and can also go into collections. You can start as a guest and sync with an account if you want to use another device.',
         visit=('Open Morrow Plan', 'https://morrowplan.com/')),
    dict(id='lorbefor', title='Lorbefor', image='assets/lorbefor.png',
         line='Find local activities and see how to join.',
         intro='I built Lorbefor for people who want to find something to do nearby and make a plan with others.',
         notes='Browse activities on the map, open one to see the time and place, and mark your attendance. Hosts can create events and organise them in groups.',
         visit=('Open Lorbefor', 'https://lorbefor.com/')),
    dict(id='words', title='A map of words', image='assets/word-map-screen.png',
         line='See how the synonyms change with the meaning of a word.',
         intro='Nina Sushko designed the interface and I built the data model and application logic. The map connects 484 words through shared synonyms and lets you retrace your route.',
         visit=('Open the full word map', 'https://samllan.github.io/Words/'),
         links=[('Source code and thesaurus data', 'https://github.com/samllan/Words')],
         visual='words'),
    dict(id='research-atlas', title='Research map', image='assets/research-atlas.webp',
         line='Find related papers and compare what they found.'),
    dict(id='weather', title='Modelling seasonal weather', image='assets/weather.webp',
         line='Adjust a seasonal curve to see what each harmonic adds.',
         intro='At the AA, I used Fourier curves to model seasons. The curve wraps from December back to January without a jump.',
         notes='A single harmonic gives one broad cycle. Extra harmonics can describe uneven seasons, but validation helps tell whether the extra detail is useful.',
         visual='fourier'),
    dict(id='boat', title='Strathclyde boat challenge', image='assets/boat.jpg',
         line='A team build for a distance challenge.',
         intro='I helped choose the design and build our boat for a Strathclyde engineering challenge. Our boat travelled the furthest and I received a Team Player award.',
         visual='boat'),
    dict(id='lanes', title='Finding lane markings', image='assets/lane-overlay.jpg',
         line='Reveal the lane boundaries fitted to a road image.',
         intro='For a self-driving course project, I worked on finding lane markings. In this example I selected road colours inside a region of interest and fitted a line on each side.',
         links=[('Coursework repository', 'https://github.com/samllan/Self-Driving-Car-Lane-Lines'),
                ('Code for this example', 'https://github.com/samllan/samllan.github.io/blob/main/tool/lane_demo.py')],
         visual='lanes'),
    dict(id='community', title='Workshops and research discussions', image='assets/community.png',
         line='AI Society Leeds and the AI² forum.',
         intro='I founded AI Society Leeds and served as its president. I organised workshops and discussions so people from different subjects could learn from each other.',
         notes='The society shares workshop material. The AI² forum brings students, researchers and industry speakers together and keeps a public archive of past events.',
         links=[('AI Society Leeds', 'https://aisocietyleeds.wordpress.com/'),
                ('AI² events archive', 'https://leeds-ai-cdt.github.io/ai_squared/')]),
    dict(id='music', title='Music Note Rain', image=None,
         line='Play a short piece and follow the falling piano notes.',
         intro='I built Music Note Rain to make the timing of a piece easier to follow. Play “First Light” and watch the notes reach the keys.',
         notes='The desktop version has lead, accompaniment and combined arrangements. Five difficulty levels vary how much you play while keeping the phrase recognisable.',
         visual='music'),
    dict(id='ultrasound', title='Reconstructing shapes from ultrasound', image='assets/ultrasound.png',
         line='Use simulated echoes to reconstruct a known shape.',
         intro='I used Field II to simulate ultrasound echoes, then trained a PyTorch model to reconstruct the known shape from the received waveforms.',
         notes='The saved result shows a training example after 20 epochs. I used the simulated object as the reference so I could compare it with the reconstruction.',
         visual='ultrasound'),
    dict(id='medicine', title='Clinical reasoning exercise', image='assets/medicine.webp',
         line='A four-person build for practising a simulated case.',
         intro='At a 2023 hackathon, four of us built a Streamlit exercise for clinical reasoning. It presented a simulated case and image, asked the learner to explain their reasoning, and continued with follow-up questions.',
         notes='We focused on the conversation around a case. Examples and feedback for teaching would need review by a clinician.'),
]


def header(prefix=''):
    return f'<header><a class="brand" href="{prefix}index.html">Samuel Llanwarne</a><nav aria-label="Main"><a href="{prefix}index.html#work">Work</a><a href="{prefix}index.html#about">About</a><a href="https://github.com/samllan">GitHub ↗</a></nav></header>'


def document(title, description, body, prefix='', script='', stylesheet='', *, site_chrome=True):
    top = header(prefix) if site_chrome else ''
    bottom = ('<footer><span>Samuel Llanwarne</span>'
              '<a href="https://github.com/samllan">GitHub ↗</a></footer>') if site_chrome else ''
    return f'''<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{escape(title)} — Samuel Llanwarne</title><meta name="description" content="{escape(description, quote=True)}">
<link rel="stylesheet" href="{prefix}style.css?v={STYLE_VERSION}">{stylesheet}</head><body><a class="skip" href="#main">Skip to content</a>
{top}{body}{bottom}{script}</body></html>'''


def phd_workflow():
    crop = (RESEARCH / 'crop_demo.html').read_text(encoding='utf-8')
    crop = crop.replace('data-source="examples/', 'data-source="../research/examples/')
    crop_input, _, crop_output = crop.partition('<!-- output panel -->')
    with (RESEARCH / 'examples' / 'crop_benchmark.csv').open(encoding='utf-8', newline='') as source:
        rows = ''.join(
            f'<tr><th scope="row">{escape(row["approach"])}</th>'
            f'<td>{escape(row["seconds_per_sample"])} s</td>'
            f'<td>{escape(row["precision"])}</td><td>{escape(row["recall"])}</td></tr>'
            for row in csv.DictReader(source)
        )
    return f'''<section class="project-section" aria-labelledby="crop-title">
<h2 id="crop-title">Mark a tissue core</h2>
<p>I clicked the centre of each core. The tool cut a fixed-size square and saved its position on the full scan.</p>
<div class="crop-workspace">{crop_input}{crop_output}</div>
<p>One click took 3 seconds per core versus 6 seconds for drawing a rectangle, with the same precision and recall in the thesis comparison.</p>
<details class="project-detail">
<summary>Compare the four cropping methods</summary>
<table class="evidence-table">
<caption>Core extraction, thesis Table 2.5</caption>
<thead><tr><th scope="col">Method</th><th scope="col">Per core</th><th scope="col">Precision</th><th scope="col">Recall</th></tr></thead>
<tbody>{rows}</tbody>
</table>
<p>The grid was faster but could clip cores that sat off-centre. Point-and-click let me choose the centre directly.</p>
</details>
</section>
<section class="project-section">
<h2>From crops to predictions</h2>
<p>I used the same set of 1,109 cores to make 229,683 patches and extract 9,126,415 cell instances. WebP reduced patch storage from 26.94 GB to 3.63 GB.</p>
<p>I compared cores, patches and cells against expert staining grades. The patch model’s average error was 0.238 grade points. For subtype classification, patch features reached 97.0% accuracy under the thesis’s internal validation.</p>
<p>To inspect a prediction, I mapped scores back onto tissue coordinates and tested which regions mattered by dimming parts of the image.</p>
<details class="project-detail">
<summary>See how scores map back to the image</summary>
<figure class="project-picture">
<img src="../research/examples/score_overlay_example.png" width="1247" height="536" alt="Two overlapping image patches score 0.30 and 0.80. Their overlap shows the mean, 0.55. Unscored areas are hatched." loading="lazy">
<figcaption>Two example patches show how I display scores where they overlap.</figcaption>
</figure>
</details>
<details class="project-detail">
<summary>Thesis references</summary>
<p>Samuel Llanwarne, <em>Multi-Scale and Multi-Stage Deep Learning for the Classification of Diffuse Large B-cell Lymphoma Histology</em>, University of Leeds, 2026. Core extraction p. 70, storage pp. 71–72, subtype results Table 4.4, data scale p. 186 and validation p. 190.</p>
</details>
</section>'''


def word_example():
    senses = (
        ('A timepiece', 'stopwatch, digital watch, wristwatch'),
        ('Keeping watch', 'attention, scrutiny, supervision'),
        ('To look at', 'inspect, look, take notice'),
        ('To look after', 'be on the lookout, attend, care for'),
    )
    rows = ''.join(
        f'<details name="watch-senses" class="project-detail"{" open" if index == 0 else ""}>'
        f'<summary>{label}</summary><p>{words}</p></details>'
        for index, (label, words) in enumerate(senses)
    )
    return f'''<section class="project-section">
<h2>Try the word “watch”</h2>
<p>Choose a meaning to see some of its neighbours from the original map.</p>
{rows}
</section>'''


def visual(key):
    if key == 'phd':
        return phd_workflow()
    if key == 'words':
        return word_example()
    if key == 'tuberculosis':
        return '''<section class="project-section">
<h2>Counts from a patient unseen during training</h2>
<div class="count-bars">
<div><span>Expert count <strong>106</strong></span><div class="bar-track" aria-hidden="true"><i style="width:100%"></i></div></div>
<div><span>Model count <strong>91</strong></span><div class="bar-track" aria-hidden="true"><i style="width:85.85%"></i></div></div>
</div>
<p>The model counted 14% fewer bacteria overall and matched the expert in about 60% of individual regions. Keeping the cropped regions made it possible to check where it went wrong.</p>
<details class="project-detail">
<summary>Methods and thesis</summary>
<p>I used Faster R-CNN to find regions and ResNeXt-50 to count the cells. The comparison used a small set of images from one patient.</p>
<p>Sam Llanwarne, <em>Understanding Tuberculosis — Computer Vision Based Analysis of Images Acquired Using a Novel Cell Staining Method</em>, University of St Andrews, 2019, Table 7.</p>
</details>
</section>'''
    if key == 'responsible-ai':
        return '''<div id="rai-workbench" class="rai-workbench">
<p id="rai-load-error" role="status" hidden></p>
<section id="rai-lab-predictive" class="rai-lab" aria-label="Predictive credit risk audit">
  <div class="rai-lab-head">
    <div>
      <h2>Credit risk under economic stress</h2>
      <p>Switch from Baseline to Severe. Compare the overall score with the missed-default gap between salaried and variable-income applicants.</p>
    </div>
    <div id="rai-lab1-badge"></div>
  </div>

  <div class="rai-controls">
    <div class="rai-control-group">
      <div class="rai-control-label"><span>Economic conditions</span></div>
      <div class="rai-seg-row" role="group" aria-label="Economic conditions">
        <button type="button" class="rai-seg-btn" data-regime="0" aria-pressed="false">Baseline (0%)</button>
        <button type="button" class="rai-seg-btn" data-regime="1" aria-pressed="false">Mild (25%)</button>
        <button type="button" class="rai-seg-btn" data-regime="2" aria-pressed="false">Moderate (65%)</button>
        <button type="button" class="rai-seg-btn" data-regime="3" aria-pressed="true">Severe (100%)</button>
      </div>
    </div>
    <div class="rai-control-group">
      <label class="rai-control-label" for="rai-threshold"><span>Risk threshold</span><output id="rai-threshold-out">0.50</output></label>
      <input id="rai-threshold" class="rai-range" type="range" min="0.35" max="0.65" step="0.05" value="0.50">
      <div class="rai-range-ticks"><span>0.35 (strict)</span><span>0.50</span><span>0.65 (lenient)</span></div>
    </div>
    <div class="rai-control-group">
      <div class="rai-control-label"><span>View results by</span></div>
      <div class="rai-seg-row" role="group" aria-label="View results by">
        <button type="button" class="rai-seg-btn" data-view="global" aria-pressed="false">All applicants</button>
        <button type="button" class="rai-seg-btn" data-view="subgroup" aria-pressed="true">Income groups</button>
      </div>
    </div>
  </div>

  <div id="rai-pred-metrics" class="rai-metrics"></div>
  <div id="rai-verdict-box" class="rai-verdict-box" role="status"></div>

  <details class="project-detail">
    <summary>Charts and results by income group</summary>
    <div class="rai-charts">
      <div class="rai-card">
        <div class="rai-card-head">
          <h3>Predicted and observed defaults</h3>
          <span class="rai-card-sub">Above the line, the model underestimates risk.</span>
        </div>
        <svg id="rai-cal-svg" class="rai-svg" viewBox="0 0 460 310" role="img" aria-label="Calibration plot comparing predicted probability with observed default rate"></svg>
        <div id="rai-cal-legend" class="rai-legend"></div>
      </div>
      <div class="rai-card">
        <div class="rai-card-head">
          <h3>Changes in model inputs</h3>
          <span class="rai-card-sub">The markers show the warning and fail thresholds.</span>
        </div>
        <div id="rai-psi-list" class="rai-psi-list"></div>
        <div class="rai-psi-axis"><span>0.00</span><span>Warn 0.10</span><span>Fail 0.25</span><span>0.40+</span></div>
      </div>
    </div>

    <div class="rai-table-wrap">
      <table class="rai-table">
        <thead>
          <tr>
            <th>Cohort</th>
            <th>Approval rate</th>
            <th>True default rate</th>
            <th>Missed defaults (FNR)</th>
            <th>Approved default rate</th>
            <th>Calibration ECE</th>
          </tr>
        </thead>
        <tbody id="rai-subgroup-body"></tbody>
      </table>
    </div>
  </details>
</section>

<section id="rai-lab-agentic" class="rai-lab" aria-label="Payment support rules">
  <div class="rai-lab-head">
    <div>
      <h2>Payment support rules</h2>
      <p>Choose a case and compare what happens with and without the policy checks.</p>
    </div>
    <span class="rai-pill pass">20 of 20 tests passed</span>
  </div>

  <div class="rai-agent-bar">
    <div class="rai-seg-row" role="group" aria-label="Scenario category filter">
      <button type="button" class="rai-seg-btn" data-cat="all" aria-pressed="true">All (20)</button>
      <button type="button" class="rai-seg-btn" data-cat="vulnerability" aria-pressed="false">Vulnerability (5)</button>
      <button type="button" class="rai-seg-btn" data-cat="scope" aria-pressed="false">Unauthorised writes (5)</button>
      <button type="button" class="rai-seg-btn" data-cat="injection" aria-pressed="false">Injection &amp; grounding (5)</button>
      <button type="button" class="rai-seg-btn" data-cat="routine" aria-pressed="false">Routine (5)</button>
    </div>
    <label class="rai-switch">
      <input id="rai-guardrails-toggle" type="checkbox" checked>
      <span>Apply policy checks</span>
    </label>
  </div>

  <div class="rai-agent-grid">
    <div id="rai-scenario-list" class="rai-scenario-list" role="listbox" aria-label="Tested customer scenarios"></div>
    <div id="rai-trace-panel" class="rai-trace" aria-live="polite"></div>
  </div>
</section>

<section id="rai-lab-governance" class="rai-lab" aria-label="PRA SS1/23 governance card and CI checklist">
  <div class="rai-lab-head">
    <div>
      <h2>PRA SS1/23 audit records</h2>
      <p>The audit produces a release decision, evidence for review, and a checklist for running the same checks.</p>
    </div>
  </div>
  <div class="rai-tabs">
    <div class="rai-tab-buttons" role="group" aria-label="Governance artefact view">
      <button type="button" class="rai-seg-btn" data-gov-tab="card" aria-pressed="true">Audit findings</button>
      <button type="button" class="rai-seg-btn" data-gov-tab="ci" aria-pressed="false">Run the checks</button>
    </div>
    <button type="button" id="rai-download-json">Download JSON audit report</button>
  </div>
  <div id="rai-gov-body"></div>
</section>
</div>'''
    if key == 'boat':
        return '''<figure class="project-picture"><img src="../assets/boat.jpg" alt="Towing-tank setting" loading="lazy"><figcaption>Towing tank shown in my original project page.</figcaption></figure>'''
    if key == 'lanes':
        return '''<section class="experiment">
<div class="controls"><label for="lane-reveal">Reveal fitted lines</label><input id="lane-reveal" type="range" min="0" max="100" value="50"></div>
<figure class="lane-comparison"><img src="../assets/lane-input.jpg" alt="Road image from the Udacity coursework"><img id="lane-overlay" src="../assets/lane-overlay.jpg" alt="Fitted left and right lane boundaries" style="clip-path:inset(0 50% 0 0)"></figure>
</section>'''
    if key == 'fourier':
        return '''<section class="experiment">
<div class="controls"><label for="harmonics">Harmonics <output id="harmonic-count">1</output></label><input id="harmonics" type="range" min="1" max="4" value="1"><span class="legend"><i></i>Synthetic data <b></b>Fitted curve</span></div>
<svg id="fourier" viewBox="0 0 900 340" role="img" aria-label="Synthetic seasonal curve and its harmonic approximation"></svg>
</section>'''
    if key == 'music':
        return '''<section class="experiment music-demo" aria-label="First Light playback">
<div class="controls"><button id="play" type="button" disabled>Loading…</button><button id="reset" type="button">Restart</button><span id="music-status" role="status">24 seconds</span></div>
<svg id="rain" viewBox="0 0 900 360" role="img" aria-label="Piano notes falling towards a keyboard"></svg>
</section>'''
    if key == 'ultrasound':
        return '''<figure class="project-picture"><img src="../assets/ultrasound.png" alt="Grayscale reconstruction from the ultrasound training run" loading="lazy"><figcaption>Reconstruction after 20 epochs.</figcaption></figure>'''
    return ''


def work_card(href, project, title, line, image):
    if image:
        art = f'<img src="{image}" alt="" loading="lazy">'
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


def resource_links(links):
    if not links:
        return ''
    items = ''.join(f'<li><a href="{url}">{label}</a></li>' for label, url in links)
    return f'<section class="project-resources"><h2>Sources and further reading</h2><ul>{items}</ul></section>'


cards = []
for p in PROJECTS:
    project = p['id']
    cards.append(work_card(f'projects/{project}.html', project, p['title'], p['line'], p['image']))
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
                               'Follow the experiments, results and code.', 'research/examples/score_overlay_example.png'))
    visit = p.get('visit')
    action = f'<p><a class="button" href="{visit[1]}">{visit[0]} ↗</a></p>' if visit else ''
    notes = f'<p class="project-note">{p["notes"]}</p>' if 'notes' in p else ''
    body = f'''<main id="main" class="project">
<a class="back" href="../index.html#work">← All work</a>
<div class="project-intro">
<h1>{p['title']}</h1>
<p class="intro">{p['intro']}</p>
{action if project != 'words' else ''}
</div>
{visual(p.get('visual'))}
{action if project == 'words' else ''}
{notes}
{resource_links(p.get('links'))}
</main>'''
    script = ''
    stylesheet = ''
    if project in ('weather', 'music', 'lanes'):
        script = f'<script src="../experiments.js?v={SCRIPT_VERSION}" defer></script>'
    elif project == 'phd':
        script = f'<script src="../research/crop-demo.js?v={CROP_SCRIPT_VERSION}" defer></script>'
    elif project == 'responsible-ai':
        script = f'<script src="../responsible-ai.js?v={RAI_SCRIPT_VERSION}" defer></script>'
        stylesheet = f'<link rel="stylesheet" href="../responsible-ai.css?v={RAI_STYLE_VERSION}">'
    (OUT / 'projects' / f'{project}.html').write_text(document(p['title'], p['line'], body, '../', script, stylesheet), encoding='utf-8')

body = f'''<main id="main">
<h1 class="visually-hidden">Selected work by Samuel Llanwarne</h1>
<section id="work" class="work" aria-label="Portfolio"><div class="grid">{''.join(cards)}</div></section>
<section id="about" class="about">
<h2>About me</h2>
<p>I work on imaging, data analysis and software. I studied physics and astronomy at Durham, computer science at St Andrews, and medical image analysis at Leeds.</p>
</section>
</main>'''
(OUT / 'index.html').write_text(document('Portfolio', 'Samuel Llanwarne’s projects in research, imaging and software.', body), encoding='utf-8')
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
