'use strict';

const root = document.querySelector('#app');
const modal = document.querySelector('#modal');
const modalTitle = document.querySelector('#modal-title');
const modalContent = document.querySelector('#modal-content');
const toast = document.querySelector('#toast');
const labels = {unit:'Champion',spell:'Spell',structure:'Structure',tower:'King'};
const lanes = {L:'Αριστερά', C:'Κέντρο', R:'Δεξιά'};
const titles = {attack:'Επίθεση',defend:'Άμυνα',reaction:'Αντιδράσεις',resources:'Lands',finished:'Τέλος'};
const fronts = {F:'Front',B:'Back'};
const tone = {hidden:'Hidden',shield:'Shield',wound:'Wound',poison:'Poison',burn:'Burn',frozen:'Freeze',root:'Root',stun:'Stun',no_move:'Stationary',no_core:'No Core'};
let catalog, session, state, selected, toastTimer, sending=false, split=false, disconnected=false;
const params = new URLSearchParams(location.search);
const requestedRoom = (params.get('room') || '').toUpperCase().slice(0,7);
try { session=JSON.parse(sessionStorage.getItem('hog-session')); } catch { session=null; }
if (session && requestedRoom && session.room!==requestedRoom) session=null;
let draft={king:'Aegeon',deck:[]};
let landDraft={round:0,add:'Order',remove:null};
const filters={query:'',faction:'',kind:''};

function node(tag,cls='',str) {
  const x=document.createElement(tag);
  if(cls) x.className=cls;
  if(str!==undefined) x.textContent=str;
  return x;
}
function join(parent,...children){ parent.append(...children.filter(Boolean));return parent; }
function button(name,fn,cls='btn'){
  const b=node('button',cls,name);b.type='button';b.addEventListener('click',fn);return b;
}
function badge(str,variant=''){ return node('span',`badge ${variant}`,str); }
function select(list,selectedValue,label){
  const s=node('select');s.setAttribute('aria-label',label);
  for(const item of list){const [value,name]=Array.isArray(item)?item:[item,item];const o=node('option','',name);o.value=value;s.append(o);}
  s.value=selectedValue;
  return s;
}
function tell(message){
  toast.textContent=message;toast.hidden=false;clearTimeout(toastTimer);
  toastTimer=setTimeout(()=>{toast.hidden=true;},4800);
}
async function api(path,body,credentials=session){
  const headers={};
  if(credentials?.token) headers.Authorization=`Bearer ${credentials.token}`;
  if(body!==undefined) headers['Content-Type']='application/json';
  const response=await fetch(path,{headers,method:body===undefined?'GET':'POST',body:body===undefined?undefined:JSON.stringify(body),cache:'no-store'});
  const data=await response.json();
  if(!response.ok) throw Object.assign(new Error(data.error||'Το αίτημα δεν ολοκληρώθηκε.'),{status:response.status});
  return data;
}
function roomURL(){ return `/api/rooms/${session.room}`; }
function remember(value){
  session=value;state=null;selected=null;split=false;
  if(value){
    sessionStorage.setItem('hog-session',JSON.stringify(value));
    const url=new URL(location.href);url.search='';url.searchParams.set('room',value.room);
    history.replaceState(null,'',url);
  }else sessionStorage.removeItem('hog-session');
}
function apply(view){
  if(state && view.rev<state.rev)return;
  if(state?.rev===view.rev && !disconnected) return;
  const first=!state || state.stage!==view.stage;
  if(first && view.stage==='lobby' && view.yourDeck) draft={king:view.yourKing,deck:view.yourDeck.slice()};
  if(first || !view.hand?.includes(selected) || !view.plays?.[selected]){selected=null;split=false;}
  disconnected=false;state=view;render();
}
async function poll(){
  if(!session || sending)return;
  const mine=session;
  try{
    const view=await api(roomURL());
    if(session===mine) apply(view);
  }catch(err){
    if(session!==mine)return;
    if(err.status===404 || err.status===401){remember(null);tell(err.message);render();}
    else if(!disconnected){disconnected=true;tell('Αποσυνδέθηκε ο server. Νέα προσπάθεια σύνδεσης…');render();}
  }
}
async function enter(name,code){
  if(sending)return;sending=true;
  try{remember(await api(code?`/api/rooms/${code}/join`:'/api/rooms',{name},null));}
  catch(err){tell(err.message);}
  finally{sending=false;}
  await poll();
}
async function action(payload){
  if(sending || disconnected || !state)return;
  sending=true;
  try { apply(await api(`${roomURL()}/action`,{rev:state.rev,round:state.round,...payload})); }
  catch(err){tell(err.message);}
  finally { sending=false; }
  await poll();
}
function invitation(){
  const url=new URL(location.href);url.search='';url.searchParams.set('room',state.room);
  navigator.clipboard?.writeText(url.href).then(()=>tell('Αντιγράφηκε ο σύνδεσμος πρόσκλησης.'),()=>showLink(url.href));
  if(!navigator.clipboard)showLink(url.href);
}
function showLink(link){
  const input=node('input');input.readOnly=true;input.value=link;input.style.width='100%';
  showModal('Σύνδεσμος πρόσκλησης',input);input.focus();input.select();
}
function showModal(title,content){
  modalTitle.textContent=title;modalContent.replaceChildren(content);
  if(!modal.open)modal.showModal();
}
document.querySelector('#modal-close').onclick=()=>modal.close();
modal.addEventListener('click',(e)=>{if(e.target===modal)modal.close();});

function artImage(src,cls){const i=node('img',cls);i.src=src;i.alt='';i.loading='lazy';i.decoding='async';return i;}
function cardView(c,fn,{mini=false,active=false,usable=false}={}){
  const cl=['card',mini?'mini':'',c.frame?'has-frame':'',c.image?'':'placeholder',active?'chosen':'',usable?'usable':''].join(' ');
  const b=button('',fn,cl);b.title=c.name;
  b.setAttribute('aria-label',c.name);
  if(active)b.setAttribute('aria-pressed','true');
  if(c.image) b.append(artImage(c.image,'card-art'));
  else b.append(node('span','sigil',c.kind==='tower'?'♜':c.kind==='spell'?'✦':c.faction.slice(0,1)));
  if(c.frame) b.append(artImage(c.frame,'card-frame'));
  b.append(node('span','card-shade'));
  b.append(node('span','cost',c.kind==='tower'?'♜':String(c.force)));
  const tail=node('span','card-tail');
  if(c.frame && !mini){
    b.append(node('span','nameplate',c.name));
    if(c.ability)b.append(node('span','ability-preview',c.ability.split(' *(')[0].split(':')[0]));
  }else tail.append(node('span','card-title',c.name));
  if(!mini)tail.append(node('span','card-meta',c.faction));
  const stats=node('span','stats');
  if(c.kind==='spell')stats.append(node('span','',c.land.join(' / ')));
  else if(c.kind==='tower')stats.append(node('span','',c.starting||'King'));
  else for(const [k,v] of [['ATK',c.attack],['HP',c.health],['CORE',c.core]]){
    const f=node('span','');join(f,node('b','',String(v)),document.createTextNode(` ${k}`));stats.append(f);
  }
  tail.append(stats);b.append(tail);return b;
}
function inspect(name,unit){
  const c=catalog.cards[name];
  if(!c){showModal(name,node('p','muted',unit?`${unit.attack} ATK · ${unit.hp} Health · ${unit.core} Core`:'Token'));return;}
  const pane=node('div','peek');const text=node('section');
  const tags=node('div','controls');
  for(const t of [labels[c.kind],c.role,c.type,c.damage,c.rarity,c.land.join(' / ')].filter(Boolean))tags.append(badge(t));
  text.append(tags);
  if(unit)text.append(node('p','',`${unit.attack} ATK · ${unit.hp}/${unit.maxHp} Health · ${unit.core} Core${unit.flags.length?' · '+unit.flags.map(f=>tone[f]).join(', '):''}`));
  for(const [label,body] of [['Ability',c.ability],['Synergy',c.synergy],['Interaction',c.interaction]])if(body){
    text.append(join(node('div','effect'),node('strong','',label),node('p','',body.replaceAll('*',''))));
  }
  if(!c.image) text.append(node('small','', 'Προσωρινή εικονογράφηση'));
  if(state?.stage==='lobby' && !state.ready[state.seat] && c.kind!=='tower'){
    const inDeck=draft.deck.includes(name);
    const b=button(inDeck?'Αφαίρεση από το deck':'Προσθήκη στο deck',()=>{toggleDeck(name);modal.close();},'btn gold');
    b.disabled=!inDeck && draft.deck.length===10;text.append(b);
  }
  showModal(name,join(pane,cardView(c,()=>{}),text));
}
function gallery(change,isDeck=false){
  const local=isDeck?filters:{query:'',faction:'',kind:''};
  const host=node('div','');const search=node('input');search.type='search';search.placeholder='Αναζήτηση κάρτας';search.value=local.query;search.setAttribute('aria-label','Αναζήτηση κάρτας');
  const f=select([['','Όλες οι φατρίες'],...catalog.kings],local.faction,'Φατρία');
  const k=select([['','Όλοι οι τύποι'],...Object.entries(labels).filter(([id])=>!isDeck || id!=='tower')],local.kind,'Τύπος κάρτας');
  const grid=node('div','cards');const count=node('div','art-caption');
  function populate(){
    const q=local.query.trim().toLocaleLowerCase();const c=Object.values(catalog.cards).filter(x=>
      (!isDeck || x.kind!=='tower') && (!local.kind || x.kind===local.kind) && (!local.faction || x.faction===local.faction) &&
      (!q || [x.name,x.role,x.type].join(' ').toLocaleLowerCase().includes(q)));
    count.textContent=`${c.length} κάρτες`;
    grid.replaceChildren(...c.map(x=>{
      const active=isDeck && draft.deck.includes(x.name);
      return join(node('div','card-entry'),cardView(x,()=>inspect(x.name),{active}),isDeck&&change?button(active?'− Αφαίρεση':'+ Στο deck',()=>toggleDeck(x.name),'quiet small'):null);
    }));
  }
  search.oninput=()=>{local.query=search.value;populate();};f.onchange=()=>{local.faction=f.value;populate();};k.onchange=()=>{local.kind=k.value;populate();};
  join(host,join(node('div','filters'),search,f,k),count,grid);populate();return host;
}
document.querySelector('#catalog-btn').onclick=()=>{if(catalog) showModal('Συλλογή καρτών',gallery(false));};

function front(){
  const shell=node('div','section');const layout=node('div','landing');const rooms=node('section','rooms');
  join(rooms,node('p','eyebrow','ΙΔΙΩΤΙΚΗ ΠΑΡΤΙΔΑ · 1V1'),node('h1','',requestedRoom?'Πρόσκληση σε μονομαχία':'Τραπέζι μονομαχίας'));
  const form=node('form','fields');const name=node('input');name.id='player-name';name.maxLength=26;name.placeholder='Το όνομά σου';name.autocomplete='nickname';
  const code=node('input');code.id='room-code';code.maxLength=7;code.placeholder='Κωδικός 7 χαρακτήρων';code.value=requestedRoom;code.autocomplete='off';
  const create=button('Δημιουργία τραπεζιού',()=>enter(name.value,null),'btn gold');
  const joinButton=button('Είσοδος',()=>{
    const id=code.value.trim().toUpperCase();if(!/^[A-Z2-9]{7}$/.test(id)){tell('Χρειάζεται έγκυρος κωδικός 7 χαρακτήρων.');code.focus();return;}enter(name.value,id);
  },requestedRoom?'btn gold':'btn');
  form.onsubmit=(e)=>{e.preventDefault();(code.value.trim()?joinButton:create).click();};
  join(form,join(node('label','field-label','Όνομα παίκτη'),name),join(node('div','join'),join(node('label','field-label','Κωδικός τραπεζιού'),code),joinButton),requestedRoom?null:create);
  if(requestedRoom)form.append(button('Νέο τραπέζι',()=>enter(name.value,null),'quiet'));
  rooms.append(form);
  const preview=node('section','catalog-shell');
  const spot=node('div','spotlight');
  const names=['Iole Starwing','Kragas Fourfist','Hilder Ironshot','Pipwick Geargrin'];
  for(const n of names) if(catalog.cards[n])spot.append(join(node('div','card-entry'),cardView(catalog.cards[n],()=>inspect(n))));
  join(preview,join(node('div','header-row'),join(node('div'),node('p','eyebrow','HEROES OF GEA'),node('h2','','Συλλογή')),button('Όλες οι κάρτες',()=>showModal('Συλλογή καρτών',gallery(false)),'btn')),spot,
    node('p','art-caption','135 Champions · 16 Spells · 16 Structures · 16 Kings'));
  return join(shell,join(layout,rooms,preview));
}
function toggleDeck(name){
  if(draft.deck.includes(name)) draft.deck=draft.deck.filter(n=>n!==name);
  else if(draft.deck.length===10){tell('Το deck έχει ήδη 10 κάρτες.');return;}
  else draft.deck=[...draft.deck,name];
  render();
}
function preset(kind){draft.deck=catalog.presets[draft.king][kind].slice();render();}
function lobby(){
  const ready=state.ready[state.seat];const other=1-state.seat;
  const shell=node('div','section');
  const header=join(node('div','header-row'),join(node('div'),node('p','eyebrow','ΙΔΙΩΤΙΚΟ ΤΡΑΠΕΖΙ'),node('h1','','Επιλογή deck')),
    join(node('div','join-info'),node('span','room-code',state.room),button('Πρόσκληση',invitation,'btn'),badge(state.connected[other]?(state.ready[other]?`${state.names[other]} · Έτοιμος`:`${state.names[other]} · Στο τραπέζι`):'Αναμονή αντιπάλου')));
  const board=node('div','deck-layout');
  const library=join(node('section','catalog-shell'),node('h2','','Κάρτες'),gallery(!ready,true));
  const aside=join(node('aside','deck-panel'),node('h2','','Το deck σου'));
  const king=select(catalog.kings,draft.king,'King');king.disabled=ready;
  king.onchange=()=>{draft.king=king.value;};
  join(aside,join(node('label','field-label','King'),king),join(node('div','controls'),button('Αρχικό deck',()=>preset('core'),'btn small'),button('Rotation',()=>preset('rotation'),'btn small')));
  for(const x of aside.querySelectorAll('button'))x.disabled=ready;
  const list=node('ol','deck-list');
  for(const [idx,n] of draft.deck.entries())list.append(join(node('li'),node('span','muted',String(idx+1)),node('span','',n),ready?null:button('−',()=>toggleDeck(n),'quiet small')));
  const b=ready?button('Επεξεργασία',()=>action({kind:'edit'})):button('Έτοιμος',()=>action({kind:'ready',king:draft.king,deck:draft.deck}),'btn gold');
  b.disabled=(!ready && draft.deck.length!==10) || disconnected;
  return join(shell,header,join(board,library,join(aside,list,join(node('div','controls'),badge(`${draft.deck.length} / 10`),b),ready?node('p','art-caption','Έτοιμος · Αναμονή αντιπάλου'):null)));
}
function player(seat,own){
  const p=state.players[seat];const meta=node('div');
  join(meta,node('strong','',`${state.names[seat]}${own?' · Εσύ':''}`),node('small','',`${p.king} · ${p.handCount} στο χέρι · ${p.drawCount} στο deck · ${p.discardCount} discard`));
  const resources=join(node('div',''),node('span','resource',`${p.force} Force`),node('div','muted',Object.entries(p.lands).filter(([,v])=>v).map(([k,v])=>`${v} ${k}`).join(' · ')));
  return join(node('div',`player ${own?'you':''}`),meta,resources);
}
function tower(seat,lane,own){
  const hp=state.players[seat].towers[lane==='C'?'K':lane];
  return join(node('div',`tower ${own?'self':''} ${!hp?'zero':''}`),node('span','',lane==='C'?'♜ King':'▴ Side'),node('strong','',hp?String(hp):'0'));
}
function slot(seat,lane,pos){
  const options=state.plays[selected];
  const valid=seat===state.seat && options?.kind==='deploy' && (!split || (pos==='F' && lane!=='C'));
  const units=state.units.filter(u=>u.seat===seat&&u.lane===lane&&u.pos===pos);
  const x=node('div',`slot ${valid?'can-place':''} ${!units.length?'empty':''}`);x.dataset.label=fronts[pos];
  for(const u of units){
    const target=options?.kind==='spell' && options.options.some(t=>t.target===u.id || t.ally===u.id);
    const b=button('',()=>inspect(u.name,u),`token ${target?'target':''} ${u.flags.includes('hidden')?'hidden-unit':''}`);
    b.title=`${u.name} · ${u.attack} ATK · ${u.hp} HP · ${u.core} Core${u.flags.length?' · '+u.flags.map(f=>tone[f]).join(', '):''}`;
    b.setAttribute('aria-label',b.title);
    const c=catalog.cards[u.name];if(c?.image) b.append(artImage(c.image,''));
    b.append(join(node('span','',u.name),node('small','',`${u.attack} ATK · ${u.hp} HP`)));x.append(b);
  }
  if(valid){
    const b=button(`${lanes[lane]} · ${fronts[pos]}`,()=>action({kind:'play',card:selected,lane,pos,split:split?(lane==='L'?'R':'L'):null}),'slot-action');
    b.dataset.lane=lane;b.dataset.pos=pos;x.append(b);
  }
  return x;
}
function field(){
  const s=state.seat,o=1-s;const table=node('div','tabletop');
  const grid=node('div','board');grid.setAttribute('aria-label','Τρία lanes');
  for(const [id,n] of Object.entries(lanes)){
    grid.append(join(node('section','lane'),tower(o,id,false),slot(o,id,'B'),slot(o,id,'F'),node('div','bridge',n),slot(s,id,'F'),slot(s,id,'B'),tower(s,id,true)));
  }
  return join(table,player(o,false),grid,player(s,true),hand(),matchControls());
}
function hand(){
  const h=node('div','hands');h.setAttribute('aria-label','Το χέρι σου');
  for(const n of state.hand){
    const c=catalog.cards[n];const usable=Boolean(state.plays[n]);
    const entry=node('div','hand-entry');
    const b=cardView(c,()=>{
      if(!usable){inspect(n);return;}
      selected=selected===n?null:n;split=false;render();
    },{mini:true,active:selected===n,usable});
    b.dataset.card=n;if(!usable)b.classList.add('inactive');
    join(h,join(entry,b,button('Προβολή',()=>inspect(n),'quiet')));
  }
  return h;
}
function resources(){
  const content=node('div','choice');const seat=state.seat;
  const current=state.players[seat].lands;
  const full=Object.values(current).reduce((a,b)=>a+b,0)>=5;
  if(state.landReady[seat])return join(content,node('strong','','Το Land δηλώθηκε'),node('small','','Αναμονή αντιπάλου'));
  if(landDraft.round!==state.round)landDraft={round:state.round,add:'Order',remove:Object.keys(current).find(t=>current[t])};
  const add=select(catalog.lands,landDraft.add,'Προσθήκη Land');
  const remove=select(Object.keys(current).filter(t=>current[t]),landDraft.remove,'Αντικατάσταση Land');
  const save=button(full?'Αντικατάσταση':'Προσθήκη',()=>action({kind:'land',add:add.value,remove:full?remove.value:null}),'btn gold');
  function update(){save.disabled=full && add.value===remove.value;}
  add.onchange=remove.onchange=()=>{landDraft.add=add.value;landDraft.remove=remove.value;update();};update();
  return join(content,node('strong','','Επιλογή Land'),join(node('div','land-form'),full?remove:null,add,save,full?button('Κράτησε τα Lands',()=>action({kind:'land'})):null));
}
function matchControls(){
  const x=node('div','');const kind=state.stage;const seat=state.seat;const play=state.plays[selected];
  if(kind==='finished'){
    const b=button('Ρεβάνς',()=>action({kind:'rematch'}),'btn gold');b.disabled=state.rematch.includes(seat);
    return join(x,join(node('div','over'),join(node('div'),node('h2','',state.winner===seat?'Νίκη':'Ήττα'),node('p','muted',state.conceded===null?'Πτώση του King Tower':'Παραχώρηση')),b));
  }
  if(state.choosing){
    const c=state.choosing;
    const buttons=node('div','action-group');
    for(const [idx,name] of (c.options||[]).entries())buttons.append(button(name,()=>action({kind:'choose',option:idx}),idx===0?'btn gold':'btn'));
    x.append(join(node('div','choice'),node('strong','',c.seat===seat?`${c.card} · ${c.clause}`:'Ο αντίπαλος επιλέγει στόχο'),buttons));
  } else if(kind==='resources') x.append(resources());
  else if(play?.kind==='spell'){
    const options=node('div','action-group');
    for(const [idx,ch] of play.options.entries()){
      const label=[lanes[ch.lane],ch.targetName&&`Στόχος: ${ch.targetName}`,ch.allyName&&`Σύμμαχος: ${ch.allyName}`].filter(Boolean).join(' · ');
      options.append(button(label,()=>action({kind:'play',card:selected,option:idx}),'btn small'));
    }
    x.append(join(node('div','choice'),node('strong','',selected),options));
  }
  const yours=state.priority===seat && !state.choosing;
  const group=node('div','action-group');
  if(play?.split){const b=button(split?'Split: ενεργό':'Split Left / Right',()=>{split=!split;render();},'btn small');b.setAttribute('aria-pressed',String(split));group.append(b);}
  if(selected)group.append(button('Ακύρωση',()=>{selected=null;split=false;render();},'quiet small'));
  if(yours){
    if(kind==='attack'){
      const options=['LCR','LRC','CLR','CRL','RLC','RCL'].map(s=>[s,[...s].map(x=>lanes[x]).join(' › ')]);
      const order=select(options,state.combatOrder,'Σειρά lanes');
      order.title='Σειρά επίλυσης της μάχης';order.className='order';
      order.onchange=()=>action({kind:'order',order:order.value});group.append(order);
    }
    const text={attack:'Τέλος επίθεσης',defend:'Τέλος άμυνας',reaction:'Πάσο'}[kind];
    const b=button(text,()=>action({kind:'pass'}),'btn gold');b.id='pass';group.append(b);
  }
  const status=disconnected?'Επανασύνδεση…':state.choosing?'Εκκρεμεί επιλογή effect':kind==='resources'?'Resource phase':selected|| (yours?'Η σειρά σου':'Η σειρά του αντιπάλου');
  x.append(join(node('div','actionbar'),node('span','game-message',status),group));return x;
}
function describe(e){
  const p=state.names[e.seat]||'';const lookup=(id)=>state.units.find(x=>x.id===id)?.name||`#${id}`;
  switch(e.event){
    case 'play':return `${p}: ${e.card}${e.lane?' · '+lanes[e.lane]:''}`;
    case 'core':return `${e.card} → ${e.dst==='K'?'King':lanes[e.dst]}: ${e.n} Core · ${e.hp} HP`;
    case 'hit':return `${e.src?lookup(e.src):'Effect'} → ${lookup(e.dst)}: ${e.amount} · ${e.why}`;
    case 'trigger':return `${e.card} · ${e.field}: ${e.detail}`;
    case 'ruling':return `${e.card} · ${e.detail}`;
    case 'land':return `${p}: +${e.add}${e.remove?' / −'+e.remove:''}`;
    case 'combat_order':return `${p}: ${e.lanes.map(k=>lanes[k]).join(' › ')}`;
    case 'start':return `${state.names[e.active]} · ${e.force.join(' / ')} Force`;
    case 'death':return `${e.card} · Έπεσε`;
    case 'summon':return `${e.card} · Summon`;
    case 'return':return `${e.card} · Επιστροφή`;
    case 'heal':return e.amount?`${lookup(e.uid)}: +${e.amount} Health`:null;
    default:return null;
  }
}
function log(){
  const x=node('aside','log');x.setAttribute('aria-label','Ιστορικό παρτίδας');
  join(x,node('h2','','Ιστορικό'),state.warningCount?badge(`${state.warningCount} διαιτησίες`,'warn'):null);
  const list=node('ol');
  for(const e of state.log.slice().reverse()){
    const text=describe(e);if(text)list.append(join(node('li',e.event==='ruling'?'ruling':''),node('small','',`R${e.round}`),document.createTextNode(text)));
  }
  return join(x,list);
}
function match(){
  const x=node('div','section match');
  const tools=join(node('div','roof'),badge(`${titles[state.stage]} · R${state.round}`),node('span','room-code',state.room),button('Πρόσκληση',invitation,'quiet small'));
  if(state.stage!=='finished')tools.append(button('Παραχώρηση',()=>{if(confirm('Να παραχωρήσεις την παρτίδα;'))action({kind:'concede'});},'btn danger small'));
  return join(x,join(node('header','header-row'),node('h1','',`Γύρος ${state.round}`),tools),join(node('div','match-grid'),field(),log()));
}
function render(){
  if(!catalog)return;
  if(!state && session)return;
  root.replaceChildren(!state?front():state.stage==='lobby'?lobby():match());root.setAttribute('aria-busy','false');
}
(async function init(){
  try{
    catalog=await api('/api/catalog',undefined,null);draft.king=catalog.kings[0];draft.deck=catalog.presets[draft.king].core.slice();
    if(session)await poll();
    render();setInterval(poll,900);
  } catch(err){root.setAttribute('aria-busy','false');root.replaceChildren(join(node('div','loading'),node('p','',`Δεν φορτώθηκε το παιχνίδι: ${err.message}`),button('Επαναφόρτωση',()=>location.reload())));}
})();
