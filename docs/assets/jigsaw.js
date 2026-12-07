function createJigsawBoard(pieces, { columns = pieces.length, bank = false } = {}) {
  const board = document.createElement('div');
  board.className = bank ? 'jigsaw-board jigsaw-board--bank' : 'jigsaw-board';
  board.style.setProperty('--pieces', columns);

  pieces.forEach((piece, i) => {
    const button = document.createElement('button');
    const join = bank ? [0, 1, 3].includes(i) : i + 1 < pieces.length && (i + 1) % columns !== 0;
    button.type = 'button';
    button.className = join ? 'jigsaw-piece jigsaw-piece--join' : 'jigsaw-piece';
    button.dataset.piece = piece.id;
    button.setAttribute('aria-pressed', String(piece.selected));
    button.style.setProperty('--piece-fill', piece.fill || '#fff');
    button.style.setProperty('--piece-stroke', piece.stroke || '#607169');
    button.style.setProperty('--piece-selected', piece.color || '#243c34');

    const code = document.createElement('span');
    code.className = 'jigsaw-piece-code';
    code.textContent = piece.code;
    const name = document.createElement('strong');
    name.className = 'jigsaw-piece-name';
    name.textContent = piece.title;
    const summary = document.createElement('span');
    summary.className = 'jigsaw-piece-summary';
    summary.textContent = piece.summary;
    button.append(code, name, summary);
    button.addEventListener('click', piece.activate);
    board.append(button);
  });
  return board;
}

function revealJigsawStep(event, next, fallback) {
  const keyboard = event.detail === 0;
  if (!next) {
    if (keyboard) fallback?.focus();
    return;
  }
  if (keyboard) {
    const heading = next.querySelector('h2, h3, h4');
    if (heading) {
      heading.tabIndex = -1;
      heading.focus({ preventScroll: true });
    }
  }
  next.scrollIntoView({
    behavior: matchMedia('(prefers-reduced-motion: reduce)').matches ? 'instant' : 'smooth',
    block: 'start',
  });
}
