/* THE ATLAS'S ICONS (web/WEBSITE.md "Icons on the tree"). Shombith, 2026-12-13: "iconography is absent in our state
   ... that information should be on the tree itself, like icons, vessel icons, quest icons". One set of line glyphs,
   drawn here for this atlas on a 24 unit grid, used in three places: on the map (canvas, FA.icon.draw), in the left
   tabs and lists (HTML, FA.icon.svg), and on the card. The game's own art (vessel icons, ability icons, element
   shapes, pilots, game cards) comes from the records' depictions (`vs`, VIEWS.md 5.10) and is preferred where a record
   has it; a glyph says what a thing IS when it has no picture of its own.
   Elements carry no colour (LOCKED, Garrett, 2026-10-24, UI_STYLE_GUIDE.md): Time, Charge, Mass and Space are told by
   their shape alone, drawn in the ink of the theme. */
(() => {
'use strict';
const G = {
  // kinds of thing
  loop: 'M19.5 12a7.5 7.5 0 1 1-2.2-5.3 M17.8 3.2v3.9h-3.9',
  era: 'M12 12m-5 0a5 5 0 1 0 10 0a5 5 0 1 0-10 0 M3 15.5c-1.4-2.2 2.6-5.7 9-7.8s12-1.8 9.9.4',
  arc: 'M3.5 18a8.5 8.5 0 0 1 17 0 M17.2 14.6l3.3 3.4 3-3.6',
  session: 'M12 12m-3 0a3 3 0 1 0 6 0a3 3 0 1 0-6 0 M12 3v4.5 M12 16.5V21 M3 12h4.5 M16.5 12H21',
  round: 'M12 13.5m-7.5 0a7.5 7.5 0 1 0 15 0a7.5 7.5 0 1 0-15 0 M12 13.5V9.5 M9.5 2.5h5 M12 2.5V6',
  pulse: 'M2 12h4.5l2.5-6 4 13 3-7H22',
  place: 'M12 21s-6.5-5.8-6.5-11a6.5 6.5 0 0 1 13 0c0 5.2-6.5 11-6.5 11z M12 10m-2.2 0a2.2 2.2 0 1 0 4.4 0a2.2 2.2 0 1 0-4.4 0',
  vessel: 'M12 2.5l7 18-7-4.2-7 4.2z M12 9.5v6.8',
  bolt: 'M13.5 2.5L4.5 14h7l-1 7.5 9-11.5h-7z',
  chain: 'M9.2 14.8l5.6-5.6 M10.6 6.6l1.7-1.7a4 4 0 0 1 5.7 5.7l-1.7 1.7 M13.4 17.4l-1.7 1.7a4 4 0 0 1-5.7-5.7l1.7-1.7',
  hole: 'M12 3.8a8.2 8.2 0 1 0 8.2 8.2 M12 8v5 M12 16.2v.1 M16 3.8h4.2V8',
  build: 'M4 20l8.5-8.5 M11 6.5l3.5-3.5 6.5 6.5-3.5 3.5z M9.5 8l6.5 6.5',
  step: 'M3.5 19h5v-4.5h5V10h5V5.5h2',
  role: 'M12 3l7 2.8v5.4c0 4.3-2.9 7.8-7 9.8-4.1-2-7-5.5-7-9.8V5.8z',
  kit: 'M3 9h18v10.5H3z M8.5 9V6h7v3 M3 13.5h18 M10.5 12v3 M13.5 12v3',
  person: 'M12 8m-3.5 0a3.5 3.5 0 1 0 7 0a3.5 3.5 0 1 0-7 0 M5 20.5c.7-3.6 3.4-5.6 7-5.6s6.3 2 7 5.6',
  crew: 'M9 8.2m-3 0a3 3 0 1 0 6 0a3 3 0 1 0-6 0 M2.8 19.5c.4-3.3 2.8-5.1 6.2-5.1s5.8 1.8 6.2 5.1 M16.5 5.6a2.6 2.6 0 1 1 0 5.2 M17.8 13.8c2.2.4 3.4 2.1 3.7 4.7',
  quest: 'M5.5 21V3.5 M5.5 4h11.5l-2.4 4.3L17 12.6H5.5',
  game: 'M7.2 8h9.6a4 4 0 0 1 3.9 4.9l-.6 2.6a2.3 2.3 0 0 1-3.9 1.1L14.4 15H9.6l-1.8 1.6a2.3 2.3 0 0 1-3.9-1.1l-.6-2.6A4 4 0 0 1 7.2 8z M8.2 10.5v3 M6.7 12h3 M15.6 11.2v.1 M17.4 13v.1',
  doc: 'M6 3h8.5L19 7.5V21H6z M14.5 3v4.5H19 M9 12h7 M9 15.5h7 M9 9h3',
  sec: 'M5 6h14 M5 10h14 M5 14h10 M5 18h7',
  scale: 'M12 4v16 M7.5 20h9 M4.5 7.5h15 M12 4.5v3 M4.5 7.5L2 13.5a2.8 2.8 0 0 0 5 0z M19.5 7.5L17 13.5a2.8 2.8 0 0 0 5 0z',
  risk: 'M12 3.5l9.5 17h-19z M12 10v4.8 M12 17.4v.1',
  spark: 'M12 3v4.5 M12 16.5V21 M3 12h4.5 M16.5 12H21 M6.2 6.2l2.6 2.6 M15.2 15.2l2.6 2.6 M17.8 6.2l-2.6 2.6 M8.8 15.2l-2.6 2.6',
  flask: 'M9 3h6 M10.2 3v6.2L5.1 18.6A1.6 1.6 0 0 0 6.5 21h11a1.6 1.6 0 0 0 1.4-2.4L13.8 9.2V3 M7.4 15h9.2',
  beaker: 'M6.5 3.5h11 M8 3.5V18a3 3 0 0 0 3 3h2a3 3 0 0 0 3-3V3.5 M8 12.5h8',
  task: 'M4 4h16v16H4z M8 12.2l2.8 2.8 5.2-6',
  eye: 'M2 12s3.6-6.8 10-6.8S22 12 22 12s-3.6 6.8-10 6.8S2 12 2 12z M12 12m-2.8 0a2.8 2.8 0 1 0 5.6 0a2.8 2.8 0 1 0-5.6 0',
  cog: 'M12 12m-3.2 0a3.2 3.2 0 1 0 6.4 0a3.2 3.2 0 1 0-6.4 0 M12 2.5v3 M12 18.5v3 M2.5 12h3 M18.5 12h3 M5.3 5.3l2.1 2.1 M16.6 16.6l2.1 2.1 M5.3 18.7l2.1-2.1 M16.6 7.4l2.1-2.1',
  tag: 'M3 11.5V3.5h8l10 10-8 8z M7.5 7.5v.1',
  lane: 'M3 6.5h18 M3 17.5h18 M3 12h11 M15 9l3 3-3 3',
  calendar: 'M4 6h16v15H4z M4 10.5h16 M8.5 3v5 M15.5 3v5',
  clock: 'M12 12m-8.5 0a8.5 8.5 0 1 0 17 0a8.5 8.5 0 1 0-17 0 M12 7v5.2l3.4 2',
  commit: 'M12 12m-3.2 0a3.2 3.2 0 1 0 6.4 0a3.2 3.2 0 1 0-6.4 0 M2.5 12h6.3 M15.2 12h6.3',
  branch: 'M6.5 3.5v11 M6.5 17.5m-2.5 0a2.5 2.5 0 1 0 5 0a2.5 2.5 0 1 0-5 0 M17.5 6.5m-2.5 0a2.5 2.5 0 1 0 5 0a2.5 2.5 0 1 0-5 0 M17.5 9c0 5-11 3.5-11 8.5',
  stack: 'M12 3.5l9 4.8-9 4.8-9-4.8z M3 12.5l9 4.8 9-4.8 M3 16.7l9 4.8 9-4.8',
  gem: 'M6.5 4h11l4 5-9.5 11.5L2.5 9z M2.5 9h19 M12 20.5L8.6 9l2-5 M12 20.5L15.4 9l-2-5',
  radar: 'M12 12l6.5-6.5 M12 3a9 9 0 1 0 9 9 M12 7a5 5 0 1 0 5 5',
  route: 'M6 19.5m-2 0a2 2 0 1 0 4 0a2 2 0 1 0-4 0 M18 4.5m-2 0a2 2 0 1 0 4 0a2 2 0 1 0-4 0 M8 19.5h8a3.5 3.5 0 0 0 0-7H8a3.5 3.5 0 0 1 0-7h8',
  foe: 'M12 12m-7 0a7 7 0 1 0 14 0a7 7 0 1 0-14 0 M12 2.5v5 M12 16.5v5 M2.5 12h5 M16.5 12h5',
  card: 'M6.5 3h11a1 1 0 0 1 1 1v16a1 1 0 0 1-1 1h-11a1 1 0 0 1-1-1V4a1 1 0 0 1 1-1z M12 9l2.6 3-2.6 3-2.6-3z',
  gate: 'M4 21V6.5L12 3l8 3.5V21 M4 10.5h16 M9 21v-6h6v6',
  book: 'M4 5.5A2.5 2.5 0 0 1 6.5 3H20v15.5H6.5A2.5 2.5 0 0 0 4 21z M4 21V5.5 M8.5 7.5h7',
  scroll: 'M7 3.5h11a2 2 0 0 1 2 2v1.5h-4 M7 3.5a2 2 0 0 0-2 2V18.5a2 2 0 0 0 2 2h9a2 2 0 0 0 2-2V5.5 M7 3.5a2 2 0 0 1 2 2 M8.5 10h6.5 M8.5 13.5h6.5',
  pen: 'M4 20l1-4.5L16 4.5 19.5 8 8.5 19z M14 7l3 3',
  folder: 'M3 6h6.5l2 2.5H21V19H3z',
  sheet: 'M4 4h16v16H4z M4 9.5h16 M4 14.8h16 M9.8 4v16',
  chat: 'M3.5 4.5h17v11H11l-4.5 4v-4h-3z M7.5 8.5h9 M7.5 11.5h6',
  chart: 'M4 20V4 M4 20h16 M8 16.5v-4 M12 16.5v-8 M16 16.5v-6',
  flow: 'M3.5 4h7v5h-7z M13.5 15h7v5h-7z M7 9v4.5a1.5 1.5 0 0 0 1.5 1.5h5',
  rocket: 'M12 2.5c3.8 2.8 5 7.6 4.2 12.5H7.8C7 10.1 8.2 5.3 12 2.5z M7.8 15l-3 3.8h4 M16.2 15l3 3.8h-4 M12 9m-1.6 0a1.6 1.6 0 1 0 3.2 0a1.6 1.6 0 1 0-3.2 0 M10.5 19.5L12 22l1.5-2.5',
  cube: 'M12 2.5l8.5 4.8v9.4L12 21.5l-8.5-4.8V7.3z M3.5 7.3L12 12l8.5-4.7 M12 12v9.5',
  dice: 'M4 4h16v16H4z M8.5 8.5v.1 M15.5 8.5v.1 M12 12v.1 M8.5 15.5v.1 M15.5 15.5v.1',
  wrench: 'M16.5 3.5a4.5 4.5 0 0 0-4.3 5.8L4 17.5a2.1 2.1 0 0 0 3 3l8.2-8.2a4.5 4.5 0 0 0 5.8-4.3l-2.8 2.8-2.9-.6-.6-2.9z',
  briefcase: 'M3.5 8h17v11.5h-17z M8.5 8V5h7v3 M3.5 13h17',
  code: 'M8.5 7l-5 5 5 5 M15.5 7l5 5-5 5 M13.5 4.5l-3 15',
  bell: 'M6 16.5V11a6 6 0 0 1 12 0v5.5l1.5 2h-15z M10 20.5a2.2 2.2 0 0 0 4 0',
  compass: 'M12 12m-8.5 0a8.5 8.5 0 1 0 17 0a8.5 8.5 0 1 0-17 0 M15.6 8.4l-2.2 5-5 2.2 2.2-5z',
  star: 'M12 3l2.7 5.6 6.1.9-4.4 4.3 1 6.1L12 17l-5.4 2.9 1-6.1-4.4-4.3 6.1-.9z',
  map: 'M3 6l6-2.5 6 2.5 6-2.5v14.5l-6 2.5-6-2.5-6 2.5z M9 3.5v14.5 M15 6v14.5',
  music: 'M9 18V5.5l11-2V16 M9 18a2.5 2.5 0 1 1-5 0 2.5 2.5 0 0 1 5 0z M20 16a2.5 2.5 0 1 1-5 0 2.5 2.5 0 0 1 5 0z',
  gear: 'M12 15.2a3.2 3.2 0 1 0 0-6.4 3.2 3.2 0 0 0 0 6.4z M19.2 13.6l1.8 1.1-1.8 3.2-2-.6a7 7 0 0 1-2.4 1.4l-.4 2.1h-3.6l-.4-2.1a7 7 0 0 1-2.4-1.4l-2 .6-1.8-3.2 1.6-1.4a7 7 0 0 1 0-2.8L4.2 9.1 6 5.9l2 .6a7 7 0 0 1 2.4-1.4l.4-2.1h3.6l.4 2.1a7 7 0 0 1 2.4 1.4l2-.6 1.8 3.2-1.6 1.4a7 7 0 0 1 0 2.8z',
  circles: 'M8.5 13.5m-5.5 0a5.5 5.5 0 1 0 11 0a5.5 5.5 0 1 0-11 0 M17 8m-3.5 0a3.5 3.5 0 1 0 7 0a3.5 3.5 0 1 0-7 0 M18 17.5m-2.5 0a2.5 2.5 0 1 0 5 0a2.5 2.5 0 1 0-5 0',
  grid: 'M3.5 3.5h7v7h-7z M13.5 3.5h7v7h-7z M3.5 13.5h7v7h-7z M13.5 13.5h7v7h-7z',
  branches: 'M12 12m-3 0a3 3 0 1 0 6 0a3 3 0 1 0-6 0 M5 5.5m-2 0a2 2 0 1 0 4 0a2 2 0 1 0-4 0 M19 5.5m-2 0a2 2 0 1 0 4 0a2 2 0 1 0-4 0 M12 20m-2 0a2 2 0 1 0 4 0a2 2 0 1 0-4 0 M6.5 7l3.2 3 M17.5 7l-3.2 3 M12 15v3',
  dynamic: 'M12 3l1.8 5.2L19 10l-5.2 1.8L12 17l-1.8-5.2L5 10l5.2-1.8z M18.5 15.5l.8 2.2 2.2.8-2.2.8-.8 2.2-.8-2.2-2.2-.8 2.2-.8z',
  portal: 'M14 4h6v6 M20 4l-9 9 M18 14v6H4V6h6',
  // what moves people (the loop drivers, `loop.dv`)
  joy: 'M12 12m-8.5 0a8.5 8.5 0 1 0 17 0a8.5 8.5 0 1 0-17 0 M8.5 14a4 4 0 0 0 7 0 M9 9.5v.1 M15 9.5v.1',
  mastery: 'M12 3l2.7 5.6 6.1.9-4.4 4.3 1 6.1L12 17l-5.4 2.9 1-6.1-4.4-4.3 6.1-.9z',
  rival: 'M5 5l14 14 M19 5L5 19 M4.5 15.5l4 4 M15.5 19.5l4-4',
  make: 'M17.5 3.5l3 3-8.5 8.5-3-3z M9 12c-3 0-4.8 2-4.8 4.8 0 1.4-.9 2-2 2.2 1.6 2 6.7 2.2 8.2-1.5.6-1.7-.3-3.6-1.4-5.5',
  break: 'M12 2.5l-2.2 6.8 4.2 2-3.3 10.2 M4.5 8.5l4.6 1.7 M19.5 9l-4.6 2.2 M5 16l4-1 M19 16.5l-4.2-1.6',
  find: 'M12 12m-8.5 0a8.5 8.5 0 1 0 17 0a8.5 8.5 0 1 0-17 0 M15.6 8.4l-2.2 5-5 2.2 2.2-5z',
  goal: 'M12 12m-8.5 0a8.5 8.5 0 1 0 17 0a8.5 8.5 0 1 0-17 0 M12 12m-4.5 0a4.5 4.5 0 1 0 9 0a4.5 4.5 0 1 0-9 0 M12 12v.1',
  stake: 'M12 12m-8.5 0a8.5 8.5 0 1 0 17 0a8.5 8.5 0 1 0-17 0 M12 12m-4 0a4 4 0 1 0 8 0a4 4 0 1 0-8 0 M12 3.5V6 M12 18v2.5 M3.5 12H6 M18 12h2.5',
  own: 'M15.5 8.5m-4.5 0a4.5 4.5 0 1 0 9 0a4.5 4.5 0 1 0-9 0 M12.3 11.7L3.5 20.5 M6.5 17.5l2.2 2.2 M9 15l2 2',
  reward: 'M12 2.5l7 7.5-7 11.5L5 10z M5 10h14 M9 10l3-7.5 3 7.5',
  story: 'M2.5 5.5c3-1.2 6.2-1 9.5.9 3.3-1.9 6.5-2.1 9.5-.9v13.5c-3-1.2-6.2-1-9.5.9-3.3-1.9-6.5-2.1-9.5-.9z M12 6.4v13.5',
  // the elements: told by shape alone, filled
  time: 'F:M12 3l7.5 9-7.5 9-7.5-9z',
  charge: 'F:M12 2.8l9 6.5-3.4 10.6H6.4L3 9.3z',
  mass: 'F:M12 3.5l9.5 16.5h-19z',
  space: 'F:M12 2.5l5.5 5.5-5.5 14-5.5-14z',
  omni: 'F:M12 2.5l2.4 7.1 7.1 2.4-7.1 2.4-2.4 7.1-2.4-7.1L2.5 12l7.1-2.4z',
};
const DRIVERS = new Set(['joy', 'mastery', 'rival', 'crew', 'make', 'break', 'find', 'goal', 'stake', 'own', 'reward', 'story']);
const ELEMENTS = { Time: 'time', Charge: 'charge', Mass: 'mass', Space: 'space', Omni: 'omni' };

// what a kind of record is drawn as; the map's own glyph when nothing fits
const KIND = {
  loop: 'loop', place: 'place', hub: 'session', fleet: 'vessel', vessel: 'vessel', verb: 'bolt', ability: 'bolt', combo: 'chain',
  hole: 'hole', gap: 'hole', build: 'build', phase: 'step', step: 'step', role: 'role', kit: 'kit', pilot: 'person', person: 'person',
  persona: 'person', reviewee: 'person', element: 'omni', game: 'game', list: 'stack', mission: 'quest', quest: 'quest', journey: 'route',
  fate: 'route', sense: 'radar', artifact: 'gem', group: 'stack', md: 'doc', doc: 'doc', page: 'doc', topic: 'book', sec: 'sec',
  section: 'sec', rule: 'scale', decision: 'scale', move: 'scale', risk: 'risk', idea: 'spark', proposal: 'spark', insight: 'eye',
  qa: 'flask', request: 'flask', suite: 'flask', test: 'flask', playtest: 'game', check: 'task', scene: 'flask', queue: 'stack',
  task: 'task', jog: 'task', call: 'chat', meeting: 'chat', system: 'cog', area: 'cog', asm: 'cube', principle: 'book', term: 'tag',
  layer: 'stack', tier: 'stack', driver: 'compass', handoff: 'lane', approval: 'task', lane: 'lane', year: 'calendar',
  month: 'calendar', week: 'calendar', day: 'calendar', commit: 'commit', pr: 'branch', material: 'cube', shader: 'cube',
  model: 'cube', prefab: 'cube', icon: 'star', lab: 'beaker', rig: 'beaker', linked: 'beaker', search: 'spark', sim: 'beaker',
  origin: 'spark', stage: 'gate', gate: 'gate', platform: 'gate', blocker: 'risk', canon: 'scroll', theme: 'scroll', law: 'scroll',
  finding: 'eye', cell: 'bolt', faction: 'role', 'faction-type': 'role', domain: 'role', concept: 'book', question: 'spark',
  design: 'pen', figjam: 'pen', history: 'clock', event: 'clock', named: 'tag', workspace: 'folder', folder: 'folder',
  drive: 'folder', sheet: 'sheet', slides: 'card', pdf: 'doc', office: 'doc', text: 'doc', archive: 'stack', shortcut: 'portal',
  form: 'task', database: 'sheet', business: 'briefcase', engineering: 'cog', pm: 'flow', lore: 'book', flowchart: 'flow',
  shape: 'flow', metric: 'chart', mode: 'game', change: 'bell', study: 'eye', repo: 'code', chat: 'chat', skill: 'star',
  tool: 'wrench', wf: 'flow', summary: 'sec', module: 'wrench', bloodline: 'route', card: 'card', foe: 'foe', table: 'sheet',
  link: 'chain', thing: 'gem', aspect: 'eye', dir: 'folder', kind: 'tag', measure: 'chart', 'studio-fact': 'doc',
  'flight-fact': 'doc', 'elements-fact': 'doc', 'games-fact': 'doc', 'sea-fact': 'doc', studio: 'star', flight: 'vessel',
  elements: 'omni', games: 'game', sea: 'map', era: 'era', param: 'tag', field: 'tag', property: 'person', query: 'spark',
  live: 'radar',
};
// a loop's tier (`loop.term`) says more than its kind
const TERM = { Era: 'era', Arc: 'arc', Session: 'session', Round: 'round', Role: 'role', Combo: 'chain', Verb: 'bolt', Pulse: 'pulse', Kit: 'kit' };
const MAP = {
  loops: 'loop', fleet: 'vessel', games: 'game', players: 'route', lore: 'book', canon: 'scroll', tumult: 'dice', code: 'code',
  systems: 'cog', assets: 'cube', tests: 'flask', labs: 'beaker', data: 'chart', tools: 'wrench', foryou: 'bell', insights: 'eye',
  studio: 'star', tasks: 'task', planning: 'flow', ideas: 'spark', decisions: 'scale', risks: 'risk', launch: 'rocket', team: 'crew',
  people: 'person', time: 'clock', onboarding: 'compass', terms: 'tag', docs: 'doc', notion: 'book', drive: 'folder', figma: 'pen',
  cases: 'briefcase',
};
const SHELF = { game: 'era', make: 'cog', plan: 'compass', team: 'crew', sources: 'book', more: 'stack' };

const P2 = new Map();
function paths(name) {
  let p = P2.get(name); if (p) return p;
  const d = G[name] || G.gem, fill = d.startsWith('F:');
  p = { fill, list: (fill ? d.slice(2) : d).split(/\s(?=M)/).map((s) => new Path2D(s)) }; P2.set(name, p); return p;
}
/* Draw glyph `name` centred on (cx, cy), `size` pixels across, in `col`. opt.bg: a disc behind it (so it reads on art). */
function draw(g, name, cx, cy, size, col, opt) {
  if (!name || size < 6) return;
  const p = paths(name), s = size / 24; opt = opt || {};
  g.save();
  if (opt.bg) { g.fillStyle = opt.bg; g.beginPath(); g.arc(cx, cy, size * (opt.pad || 0.72), 0, Math.PI * 2); g.fill(); }
  g.translate(cx - size / 2, cy - size / 2); g.scale(s, s);
  g.lineCap = 'round'; g.lineJoin = 'round';
  if (p.fill) { g.fillStyle = col; for (const q of p.list) g.fill(q); if (opt.ring) { g.strokeStyle = opt.ring; g.lineWidth = 1.4; for (const q of p.list) g.stroke(q); } }
  else { g.strokeStyle = col; g.lineWidth = (opt.lw || 1.7) * Math.max(0.85, Math.min(1.25, 18 / size)); for (const q of p.list) g.stroke(q); }
  g.restore();
}
const svg = (name, cls) => { const d = G[name] || G.gem, fill = d.startsWith('F:'); return `<svg class="ic${cls ? ' ' + cls : ''}" viewBox="0 0 24 24" aria-hidden="true"><path d="${fill ? d.slice(2) : d}" ${fill ? 'fill="currentColor" stroke="none"' : 'fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"'}/></svg>`; };

/* What a record is drawn as: its tier's glyph for a loop, then its kind's, a quest when it is named one, the map's last. */
function of(vid, r) {
  if (!r) return MAP[vid] || 'gem';
  if (r.k === 'group') return (r.kind && KIND[r.kind]) || 'stack';
  const l = r.loop, n = String(r.n || '');
  if (/\bquests?\b|\bmission\b/i.test(n)) return 'quest';
  if (l && l.term && TERM[l.term]) return TERM[l.term];
  if (r.k === 'element' && ELEMENTS[r.n]) return ELEMENTS[r.n];
  return KIND[r.k] || MAP[vid] || 'gem';
}
FA.icon = { G, draw, svg, of, map: (vid) => MAP[vid] || 'map', shelf: (id) => SHELF[id] || 'stack', DRIVERS, ELEMENTS, has: (n) => !!G[n] };
})();
