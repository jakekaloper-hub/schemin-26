import fs from 'node:fs';
import {bindPostseasonIssue} from '../postseason_event_folio_binding.mjs';

const readCatalog = file => JSON.parse(fs.readFileSync(new URL(file, import.meta.url), 'utf8'));
const teams = new Map(readCatalog('../ESPN_OWNER_LINEAGE_2015_2026.proposal.json')
  .current_roster.map(team => [String(team.current_slot), team.current_team_name]));
const challenges = new Map(readCatalog('../OBSTACLE_LEXICON_120_V1.json')
  .obstacles.map(obstacle => [obstacle.id, obstacle.name]));
const arenas = new Map([
  ['CAND-POST-IRON-QUARRY', 'Iron Quarry'],
  ['CAND-POST-SALTWIND', 'Saltwind Steps'],
  ['CAND-POST-BREAKWATER', 'Breakwater Grounds'],
]);
const stages = ['pairings', 'arenas', 'challenges'];
const stageNames = ['The pairings', 'The grounds', 'The challenges'];

function escapeText(value) {
  return String(value).replace(/[&<>"']/g, c => ({
    '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&apos;',
  })[c]);
}
function line(x, y, value, style) {
  return '<text x="' + x + '" y="' + y + '" class="' + style + '">' + escapeText(value) + '</text>';
}
function requiredLabel(catalog, id) {
  if (!catalog.has(id)) throw new Error('Missing opening-night display label: ' + id);
  return catalog.get(id);
}
function drawCard(page, index, level, synthetic) {
  const y = 137 + index * 141;
  const b = page.binding;
  const teamLabel = id => synthetic ? 'Test entrant ' + id : requiredLabel(teams, id);
  const body = b ? [
    line(22, 39, teamLabel(b.away_id), 'team'),
    line(22, 65, teamLabel(b.home_id), 'team'),
    level >= 1 ? line(22, 91, requiredLabel(arenas, page.location_handle), 'venue') : '',
    level >= 2 ? line(22, 115, requiredLabel(challenges, b.selected_obstacle_id), 'challenge') : '',
  ].join('') : line(22, 47, 'Awaiting verified draw', 'wait');
  return '<g transform="translate(14 ' + y + ')" aria-label="Quarterfinal ' + (index + 1) + '">' +
    '<rect width="332" height="131" fill="#15313b" stroke="#37505a"/>' +
    '<path d="M1 1H7V130H1Z" fill="#b99558"/>' +
    line(22, 16, 'QUARTERFINAL 0' + (index + 1), 'caption') + body + '</g>';
}

/** Reuse the Week 15 opening folios. Display stages never change evidence eligibility. */
export function renderOpeningNightGraphic(bundle, {stage = 'challenges', testMode = false,
  verifyEvidence, verifyDrawPrecommit} = {}) {
  const level = stages.indexOf(stage);
  if (level < 0) throw new Error('Unknown opening-night reveal stage: ' + stage);
  const issue = bindPostseasonIssue(bundle, {week: 15, testMode, verifyEvidence, verifyDrawPrecommit});
  const openings = issue.folios.filter(page => page.role === 'OPENING');
  if (openings.length !== 3) throw new Error('Expected three opening folios');
  const synthetic = issue.source_class === 'SYNTHETIC_TEST_ONLY';
  const waiting = openings.every(page => page.binding === null);
  const title = waiting ? 'The draw' : stageNames[level];
  const context = synthetic ? 'SYNTHETIC REHEARSAL' : 'CHAMPIONSHIP ISLAND';
  const svg = [
    '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 360 640" width="1080" height="1920" role="img" aria-labelledby="title desc">',
    '<title id="title">Opening night · ' + title + '</title>',
    '<desc id="desc">' + context + '. Quarterfinal draw. Ceremonial implements pending.</desc>',
    '<style>text{font-family:DejaVu Sans,Arial,sans-serif;fill:#fff7e8}.eyebrow,.caption,.stage{font-weight:bold;letter-spacing:1.1px}.eyebrow{font-size:11px;fill:#ecd096}.title{font-family:DejaVu Serif,Georgia,serif;font-size:37px;fill:#fff1d3}.stage{font-size:11px;fill:#a4d7d6}.caption{font-size:9px;fill:#d8caaa}.team{font-size:20px;font-weight:bold}.venue{font-size:17px;fill:#f1cf93}.challenge{font-size:16px;fill:#b5e4dc}.wait{font-size:17px;fill:#c6d7d8}.foot{font-size:16px;fill:#ebd2a7}</style>',
    '<rect width="360" height="640" fill="#0c212a"/>',
    '<path d="M180 0H360V76L307 58L292 62L261 36Z" fill="#203c45"/>',
    '<path d="M228 0L301 43L318 39L360 56" stroke="#436069" fill="none"/>',
    line(22, 27, context, 'eyebrow'), line(20, 76, title, 'title'),
    line(22, 108, waiting ? 'WEEK 15 · AWAITING OFFICIAL REVEAL' :
      'WEEK 15 · REVEAL ' + (level + 1) + ' OF 3', 'stage'),
    ...openings.map((page, i) => drawCard(page, i, level, synthetic)),
    '<g aria-label="Ceremonial implements"><path d="M22 576H338" stroke="#a18150"/>',
    line(22, 599, 'CEREMONIAL IMPLEMENTS', 'eyebrow'), line(22, 623, 'Selection pending', 'foot'), '</g></svg>',
  ].join('\n');
  return {svg, stage, waiting, source_class: issue.source_class, publication_eligible: issue.publication_eligible};
}
