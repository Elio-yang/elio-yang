import * as fs from 'fs';
import * as d3 from 'd3';
import { JSDOM } from 'jsdom';
import { addDefines, create3DContrib } from './create-3d-contrib';
import { createCssColors } from './create-css-colors';

const source = fs.readFileSync(process.argv[2], 'utf8');
const matches = [...source.matchAll(/<title>(\d{4}-\d{2}-\d{2}): (\d+) commits<\/title>/g)];
const level = (n: number) => n === 0 ? 0 : n <= 2 ? 1 : n <= 4 ? 2 : n <= 8 ? 3 : 4;
const days = matches.map(m => ({ date: new Date(m[1] + 'T00:00:00Z'), contributionCount: Number(m[2]), contributionLevel: level(Number(m[2])) })).sort((a, b) => a.date.getTime() - b.date.getTime());
if (days.length !== 365 || new Set(days.map(d => d.date.getTime())).size !== 365 || days.some((d, i) => d.date.getTime() !== days[0].date.getTime() + i * 86400000)) throw new Error('Invalid daily snapshot');
const total = days.reduce((sum, d) => sum + d.contributionCount, 0);
if (total !== 508 || days.find(d => d.date.toISOString().startsWith('2026-11-01'))?.contributionCount !== 7) throw new Error('Unexpected snapshot');

const settings = JSON.parse(fs.readFileSync('src/settings/GitBlockSettings.json', 'utf8'));
const dom = new JSDOM('<!DOCTYPE html><html><body><div class="container"></div></body></html>');
const svg = d3.select(dom.window.document).select('.container').append('svg').attr('xmlns', 'http://www.w3.org/2000/svg').attr('width', 1280).attr('height', 560).attr('viewBox', '0 0 1280 560').attr('role', 'img');
svg.append('title').text(`${total} unique commits on accessible branches`);
svg.append('desc').text('365-day snapshot. Bar height is logarithmic; colors indicate daily count ranges.');
svg.append('style').html(createCssColors(settings));
addDefines(svg as any, settings);
svg.append('rect').attr('width', 1280).attr('height', 560).attr('class', 'fill-bg');
create3DContrib(svg as any, { contributionCalendar: days } as any, 0, 0, 1280, 560, settings, true);
const bars = Array.from(svg.node()!.lastElementChild!.children);
if (bars.length !== days.length) throw new Error('Unexpected renderer output');
bars.forEach((bar, i) => { const title = dom.window.document.createElementNS('http://www.w3.org/2000/svg', 'title'); title.textContent = `${days[i].date.toISOString().slice(0, 10)}: ${days[i].contributionCount} commits`; bar.appendChild(title); });
svg.append('text').attr('x', 48).attr('y', 60).attr('font-family', 'Arial, sans-serif').attr('font-size', 24).attr('font-weight', 'bold').attr('fill', '#24292f').text(`${total} unique commits on accessible branches`);
fs.writeFileSync(process.argv[3], svg.node()!.outerHTML, 'utf8');
