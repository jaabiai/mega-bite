'use strict';
/*
 * Price history. No dependencies.
 *
 * data/price-history.json keeps, for every automatically priced offer, a list of [time, price] points:
 *
 *   { "series": { "flipkart:ACCHNKT8AVSSTZHR": [ ["2026-12-19T05:03Z", 430], ["2026-12-21T11:03Z", 399] ] } }
 *
 * A new point is written when the price CHANGED, or when the last point is more than about a day old
 * (so the chart stays continuous). scripts/update-prices.js and scripts/add-flipkart.js write the file,
 * build.js reads it to draw the "Price history" box on the product pages.
 */

const fs = require('node:fs');
const path = require('node:path');

const HOUR = 3600000;
const DAY = 24 * HOUR;
const NOTE = 'Written automatically by scripts/update-prices.js and scripts/add-flipkart.js. Do not edit by hand.';

const stampOf = (d) => `${new Date(d).toISOString().slice(0, 16)}Z`;

function empty() {
  return { _note: NOTE, series: {} };
}

function load(file) {
  try {
    const j = JSON.parse(fs.readFileSync(file, 'utf8'));
    return j && typeof j === 'object' && j.series && typeof j.series === 'object' ? { _note: NOTE, series: j.series } : empty();
  } catch {
    return empty();
  }
}

/** One point per line keeps the file readable and its diffs small. */
function serialize(history) {
  const keys = Object.keys(history.series).sort();
  const body = keys
    .map((k) => {
      const pts = history.series[k];
      return `    ${JSON.stringify(k)}: ${pts.length ? `[\n${pts.map((p) => `      ${JSON.stringify(p)}`).join(',\n')}\n    ]` : '[]'}`;
    })
    .join(',\n');
  return `{\n  "_note": ${JSON.stringify(NOTE)},\n  "series": {\n${body}\n  }\n}\n`;
}

function save(file, history) {
  fs.mkdirSync(path.dirname(file), { recursive: true });
  fs.writeFileSync(file, serialize(history));
}

/**
 * Adds a point for `key` when the price changed or the last point is old enough.
 * Returns true when a point was added.
 */
function record(history, key, price, at = new Date(), options = {}) {
  const p = Number(price);
  if (!Number.isFinite(p) || p <= 0) return false;
  const when = new Date(at);
  if (Number.isNaN(when.getTime())) return false;
  const minGap = (Number(options.minGapHours) > 0 ? Number(options.minGapHours) : 20) * HOUR;
  const series = history.series[key] || (history.series[key] = []);
  const last = series[series.length - 1];
  if (last) {
    const lastAt = Date.parse(last[0]);
    if (when.getTime() <= lastAt) return false; // never write into the past
    if (last[1] === p && when.getTime() - lastAt < minGap) return false;
  }
  series.push([stampOf(when), p]);
  return true;
}

/** Drops points older than `keepDays`, but always keeps the last point before the cut so the chart has a start. */
function trim(history, keepDays = 400, now = Date.now()) {
  const cut = now - keepDays * DAY;
  for (const [k, pts] of Object.entries(history.series)) {
    const firstKept = pts.findIndex((p) => Date.parse(p[0]) >= cut);
    if (firstKept > 0) history.series[k] = pts.slice(firstKept - 1);
  }
}

/**
 * Numbers for the "Price history" box. Returns null when there is no point.
 *   { count, firstAt, lastAt, current, lowest: { price, at }, highest: { price, at }, changes }
 * "at" of the lowest / highest is the most recent time that price was seen.
 */
function stats(points) {
  const pts = (Array.isArray(points) ? points : []).filter((p) => Array.isArray(p) && Number(p[1]) > 0);
  if (!pts.length) return null;
  let lowest = { price: pts[0][1], at: pts[0][0] };
  let highest = { price: pts[0][1], at: pts[0][0] };
  let changes = 0;
  pts.forEach(([at, price], i) => {
    if (price <= lowest.price) lowest = { price, at };
    if (price >= highest.price) highest = { price, at };
    if (i && price !== pts[i - 1][1]) changes++;
  });
  const last = pts[pts.length - 1];
  return { count: pts.length, firstAt: pts[0][0], lastAt: last[0], current: last[1], lowest, highest, changes };
}

module.exports = { empty, load, save, serialize, record, trim, stats, stampOf };
