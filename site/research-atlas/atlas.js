(async () => {
  const bundle = new URL(document.currentScript.src);
  const loadData = async name => {
    const url = new URL(name, bundle);
    url.search = bundle.search;
    const response = await fetch(url);
    if (!response.ok) throw new Error('Atlas data failed to load: ' + response.status);
    return response.json();
  };
  const [data, vectors, facts] = await Promise.all([
    loadData('atlas-map.json'), loadData('atlas-vectors.json'), loadData('atlas-evidence.json'),
  ]);
  const find = id => document.getElementById(id);
  if (!data.wiki || !data.papers) {
    find('selection-title').textContent = 'Atlas snapshot pending';
    return;
  }
  const field = new URLSearchParams(location.search).get('view') !== 'desk';
  document.body.dataset.design = field ? 'field' : 'desk';
  const mapStyle = field
    ? {selected:'#ffe29a', stroke:'#102536', labelBackground:'#132e40', labelInk:'#f0f4f0', unknown:'#96a9b1'}
    : {selected:'#1d5c69', stroke:'#42616b77', labelBackground:'#f5faf7', labelInk:'#1a3f47', unknown:'#a5b7b9'};
  const alignmentPalette=['#b2693a','#d69d59','#cad296','#6fb89e','#238e8b'];
  const reviewColours={agree:'#20c682',disagree:'#e05273'};
  const checkedPair='papers/39948000/42009653';
  const colourLenses={papers:'alignment', wiki:'review'};
  const baskets = {papers:new Set(),wiki:new Set()}, vectorCache = new Map();
  let picks=baskets.papers, highlighted=new Set(), groupPage=0, traySource='', messageTimer, showingExample=false;
  let starred;
  try {starred=new Set(JSON.parse(localStorage.getItem('atlas-starred-v1')||'[]'));}
  catch {starred=new Set();}

  const paperTopicNames = [
    'Cognitive function','Alzheimer’s disease','Vascular disease','Risk estimates','Dementia care',
    'Systematic reviews','Lewy body dementia','Machine learning','Vascular cognition','PET imaging',
    'Sleep','Amyloid','Ageing','Neuropsychiatric symptoms','Screening','Subjective cognitive decline',
    'Blood biomarkers','Mouse models','Caregiving','Spinal fluid biomarkers','Lewy body pathology',
    'Gut microbiome','APOE genetics','COVID-19','FDG-PET imaging','Brain connectivity','Diabetes',
    'Amnestic MCI','Parkinson’s disease','Tau','Physical activity','Hearing'
  ];
  const kind = () => source==='wiki'?'page':'paper';
  const mapHint = () => find('detail').value==='6'?'Each dot is one '+kind()+'. Select a dot to compare.'
    :'Select a group to see the '+kind()+'s inside.';
  const record = id => snapshot().records[id];
  const starKey = id => source+'/'+record(id)[0];
  const el = (tag,text,style,...children) => {
    const element=dom(tag,text,style);
    element.append(...children);
    return element;
  };
  const icon = (glyph,description,action) => {
    const control=button(glyph,action,'icon');
    control.setAttribute('aria-label',description);
    control.title=description;
    return control;
  };

  function representative(group) {
    if (group.representative!==undefined) return group.representative;
    let winner=group.ids[0], best=Infinity;
    for (const id of group.ids) {
      const point=index.points[id], distance=(point.x-group.x)**2+(point.y-group.y)**2;
      if (distance<best) {winner=id;best=distance;}
    }
    return group.representative=winner;
  }

  function textSimilarity(left,right) {
    if (!vectorCache.has(source)) {
      const store=vectors[source];
      const raw=atob(store.bytes), bytes=new Int8Array(raw.length);
      for(let i=0;i<raw.length;i++) bytes[i]=raw.charCodeAt(i);
      vectorCache.set(source,{dim:store.dim,bytes});
    }
    const {dim,bytes}=vectorCache.get(source);
    let dot=0,leftNorm=0,rightNorm=0;
    for(let i=0;i<dim;i++) {
      const a=bytes[left*dim+i], b=bytes[right*dim+i];
      dot+=a*b; leftNorm+=a*a; rightNorm+=b*b;
    }
    return (dot/Math.sqrt(leftNorm*rightNorm)).toFixed(2);
  }

  function isNeighbour(left,right) {
    return record(left)[8].includes(right)||record(right)[8].includes(left);
  }

  function wikiPaint(group) {
    if (group.wikiColour) return group.wikiColour;
    let total=0, covered=0;
    for (const id of group.ids) {
      const n=facts.edits.counts[record(id)[0]];
      if (n===undefined) continue;
      total+=n; covered++;
    }
    const level=Math.round(4*clamp(Math.log1p(total/Math.max(1,covered))/Math.log1p(1500)));
    return group.wikiColour=covered?palette[level]:mapStyle.unknown;
  }

  function textAlignmentPaint(group) {
    if (group.size===1) return alignmentPalette[Math.round(4*(1-record(group.ids[0])[7]/255))];
    if (!group.alignmentPaint) {
      const mean=group.ids.reduce((sum,id)=>sum+(1-record(id)[7]/255),0)/group.size;
      group.alignmentPaint=alignmentPalette[Math.round(4*mean)];
    }
    return group.alignmentPaint;
  }

  function reviewStroke(total,disagreements) {
    if (!total) return null;
    if (disagreements===0) return reviewColours.agree;
    if (disagreements===total) return reviewColours.disagree;
    return '#a880dc';
  }

  function renderMapKey() {
    find('hover').textContent=mapHint();
    const mode=find('colour').value, wiki=source==='wiki', alignment=mode==='alignment';
    const title=alignment?'Text alignment':mode==='text'?'Text variation':wiki?'Edit activity':'Reviewed agreement';
    const low=alignment?'Less aligned':mode==='text'?'Similar text':wiki?'Fewer edits':'Agreement';
    const high=alignment?'More aligned':mode==='text'?'Varied text':wiki?'More edits':'Disagreement';
    const scope=wiki?quantity.format(Object.keys(facts.edits.counts).length)+' pages sampled':'No comparable review';
    find('legend').replaceChildren(
      el('div','','key-item',dom('strong',title),dom('span',low),dom('i','',alignment?'gradient alignment':'gradient'),dom('span',high)),
      ...(mode==='review'?[el('div','','key-item muted-key',dom('i','','unknown-swatch'),dom('span',wiki?'Unsampled '+kind()+'s':scope),
        ...(wiki?[dom('span',scope,'coverage')]:[]))]:[]),
      ...(alignment?[el('div','','key-item review-key',dom('strong','Checked findings'),dom('i','','review-swatch agreement'),
        dom('span','Agree'),dom('i','','review-swatch mixed'),dom('span','Mixed'),
        dom('i','','review-swatch disagreement'),dom('span','Disagree'))]:[]),
      el('div','','key-item size-key',dom('i','','size-swatch'),dom('strong',find('size').value==='reach'
        ?wiki?'Popularity · page views':'Popularity · citations':'Size · record count'))
    );
  }

  function refreshHighlight() {
    const query=find('search').value.trim().toLowerCase(), mode=find('highlight').value;
    const records=snapshot().records;
    highlighted=new Set();
    if (mode==='selected'||mode==='related') for(const id of picks) {
      highlighted.add(id);
      if (mode==='related') for(const neighbour of records[id][8]) highlighted.add(neighbour);
    }
    if (mode==='saved') records.forEach((_,id)=>{if(starred.has(starKey(id))) highlighted.add(id);});
    if (mode==='all'&&query.length>=2) for(const id of searchMatches(query)) highlighted.add(id);
    requestDraw();
  }

  function tell(message,notice=false) {
    find('status').textContent=message;
    if (!notice) return;
    const surface=find('map-message');
    surface.textContent=message;
    surface.hidden=false;
    clearTimeout(messageTimer);
    messageTimer=setTimeout(()=>{surface.hidden=true;},3500);
  }

  function togglePick(id) {
    if (picks.has(id)) {
      picks.delete(id);
      tell('Removed '+record(id)[1]);
    } else if (picks.size<3) {
      picks.add(id);
      tell('Added '+record(id)[1]);
    } else {
      tell('Three selected. Remove one before adding another.',true);
      return;
    }
    refreshTray();
    refreshHighlight();
  }

  function toggleStar(id,control) {
    const key=starKey(id);
    if (starred.has(key)) starred.delete(key); else starred.add(key);
    try {localStorage.setItem('atlas-starred-v1',JSON.stringify([...starred]));} catch {}
    control.textContent=starred.has(key)?'★':'☆';
    control.setAttribute('aria-pressed',String(starred.has(key)));
    refreshHighlight();
  }

  function popularity(id) {
    return record(id)[4]===null?'Reach unavailable':
      quantity.format(record(id)[4])+(source==='wiki'?' views':' citations');
  }

  function refreshTray() {
    const focused=document.activeElement, basket=find('basket-list');
    find('basket-title').textContent='Compare '+kind()+'s';
    find('tray-count').textContent=picks.size+' / 3';
    find('basket-help').textContent=picks.size?'Click a selected title again or use × to remove it.'
      :'Select any '+kind()+' on the map, in a group, or from search. Compare up to three.';
    find('view-summary').disabled=picks.size===0;
    find('checked-example').hidden=source!=='papers'||picks.size>0;
    basket.replaceChildren(...[...picks].map((id,i)=>{
      const title=button(record(id)[1],()=>togglePick(id),'basket-record');
      title.title='Remove '+record(id)[1]+' from comparison';
      const star=icon(starred.has(starKey(id))?'★':'☆','Star '+record(id)[1],()=>toggleStar(id,star));
      star.setAttribute('aria-pressed',String(starred.has(starKey(id))));
      const remove=icon('×','Remove '+record(id)[1],()=>togglePick(id));
      return el('li','','basket-item',dom('span',String(i+1),'record-number'),
        el('div','','basket-text',title,dom('span',popularity(id),'record-meta')),
        el('div','','basket-actions',star,remove));
    }));
    document.querySelectorAll('button[data-record]').forEach(control=>{
      const selected=picks.has(Number(control.dataset.record));
      control.setAttribute('aria-pressed',String(selected));
      control.querySelector('.pick-indicator').textContent=selected?'✓':'+';
    });
    if (focused?.closest('#basket-list')&&!focused.isConnected)
      (basket.querySelector('.basket-record')||find('search')).focus();
  }

  function recordRow(id) {
    const title=dom('strong',record(id)[1]);
    const meta=dom('span',formatDate(record(id)[2],'year')+' · '+popularity(id),'record-meta');
    const control=button('',()=>togglePick(id),'record-row');
    control.dataset.record=id;
    control.setAttribute('aria-pressed',String(picks.has(id)));
    control.append(el('span','','record-text',title,meta),dom('span',picks.has(id)?'✓':'+','pick-indicator'));
    return control;
  }

  function closeGroup() {
    active=null;
    if (!find('inspector').hidden && find('inspector').contains(document.activeElement)) canvas.focus();
    find('inspector').hidden=true;
    requestDraw();
  }

  function renderGroup() {
    const box=find('inspector');
    box.hidden=!active;
    if (!active) return;
    const group=active;
    find('group-meta').textContent=count(group.size,kind())+' in this group';
    find('selection-title').textContent=selectedTitle(group);
    const ordered=group.ordered??=group.ids.slice().sort((a,b)=>{
      const x=index.points[a],y=index.points[b];
      return (x.x-group.x)**2+(x.y-group.y)**2-(y.x-group.x)**2-(y.y-group.y)**2;
    });
    const size=5, start=groupPage*size;
    const list=el('div','','record-list',...ordered.slice(start,start+size).map(recordRow));
    const prev=icon('‹','Previous titles',()=>{groupPage--;renderGroup();find('selection').querySelector('.record-row').focus();});
    const next=icon('›','Next titles',()=>{groupPage++;renderGroup();find('selection').querySelector('.record-row').focus();});
    prev.disabled=groupPage===0;
    next.disabled=start+size>=ordered.length;
    const paging=el('div','','pagination',prev,dom('span',`${start+1}–${Math.min(start+size,ordered.length)} of ${quantity.format(ordered.length)}`),next);
    find('selection').replaceChildren(list,el('div','','inspector-footer',button('Zoom into group',()=>zoomGroup(group)),paging));
  }

  function renderRegions() {
    const root=find('nearby');
    const leaves=find('detail').value==='6';
    const items=leaves?drawn.slice().sort((a,b)=>b.group.reach-a.group.reach).slice(0,6):drawn.slice(0,6);
    const key=items.map(({group})=>group.size+':'+group.ids[0]).join(',')+source+find('method').value+find('naming').value;
    if (root.dataset.key===key) return;
    root.dataset.key=key;
    const list=el('div','','region-list',...items.map(({group})=>{
      if (group.size===1) return recordRow(group.ids[0]);
      const control=button('',()=>{choose(group);find('close-group').focus();},'region-row');
      control.append(dom('span',selectedTitle(group)),dom('span',quantity.format(group.size),'region-count'));
      return control;
    }));
    root.replaceChildren(dom('h2',items.some(({group})=>group.size>1)?'Groups in view':'Popular '+kind()+'s in view'),list);
  }

  function searchMatches(query) {
    const terms=query.split(/\s+/);
    const matches=[];
    snapshot().records.forEach((row,id)=>{
      const title=row[1].toLowerCase();
      if(terms.every(term=>title.includes(term))) matches.push(id);
    });
    return matches;
  }

  function renderSearch() {
    const query=find('search').value.trim().toLowerCase(), box=find('search-results');
    box.hidden=query.length<2&&!showingExample;
    find('search-close').hidden=box.hidden;
    if (!box.hidden) {
      const matches=showingExample?snapshot().records.flatMap((row,id)=>facts.verified[row[0]]?[id]:[]):searchMatches(query);
      if (source==='papers') matches.sort((a,b)=>Number(Boolean(facts.verified[record(b)[0]]))-Number(Boolean(facts.verified[record(a)[0]])));
      box.replaceChildren(dom('p',showingExample?'Three checked examples · click titles to compare':matches.length?count(matches.length,'matching '+kind()):'No matching titles','search-caption'),
        ...matches.slice(0,8).map(recordRow));
    }
    refreshHighlight();
  }

  function syncSource() {
    if (traySource===source) return;
    picks=baskets[source];
    traySource=source;
    showingExample=false;
    find('search').value='';
    find('search').placeholder='Search '+kind()+' titles…';
    document.querySelector('label[for="search"]').textContent=source==='wiki'?'Find a page':'Find a paper';
    const colour=find('colour');
    colour.options[0].hidden=source==='wiki';
    colour.options[0].disabled=source==='wiki';
    colour.options[1].textContent=source==='wiki'?'Edit activity':'Reviewed agreement only';
    colour.value=colourLenses[source];
    renderSearch();
    refreshTray();
  }

  function summaryCard(id,i) {
    const row=record(id);
    const [excerpt,caption]=facts.records[source][id];
    const checked=source==='papers'&&facts.verified[row[0]];
    const card=el('article','','evidence-card',
      el('div','','evidence-meta',dom('span',String(i+1),'record-number'),dom('span',formatDate(row[2],'year')+' · '+popularity(id))),
      el('h3','','',link(row[1],recordLink(id))));
    if (checked) {
      card.append(dom('p',checked.finding,'finding'));
      const scope=dom('dl');
      for(const [label,key] of [['Population','population'],['Measure','measure'],['Outcome','outcome'],['When','time']]) {
        scope.append(dom('dt',label),dom('dd',checked[key]));
      }
      card.append(scope,dom('p','Checked against the abstract','evidence-label'));
    } else {
      card.append(dom('p',caption||'Source record','evidence-label'),
        dom('p',excerpt||'No abstract or page text was available in this snapshot.','excerpt'));
    }
    if(source==='wiki') {
      const edits=facts.edits.counts[row[0]];
      card.append(el('p','','source-extra',dom('span',edits===undefined?'Edits unsampled':quantity.format(edits)+' lifetime edits'),
        link('Edit history','https://simple.wikipedia.org/w/index.php?curid='+row[0]+'&action=history')));
    }
    return card;
  }

  function sharedTitleTerms(left,right) {
    const stop=new Set('with without among between about from study analysis research through comparison associated using based after during patients people across these their those'.split(' '));
    function terms(title) {
      return new Set((title.toLowerCase().match(/[a-z][a-z0-9-]{3,}/g)||[]).filter(term=>!stop.has(term)));
    }
    const rightTerms=terms(right);
    return [...terms(left)].filter(term=>rightTerms.has(term)).slice(0,6);
  }

  function comparisonPair(left,right,label) {
    const a=source==='papers'&&facts.verified[record(left)[0]], b=source==='papers'&&facts.verified[record(right)[0]];
    const similarity=textSimilarity(left,right), key=pairKey(left,right);
    const note=dom('p','','pair-note');
    const pair=el('article','','pair-card',
      el('div','','pair-title',dom('h3',label),dom('span',similarity+' text similarity','score')),note);
    const sameQuestion='Both studies assess diagnostic discrimination in Chinese cohorts. They use different assay setups and report different metrics.';
    const differentQuestions='The diagnostic study distinguishes groups at assessment. The Shanghai study follows people initially free of dementia to examine later outcomes.';
    const ids=[String(record(left)[0]),String(record(right)[0])].sort().join('/');
    if (a&&b) {
      pair.append(
        el('p','','checked-pair',dom('strong','Shared focus. '),document.createTextNode('Plasma p-tau217 and Alzheimer’s disease.')),
        el('p','','checked-pair',dom('strong',ids==='39948000/42009653'?'Study differences. ':'Different questions. '),
          document.createTextNode(ids==='39948000/42009653'?sameQuestion:differentQuestions))
      );
    } else {
      const shared=sharedTitleTerms(record(left)[1],record(right)[1]);
      if (shared.length) pair.append(el('p','','checked-pair',dom('strong','Shared title terms. '),document.createTextNode(shared.join(', '))));
    }
    const select=dom('select');
    select.setAttribute('aria-label','Human assessment for '+label);
    const options={unreviewed:'Unreviewed',agree:'Agree on a comparable claim',disagree:'Disagree on a comparable claim',scope:'Address different questions',complement:'Complement each other'};
    for(const [key,text] of Object.entries(options)){
      const option=dom('option',text);option.value=key;select.append(option);
    }
    function update() {
      select.value=reviews[key]||'unreviewed';
      note.textContent=reviews[key]?'Saved human assessment':key===checkedPair
        ?'Checked agreement on the direction of the finding':a&&b?'Checked study scope':'Evidence review pending';
    }
    select.addEventListener('change',()=>{
      if(select.value==='unreviewed') delete reviews[key]; else reviews[key]=select.value;
      try {localStorage.setItem(storage,JSON.stringify(reviews));}catch{}
      reviewCache=null;
      update();
      requestDraw();
    });
    update();
    if(source==='papers') pair.append(el('label','','assessment',dom('span','Your assessment'),select));
    return pair;
  }

  function renderComparison() {
    const ids=[...picks], body=find('comparison');
    find('summary-meta').textContent=count(ids.length,'selected '+kind());
    const cards=el('div','','evidence-grid',...ids.map(summaryCard));
    cards.dataset.columns=ids.length;
    body.replaceChildren(cards);
    if(ids.length>1) {
      const grid=dom('div','','pair-grid');
      ids.forEach((left,i)=>ids.slice(i+1).forEach((right,j)=>grid.append(comparisonPair(left,right,`${kind()==='paper'?'Papers':'Pages'} ${i+1} & ${i+j+2}`))));
      body.append(el('section','','pair-section',dom('h3','How they relate'),
        dom('p','Similarity is MiniLM cosine (−1 to 1). Compare the question and evidence before judging agreement.','pair-intro'),
        grid,...(source==='papers'?[dom('p','Comparable agreement and disagreement assessments affect map colour when the papers are text neighbours.','pair-intro')]:[])));
    }
  }

  function setupDraft() {
    const dialog=find('compare-dialog');
    find('close-group').onclick=closeGroup;
    canvas.addEventListener('pointerleave',()=>{find('hover').textContent=mapHint();});
    find('close-summary').onclick=()=>dialog.close();
    dialog.addEventListener('click',event=>{if(event.target===dialog)dialog.close();});
    find('view-summary').onclick=()=>{renderComparison();dialog.showModal();};
    find('highlight').onchange=refreshHighlight;
    find('colour').addEventListener('change',()=>{colourLenses[source]=find('colour').value;});
    find('detail').addEventListener('input',()=>{find('hover').textContent=mapHint();});
    find('naming').onchange=()=>{renderGroup();requestDraw();};
    find('search').oninput=()=>{showingExample=false;renderSearch();};
    find('search').onfocus=renderSearch;
    function clearSearch() {showingExample=false;find('search').value='';renderSearch();}
    find('search-close').onclick=clearSearch;
    find('checked-example').onclick=()=>{
      showingExample=true;
      find('search').value='';
      find('search').focus();
      renderSearch();
    };
    document.addEventListener('click',event=>{
      if(!event.target.closest('.finder,#checked-example')){
        find('search-results').hidden=true;
        find('search-close').hidden=true;
      }
      if(!event.target.closest('.settings')) document.querySelector('.settings').open=false;
    });
    document.addEventListener('keydown',event=>{
      if(event.key!=='Escape'||dialog.open) return;
      if(!find('search-results').hidden) clearSearch();
      else closeGroup();
    });
  }

  const canvas = find('map');
  const paint = canvas.getContext('2d');
  const cache = new Map();
  const pointers = new Map();
  const quantity = new Intl.NumberFormat('en-GB');
  const palette = ['#5888b1','#91acc3','#dadbd3','#d9947f','#b4513a'];
  const archivedStorage = 'spatial-research-atlas-reviews-v1';
  const storage = 'spatial-drafts-reviews-v1';
  const labels = {agree:'Comparable agreement', disagree:'Comparable disagreement', scope:'Different questions'};
  let reviews, source = 'papers', index, active = null;
  let camera = {x:.5,y:.5,zoom:1}, drawn = [], width = 1, height = 1, frame = 0;
  let moved = false, reviewCache = null, recordIds;
  try { reviews = JSON.parse(localStorage.getItem(storage) || localStorage.getItem(archivedStorage) || '{}') || {}; }
  catch { reviews = {}; }

  const clamp = (x, lo = 0, hi = 1) => Math.max(lo, Math.min(hi, x));
  const snapshot = () => data[source];
  const count = (n, word) => `${quantity.format(n)} ${word}${n === 1 ? '' : 's'}`;
  const formatDate = (value, precision = 'day') => new Intl.DateTimeFormat('en-GB', {
    timeZone:'UTC', year:'numeric', ...(precision !== 'year' ? {month:'short'} : {}),
    ...(precision === 'day' ? {day:'numeric'} : {})
  }).format(new Date(value));

  function dom(tag, text = '', className = '') {
    const element = document.createElement(tag);
    element.textContent = text;
    element.className = className;
    return element;
  }

  function button(label, click, className = '') {
    const element = dom('button', label, className);
    element.type = 'button';
    element.addEventListener('click', click);
    return element;
  }

  function link(label, url) {
    const anchor = dom('a', label);
    anchor.href = url;
    anchor.target = '_blank';
    anchor.rel = 'noopener noreferrer';
    return anchor;
  }

  function recordLink(id) {
    const record = snapshot().records[id];
    return source === 'wiki' ? `https://simple.wikipedia.org/w/index.php?oldid=${record[5]}`
      : `https://pubmed.ncbi.nlm.nih.gov/${record[0]}/`;
  }

  function spatialIndex(dataset, method) {
    const coords = dataset.maps[method], records = dataset.records, points = [];
    const varieties = Array.from({length:13},()=>[]);
    let maxReach = 1;
    for (let i = 0; i < records.length; i += 1) {
      const x = coords[i*2] / 65535, y = coords[i*2+1] / 65535;
      const angle = Math.atan2(y-.5, x-.5), r = .075+.38 * records[i][9] / 255;
      points.push({x,y, tx:.5+Math.cos(angle)*r, ty:.5+Math.sin(angle)*r});
      maxReach = Math.max(maxReach, records[i][4] || 0);
    }
    function make(ids, depth, x0, y0, span) {
      let x=0,y=0,tx=0,ty=0,reach=0;
      const topics = new Uint32Array(dataset.topicNames.length);
      for (const i of ids) {
        const p=points[i], row=records[i];
        x+=p.x; y+=p.y; tx+=p.tx; ty+=p.ty; reach+=row[4] || 0;
        topics[row[6]]++;
      }
      const size = ids.length;
      const top = topics.indexOf(Math.max(...topics));
      let second = -1;
      for (let i=0;i<topics.length;i+=1) {
        if (i!==top && (second<0 || topics[i]>topics[second])) second=i;
      }
      if (second<0 || topics[second]/size<.12 || topics[top]/size>=.8) second=-1;
      const diversity = 1-topics.reduce((sum,n)=>sum+(n/size)**2,0);
      if (size>1) varieties[depth].push(diversity);
      const node = {ids, depth, size, x:x/size, y:y/size, tx:tx/size, ty:ty/size, reach,
        colour:size === 1 ? records[ids[0]][7]/255 : diversity, top, second, children:null};
      if (size>1 && depth<12) {
        const half=span/2, cells=[[],[],[],[]];
        for (const i of ids) {
          const p=points[i];
          const key=Number(p.x>=x0+half)+2*Number(p.y>=y0+half);
          cells[key].push(i);
        }
        node.children=cells.map((ids,key)=>ids.length ? make(ids,depth+1,x0+(key%2)*half,y0+(key>>1)*half,half) : null)
          .filter(Boolean);
      }
      return node;
    }
    const tree=make(records.map((_,i)=>i),0,0,0,1);
    const ranges=varieties.map(layer=>{
      layer.sort((a,b)=>a-b);
      return layer.length>2 ? [layer[Math.floor((layer.length-1)*.12)],layer[Math.ceil((layer.length-1)*.88)]] : [0,1];
    });
    return {tree, points, maxReach, ranges};
  }

  function sizeCanvas() {
    const bounds=canvas.getBoundingClientRect(), density=Math.min(devicePixelRatio || 1,2);
    width=bounds.width; height=bounds.height;
    canvas.width=Math.max(1,Math.round(width*density)); canvas.height=Math.max(1,Math.round(height*density));
    paint.setTransform(density,0,0,density,0,0);
    requestDraw();
  }

  const scale = () => Math.min(width,height)*.99*camera.zoom;
  const pixel = (x,y) => [(x-camera.x)*scale()+width/2,(y-camera.y)*scale()+height/2];
  const timeWeight = () => Number(find('recency').value)/100;
  const position = (point,t) => [point.x+(point.tx-point.x)*t,point.y+(point.ty-point.y)*t];
  const short = (title, max=47) => title.length>max ? title.slice(0,max-1).replace(/\s+\S*$/,'')+'…' : title;

  function selectedTitle(group) {
    if (group.size===1) return snapshot().records[group.ids[0]][1];
    if (find('naming').value==='representative') return snapshot().records[representative(group)][1];
    const names=source==='papers'?paperTopicNames:snapshot().topicNames;
    return group.second>=0 ? `${names[group.top]} · ${names[group.second]}` : names[group.top];
  }

  function leaf(id) {
    const row=snapshot().records[id];
    return {...index.points[id],ids:[id],size:1,reach:row[4]||0,colour:row[7]/255,top:row[6],children:null};
  }

  function reviewMarks() {
    if (reviewCache) return reviewCache;
    const tally=new Map();
    for (const [key,value] of Object.entries({[checkedPair]:'agree',...reviews})) {
      const [name,left,right]=key.split('/');
      if (name!==source || !['agree','disagree'].includes(value)) continue;
      if (!recordIds.has(left) || !recordIds.has(right)) continue;
      if (key!==checkedPair && !isNeighbour(recordIds.get(left), recordIds.get(right))) continue;
      for (const id of [recordIds.get(left),recordIds.get(right)]) {
        const entry=tally.get(id)||[0,0];
        entry[0]+=1;
        entry[1]+=Number(value==='disagree');
        tally.set(id,entry);
      }
    }
    reviewCache=tally;
    return tally;
  }

  function fill(group) {
    if (find('colour').value==='alignment') return textAlignmentPaint(group);
    if (find('colour').value==='text') {
      if (group.size===1) return palette[Math.round(group.colour*4)];
      const [low,high]=index.ranges[group.depth];
      const heat=high-low>.025 ? clamp((group.colour-low)/(high-low)) : group.colour;
      return palette[Math.round(heat*4)];
    }
    if (source==='wiki') return wikiPaint(group);
    const [total,disagreements]=groupReviews(group);
    return total ? palette[Math.round(4*disagreements/total)] : mapStyle.unknown;
  }

  function groupReviews(group) {
    let total=0, disagreements=0;
    const marks=reviewMarks();
    for (const id of group.ids) {
      const row=marks.get(id);
      if (row) {total+=row[0]; disagreements+=row[1];}
    }
    return [total,disagreements];
  }

  function requestDraw() {
    if (!frame) frame=requestAnimationFrame(draw);
  }

  function draw() {
    frame=0;
    if (!index || !width || !height) return;
    paint.clearRect(0,0,width,height);
    const detail=Number(find('detail').value);
    const depth=clamp(2+detail+Math.floor(Math.log2(camera.zoom)),0,12);
    const t=timeWeight(), display=[];
    function place(group) {
      const [x,y]=pixel(...position(group,t));
      if (x>-32 && x<width+32 && y>-32 && y<height+32) display.push({group,x,y,r:0});
    }
    function visit(group) {
      if (detail===6) {for (const id of group.ids) place(leaf(id));}
      else if (group.depth>=depth || !group.children) place(group);
      else for (const child of group.children) visit(child);
    }
    visit(index.tree);
    let largest=1,maxReach=index.maxReach,groups=0,articles=0;
    for (const {group} of display) {
      largest=Math.max(largest,group.size);
      maxReach=Math.max(maxReach,group.reach);
      if (group.size>1) groups++; else articles++;
    }
    const sizeMode=find('size').value;
    const alignmentMode=find('colour').value==='alignment';
    const scaleDot=Math.min(1,Math.min(width,height)/620);
    const marks=alignmentMode?reviewMarks():null;
    for (const item of display) {
      const ids=item.group.ids;
      item.picked=ids.some(id=>picks.has(id));
      item.lit=ids.some(id=>highlighted.has(id));
      item.reviewed=marks?.size ? reviewStroke(...groupReviews(item.group)) : null;
      item.bringForward=Number(item.lit)+Number(Boolean(item.reviewed))*2+Number(item.picked)*4;
    }
    display.sort((a,b)=>a.bringForward-b.bringForward||b.group.size-a.group.size||b.group.reach-a.group.reach);
    for (const item of display) {
      const {group,x,y,picked,lit,reviewed}=item;
      paint.globalAlpha=highlighted.size&&!lit&&!picked ? .25 : 1;
      const reach=sizeMode==='reach'||(sizeMode==='auto'&&group.size===1);
      const r=item.r=reach ? (group.size>1?8:1.5*scaleDot)+(group.size>1?19:6.5*scaleDot)*Math.log1p(group.reach)/Math.log1p(group.size>1?maxReach:index.maxReach)
        : group.size===1 ? 2.1*scaleDot : 5.8+15*Math.sqrt(group.size/largest);
      paint.beginPath(); paint.arc(x,y,r,0,Math.PI*2);
      const colour=fill(group); paint.fillStyle=colour; paint.fill();
      const selected=group===active || picked || lit;
      paint.lineWidth=selected?2.6:.8;
      paint.strokeStyle=selected?mapStyle.selected:mapStyle.stroke;
      if (group.size>1 || selected) paint.stroke();
      if (reviewed) {
        paint.beginPath(); paint.arc(x,y,Math.max(3.1,r)+3.1,0,Math.PI*2);
        paint.strokeStyle=reviewed;paint.lineWidth=1.65;paint.stroke();
      }
      if (group.size>1 && r>11) {
        paint.fillStyle=['#b4513a','#5888b1'].includes(colour)?'#fff':'#172d24'; paint.textAlign='center'; paint.textBaseline='middle';
        paint.font='700 10px system-ui'; paint.fillText(quantity.format(group.size),x,y);
      }
    }
    paint.globalAlpha=1;
    paint.font='650 12px system-ui'; paint.textAlign='center'; paint.textBaseline='top';
    const areas=[];
    for (const item of display.filter(({group})=>group.size>1).sort((a,b)=>b.group.size-a.group.size).slice(0,width<500?8:14)) {
      const {x,y,r,group}=item, title=short(selectedTitle(group).split(' · ')[0],30);
      const w=paint.measureText(title).width+8, top=y+r+4;
      if (x-w/2<2 || x+w/2>width-2 || top+15>height || top<1) continue;
      if (areas.some(a=> Math.abs(a.x-x)<(w+a.w)/2 && Math.abs(a.y-top)<17)) continue;
      if (display.some(other=>other!==item && Math.abs(other.x-x)<w/2+other.r && Math.abs(other.y-(top+7))<7+other.r)) continue;
      areas.push({x,y:top,w});
      paint.fillStyle=mapStyle.labelBackground; paint.fillRect(x-w/2,top-1,w,15);
      paint.fillStyle=mapStyle.labelInk; paint.fillText(title,x,top);
    }
    drawn=display;
    find('visible').textContent=`${count(groups,'group')} · ${count(articles,'individual record')} in view · ${camera.zoom.toFixed(1)}×`;
    renderNearby();
  }

  function renderNearby() { renderRegions(); }

  function pairKey(left,right) {
    const records=snapshot().records;
    return [source,...[records[left][0],records[right][0]].sort()].join('/');
  }

  function selection() { renderGroup(); }
  function choose(group) {
    if (group.size===1) {togglePick(group.ids[0]);return;}
    active=group; groupPage=0; selection(); requestDraw();
    find('status').textContent=selectedTitle(group);
  }

  function zoomGroup(group) {
    closeGroup();
    const t=timeWeight();
    [camera.x,camera.y]=position(group,t);
    camera.zoom=clamp(camera.zoom*2,1,128);
    if (Number(find('detail').value)<3) {find('detail').value='3';updateSliders();}
    requestDraw();
  }

  function changeZoom(factor,x=width/2,y=height/2) {
    const previous=scale(), wa=camera.x+(x-width/2)/previous, wb=camera.y+(y-height/2)/previous;
    camera.zoom=clamp(camera.zoom*factor,.8,128);
    camera.x=wa-(x-width/2)/scale(); camera.y=wb-(y-height/2)/scale();
    requestDraw();
  }

  function reset() {camera={x:.5,y:.5,zoom:1};requestDraw();}

  function hit(x,y) {
    let best=null,distance=Infinity;
    for(const item of drawn) {
      const r=Math.max(item.r,8), d=Math.hypot(x-item.x,y-item.y);
      if (d<=r&&d<distance) {best=item.group;distance=d;}
    }
    return best;
  }

  function point(event) {
    const box=canvas.getBoundingClientRect();
    return {x:event.clientX-box.left,y:event.clientY-box.top};
  }

  canvas.addEventListener('wheel',event=>{
    event.preventDefault();
    const {x,y}=point(event);
    changeZoom(Math.exp(-clamp(event.deltaY,-160,160)*.0028),x,y);
  },{passive:false});
  canvas.addEventListener('pointerdown',event=>{
    if (event.button!==0) return;
    if (!pointers.size) moved=false;
    else moved=true;
    const position=point(event);
    pointers.set(event.pointerId,{...position,startX:position.x,startY:position.y});
    if (document.activeElement===find('search')) find('search').blur();
    canvas.setPointerCapture(event.pointerId);
  });
  canvas.addEventListener('pointermove',event=>{
    const {x,y}=point(event), prior=pointers.get(event.pointerId);
    if (prior) {
      if (pointers.size===1) {
        camera.x-=(x-prior.x)/scale(); camera.y-=(y-prior.y)/scale();
        moved=moved||Math.hypot(x-prior.startX,y-prior.startY)>4;
      } else if (pointers.size===2) {
        const other=[...pointers.entries()].find(([key])=>key!==event.pointerId)[1];
        const before=Math.hypot(other.x-prior.x,other.y-prior.y);
        camera.x-=(x-prior.x)/(2*scale());camera.y-=(y-prior.y)/(2*scale());
        if (before>0) changeZoom(Math.hypot(other.x-x,other.y-y)/before,(other.x+x)/2,(other.y+y)/2);
      }
      pointers.set(event.pointerId,{...prior,x,y});
      requestDraw();
    } else if(event.pointerType!=='touch') {
      const group=hit(x,y);
      canvas.style.cursor=group?'pointer':'grab';
      find('hover').textContent=group?short(selectedTitle(group),95):mapHint();
    }
  });
  canvas.addEventListener('pointerup',event=>{
    const tracked=pointers.delete(event.pointerId);
    if (tracked && !moved && !pointers.size) {
      const {x,y}=point(event), group=hit(x,y);
      if(group) choose(group);
    }
  });
  canvas.addEventListener('pointercancel',event=>{pointers.delete(event.pointerId);moved=true;});

  canvas.addEventListener('keydown',event=>{
    const delta=.16/camera.zoom, key=event.key;
    if (key==='+'||key==='=') changeZoom(1.4);
    else if(key==='-') changeZoom(1/1.4);
    else if(key==='ArrowLeft') camera.x-=delta;
    else if(key==='ArrowRight') camera.x+=delta;
    else if(key==='ArrowUp') camera.y-=delta;
    else if(key==='ArrowDown') camera.y+=delta;
    else if(key==='Home') reset();
    else return;
    event.preventDefault();requestDraw();
  });

  function renderLegend() {renderMapKey();}

  function updateSliders() {
    const level=Number(find('detail').value), age=Number(find('recency').value);
    find('detail-value').textContent=level===0?'Overview':level===6?'All individual records':`Level ${level} of 6`;
    find('recency-value').textContent=age?`${age}%`:'Off';
    find('detail').setAttribute('aria-valuetext',find('detail-value').textContent);
    find('recency').setAttribute('aria-valuetext',find('recency-value').textContent);
    requestDraw();
  }

  function load() {
    syncSource();
    const mode=find('method').value, key=`${source}/${mode}`, dataset=snapshot();
    if(!cache.has(key)) cache.set(key,spatialIndex(dataset,mode));
    index=cache.get(key);active=null;reviewCache=null;
    recordIds=new Map(dataset.records.map((row,i)=>[row[0],i]));
    for(const id of ['wiki','papers']) find(id).setAttribute('aria-pressed',String(id===source));
    find('method').options[0].textContent=source==='wiki'?'Text + links':'Text + citations';
    find('method').options[3].textContent=source==='wiki'?'Link proximity':'Citation proximity';
    find('dataset-count').textContent=`${count(dataset.records.length,source==='wiki'?'Simple English Wikipedia page':'research paper')} · ${formatDate(dataset.stamp)} snapshot`;
    const description=source==='wiki'
      ? 'Pages sampled from the first part of a Simple English Wikipedia dump, prioritising health, cognition and related topics. '
        + (dataset.reachWindow==='hour' ? 'Size uses Wikimedia page views from 18 November 2026, 12:00–13:00 UTC.'
          : 'This snapshot has Wikipedia page-view counts pending.')
      : 'PubMed journal articles on dementia, Alzheimer disease or cognitive impairment from 2020 onward. Citation counts and references come from NIH iCite.';
    find('source-details').replaceChildren(document.createTextNode(
      `${description} ${quantity.format(dataset.textCoverage)} records have text beyond the title. ${count(dataset.direct,'direct tie')} within this sample. `),
      link(source==='wiki'?'Wikipedia dump':'PubMed query',dataset.query));
    renderLegend();selection();reset();
  }
  for(const id of ['wiki','papers']) find(id).addEventListener('click',()=>{if(source!==id){source=id;load();}});
  find('method').addEventListener('change',load);
  for(const id of ['size','colour']) find(id).addEventListener('change',()=>{renderLegend();requestDraw();});
  for(const id of ['detail','recency']) find(id).addEventListener('input',updateSliders);
  find('minus').addEventListener('click',()=>changeZoom(1/1.45));
  find('plus').addEventListener('click',()=>changeZoom(1.45));
  find('reset').addEventListener('click',reset);
  setupDraft();
  new ResizeObserver(sizeCanvas).observe(canvas);
  updateSliders();load();
  document.querySelector('.workspace').inert = false;
  document.querySelector('.source-switch').inert = false;
  find('atlas-load').hidden = true;
})().catch(error => {
  document.getElementById('atlas-load').textContent = 'The map could not load. Reload the page to try again.';
  console.error(error);
});
