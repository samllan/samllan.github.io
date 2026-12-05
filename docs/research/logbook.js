const logbook = document.querySelector('.lab');
const content = logbook.querySelector('.lab-content');
const goals = [...logbook.querySelectorAll('[data-goal], [data-group-section]')];
const tree = logbook.querySelector('.lab-goals');
const browseGoals = document.querySelector('.lab-nav-toggle');
let activeExperiment;
let focusOnNavigation = false;
let toggledByRowClick = false;

function showGoalMenu(open) {
  logbook.toggleAttribute('data-nav-open', open);
  browseGoals.setAttribute('aria-expanded', String(open));
  if (open) tree.querySelector('[aria-current]')?.scrollIntoView({ block: 'nearest' });
}

browseGoals.addEventListener('click', () => showGoalMenu(!logbook.hasAttribute('data-nav-open')));

function setBranch(button, open) {
  button.setAttribute('aria-expanded', String(open));
  document.getElementById(button.getAttribute('aria-controls')).hidden = !open;
}

function revealNavigation(link) {
  if (!toggledByRowClick && link?.previousElementSibling?.matches('.lab-branch-toggle')) {
    setBranch(link.previousElementSibling, true);
  }
  for (let item = link?.parentElement; item && item !== tree; item = item.parentElement) {
    if (item.id.startsWith('branch-')) {
      const toggle = tree.querySelector(`[aria-controls="${item.id}"]`);
      if (toggle) setBranch(toggle, true);
    }
  }
  if (tree.clientHeight) {
    const bounds = tree.getBoundingClientRect();
    const leaf = link?.getBoundingClientRect();
    if (leaf && (leaf.top < bounds.top || leaf.bottom > bounds.bottom)) {
      tree.scrollTop += leaf.top - bounds.top - tree.clientHeight / 3;
    }
  }
}

// Some diagrams have hand-positioned labels. Give the drawing room for the
// longest label at the actual font size rather than letting its edge clip.
function fitDiagrams(container) {
  for (const chart of container.querySelectorAll('svg.lab-diagram[viewBox]')) {
    if (!chart.getClientRects().length) continue;
    const { x, y, width, height } = chart.viewBox.baseVal;
    const bounds = chart.getBBox();
    const left = Math.min(x, bounds.x - 2);
    const top = Math.min(y, bounds.y - 2);
    const right = Math.max(x + width, bounds.x + bounds.width + 2);
    const bottom = Math.max(y + height, bounds.y + bounds.height + 2);
    if (left < x || top < y || right > x + width || bottom > y + height) {
      chart.setAttribute('viewBox', [left, top, right - left, bottom - top].join(' '));
    }
  }
}

function selectExperiment() {
  const [key, encodedFile] = location.hash.slice(1).split('/');
  const goal = goals.find(item => item.id === key) || goals.find(item => item.hasAttribute('data-goal'));
  let filename;
  try { filename = decodeURIComponent(encodedFile || ''); } catch { filename = ''; }
  const overview = goal.querySelector('[data-goal-overview], [data-group-overview]');
  const entries = [...goal.querySelectorAll('[data-experiment]')];
  const defaultFile = goal.querySelector('[data-default-file]')?.dataset.defaultFile;
  const selectedLeaf = filename
    ? (entries.find(item => item.dataset.experiment === filename)
      || entries.find(item => item.dataset.experiment === defaultFile))
    : null;
  const selected = selectedLeaf || overview || entries[0];
  if (activeExperiment !== selected) closePageMenu();
  goals.forEach(item => { item.hidden = item !== goal; });
  if (overview) overview.hidden = selected !== overview;
  for (const item of entries) item.hidden = item !== selected;
  tree.querySelector('[aria-current]')?.removeAttribute('aria-current');
  const link = selectedLeaf
    ? [...tree.querySelectorAll('.lab-script')].find(item => decodeURIComponent(item.hash.slice(1)) === selectedLeaf.id)
    : tree.querySelector(`.lab-node-link[href="#${goal.id}"]`) || tree.querySelector(`a[href="#${goal.id}"]`);
  link?.setAttribute('aria-current', 'page');
  revealNavigation(link);
  if (selected !== activeExperiment || focusOnNavigation) {
    content.scrollTop = 0;
    if (focusOnNavigation) selected.querySelector('h2')?.focus({ preventScroll: true });
    if (matchMedia('(max-width: 700px)').matches) window.scrollTo(0, 0);
  }
  activeExperiment = selected;
  fitDiagrams(selected);
  if (filename && !selectedLeaf) {
    const part = document.getElementById(goal.id + '/' + filename);
    if (part?.hasAttribute('data-home-part')) {
      if (part instanceof HTMLDetailsElement) part.open = true;
      part.scrollIntoView({ block: 'start' });
    }
  }
  focusOnNavigation = false;
  toggledByRowClick = false;
}

logbook.classList.add('enhanced');
for (const button of tree.querySelectorAll('.lab-branch-toggle')) {
  button.hidden = false;
  setBranch(button, false);
  button.addEventListener('click', () => setBranch(button, button.getAttribute('aria-expanded') !== 'true'));
}
logbook.addEventListener('change', event => {
  if (!event.target.matches('[data-image-scale]')) return;
  for (const result of event.target.closest('.lab-io-card').querySelectorAll('[data-scale-result]')) {
    result.hidden = result.dataset.scaleResult !== event.target.value;
  }
});
window.addEventListener('hashchange', selectExperiment);
const dialog = document.querySelector('#file-preview');
const previewContent = document.querySelector('#preview-content');
const editMarkdown = dialog.querySelector('.lab-edit-markdown');
let previewRequest;

function filePreview(text, url) {
  if (!url.endsWith('.md')) {
    const code = document.createElement('pre');
    code.textContent = text;
    return code;
  }
  const guide = document.createElement('div');
  guide.className = 'file-reading-guide';
  for (const block of text.trim().split(/\r?\n\s*\r?\n/)) {
    if (block.startsWith('# ')) continue;
    if (block.startsWith('- ')) {
      const list = document.createElement('ul');
      for (const line of block.split(/\r?\n/)) {
        const item = document.createElement('li');
        item.textContent = line.slice(2).replaceAll('**', '');
        list.append(item);
      }
      guide.append(list);
    } else {
      const paragraph = document.createElement('p');
      paragraph.textContent = block.replaceAll('*', '');
      guide.append(paragraph);
    }
  }
  return guide;
}

async function previewFile(link) {
  previewRequest?.abort();
  const request = new AbortController();
  previewRequest = request;
  const filename = link.closest('[data-experiment]').dataset.experiment;
  editMarkdown.hidden = !filename.toLowerCase().endsWith('.md');
  document.querySelector('#preview-title').textContent = filename;
  previewContent.textContent = 'Loading file…';
  dialog.showModal();

  if (/\.(?:png|svg)$/.test(link.href)) {
    const image = new Image();
    image.alt = document.querySelector('#preview-title').textContent;
    image.src = link.href;
    previewContent.replaceChildren(image);
    return;
  }

  try {
    const response = await fetch(link.href, { signal: request.signal });
    if (!response.ok) throw new Error('HTTP ' + response.status);
    const text = await response.text();
    if (!request.signal.aborted) previewContent.replaceChildren(filePreview(text, filename));
  } catch (error) {
    if (!request.signal.aborted) previewContent.textContent = 'Couldn’t load the preview. Close it and try again.';
  }
}

const publicEditNotice = document.querySelector('#public-edit-notice');
let ownerAction;

function closePageMenu() {
  const menu = activeExperiment?.querySelector('.lab-page-menu[open]');
  if (menu) menu.open = false;
}

function requestOwnerAccess(action) {
  if (!action || !publicEditNotice.showModal) return;
  ownerAction = action.closest('.lab-page-menu')?.querySelector('summary') || action;
  closePageMenu();
  if (!publicEditNotice.open) publicEditNotice.showModal();
}

logbook.addEventListener('click', event => requestOwnerAccess(event.target.closest('[data-owner-action]')));
tree.addEventListener('dragstart', event => {
  const handle = event.target.closest('.lab-tree-handle');
  if (!handle) return;
  event.preventDefault();
  requestOwnerAccess(handle);
});

publicEditNotice.addEventListener('close', () => {
  ownerAction?.focus();
  ownerAction = undefined;
});

document.addEventListener('click', event => {
  if (!event.target.closest('.lab-page-menu')) closePageMenu();
});
logbook.addEventListener('keydown', event => {
  const menu = event.target.closest('.lab-page-menu[open]');
  if (event.key === 'Escape' && menu) {
    event.preventDefault();
    closePageMenu();
    menu.querySelector('summary').focus();
  }
});

logbook.addEventListener('click', event => {
  if (event.defaultPrevented || event.button || event.ctrlKey || event.metaKey || event.shiftKey || event.altKey) return;
  const link = event.target.closest('a');
  if (link?.hasAttribute('data-preview') && dialog.showModal) {
    event.preventDefault();
    previewFile(link);
  } else if (link?.getAttribute('href')?.startsWith('#')) {
    event.preventDefault();
    if (link.matches('.lab-node-link')) {
      const toggle = link.previousElementSibling;
      if (toggle?.matches('.lab-branch-toggle')) {
        setBranch(toggle, toggle.getAttribute('aria-expanded') !== 'true');
        toggledByRowClick = true;
      }
    }
    focusOnNavigation = true;
    showGoalMenu(false);
    if (link.hash !== location.hash) history.pushState(null, '', link.hash);
    selectExperiment();
  }
});
dialog.addEventListener('close', () => previewRequest?.abort());

if (!location.hash) {
  const firstGroupToggle = tree.querySelector('.lab-group .lab-branch-toggle');
  if (firstGroupToggle) setBranch(firstGroupToggle, true);
}
selectExperiment();
document.fonts.ready.then(() => fitDiagrams(activeExperiment));
logbook.addEventListener('toggle', event => {
  if (event.target.matches('details[open]')) fitDiagrams(event.target);
}, true);
