#!/usr/bin/env node
/**
 * Ouranic 紫微斗数全量开源数据集 · 最终版（Final Edition）离线查询 CLI（零第三方 npm 依赖，只需 Node.js >= 18 + zstd）
 *
 * 功能：
 *   输入 4713 BC（-4712-01-01）至 2099 AD（2099-12-31）任意公历日期 + 出生钟表时刻 + 性别 + 全球任意城市名或经度/时区
 *   → 自动计算真太阳时（含 NOAA 均时差 + 国际日期变更线 ±180° 归一化 + 晚子时次日规则）
 *   → 查询 6,812 年公历→全人类唯一盘索引（solar-to-universal-bc4713-ad2099.jsonl.zst）
 *   → 输出精确的 518,400 唯一盘键（k）、对应甲子分片文件名（jiazi-XX-pinyin.jsonl.zst），
 *     若本地已下载该分片文件则可直接提取本命/大限/流年全文！
 *
 * 用法示例：
 *   node query-offline.mjs --date 1990-05-15 --time 14:30 --gender male --city 北京 --dir ./out
 *   node query-offline.mjs --date -0550-09-28 --time 08:00 --gender male --city 曲阜 --dir ./out
 *   node query-offline.mjs --date 1985-07-04 --time 20:15 --gender female --city "New York" --dir ./out
 *   node query-offline.mjs --date 2000-01-01 --time 23:30 --gender male --lon 104.07 --utc 480 --dir ./out
 *   node query-offline.mjs --date 1990-05-15 --time 14:30 --gender male --city 上海 --dir ./out --extract
 */

import { spawn } from 'node:child_process';
import { existsSync } from 'node:fs';
import { join } from 'node:path';
import readline from 'node:readline';

const STEMS = ['甲', '乙', '丙', '丁', '戊', '己', '庚', '辛', '壬', '癸'];
const BRANCHES = ['子', '丑', '寅', '卯', '辰', '巳', '午', '未', '申', '酉', '戌', '亥'];
const STEMS_PY = ['jia', 'yi', 'bing', 'ding', 'wu', 'ji', 'geng', 'xin', 'ren', 'gui'];
const BRANCHES_PY = ['zi', 'chou', 'yin', 'mao', 'chen', 'si', 'wu', 'wei', 'shen', 'you', 'xu', 'hai'];
const SHICHEN_LABELS = ['子时(23-01)', '丑时(01-03)', '寅时(03-05)', '卯时(05-07)', '辰时(07-09)', '巳时(09-11)', '午时(11-13)', '未时(13-15)', '申时(15-17)', '酉时(17-19)', '戌时(19-21)', '亥时(21-23)'];

function parseArgs(argv) {
  const args = {};
  for (let i = 0; i < argv.length; i++) {
    const a = argv[i];
    if (a.startsWith('--')) {
      const k = a.slice(2);
      const next = argv[i + 1];
      if (!next || next.startsWith('--')) args[k] = true;
      else { args[k] = next; i++; }
    }
  }
  return args;
}

function usage() {
  console.log(`用法:
  node query-offline.mjs --date <YYYY-MM-DD | -YYYY-MM-DD> --time <HH:MM> --gender <male|female> [地点选项] [--dir <数据目录>] [--late-zishi <next-day|current-day>] [--extract]

地点选项（二选一）:
  --city <城市/区县中文或英文名>   从 global-true-solar-time.jsonl.zst 自动匹配经度与时区（支持全球 35,050 地）
  --lon <东经度，西经为负> [--utc <时区标准偏移分钟，默认 480>]

示例:
  node query-offline.mjs --date 1985-07-04 --time 20:10 --gender male --city 上海 --dir ./out
  node query-offline.mjs --date -0550-09-28 --time 08:00 --gender male --city 曲阜 --dir ./out
  node query-offline.mjs --date 1995-03-10 --time 09:45 --gender female --city Tokyo --dir ./out`);
}

function parseAstroDate(str) {
  const m = String(str).trim().match(/^(-?\d+)-(\d{1,2})-(\d{1,2})$/);
  if (!m) throw new Error(`无效日期格式 "${str}"，请使用 YYYY-MM-DD（公元前用天文纪年如 -0550-09-28 = 公元前 551 年）`);
  const year = Number(m[1]);
  const month = Number(m[2]);
  const day = Number(m[3]);
  if (year < -4712 || year > 2099 || month < 1 || month > 12 || day < 1 || day > 31) {
    throw new Error(`日期超出索引覆盖范围 (-4712-01-01 ~ 2099-12-31): ${str}`);
  }
  return { year, month, day };
}

function formatAstroDate(y, m, d) {
  const ys = y < 0 ? `-${String(-y).padStart(4, '0')}` : String(y).padStart(4, '0');
  return `${ys}-${String(m).padStart(2, '0')}-${String(d).padStart(2, '0')}`;
}

function isLeapAstroYear(y) {
  if (y < 1582) return ((y % 4) + 4) % 4 === 0; // Julian calendar before 1582-10-15
  return y % 4 === 0 && (y % 100 !== 0 || y % 400 === 0);
}

function daysInMonth(y, m) {
  if (m === 2) return isLeapAstroYear(y) ? 29 : 28;
  return [0, 31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31][m];
}

function shiftAstroDate(date, deltaDays) {
  let { year, month, day } = date;
  let step = deltaDays;
  while (step > 0) {
    day++;
    if (year === 1582 && month === 10 && day === 5) day = 15; // Gregorian reform skip
    if (day > daysInMonth(year, month)) {
      day = 1;
      month++;
      if (month > 12) { month = 1; year++; }
    }
    step--;
  }
  while (step < 0) {
    day--;
    if (year === 1582 && month === 10 && day === 14) day = 4;
    if (day < 1) {
      month--;
      if (month < 1) { month = 12; year--; }
      day = daysInMonth(year, month);
    }
    step++;
  }
  return { year, month, day };
}

function calcTrueSolar({ year, month, day, clockHour, clockMinute, lon, utcOffsetMin, eotMin }) {
  const meridian = utcOffsetMin / 4;
  let deltaDeg = lon - meridian;
  if (deltaDeg > 180 || deltaDeg < -180) {
    deltaDeg = ((deltaDeg + 180) % 360 + 360) % 360 - 180;
  }
  const lonCorrMin = deltaDeg * 4;
  const totalCorrMin = lonCorrMin + eotMin;
  const rawMin = clockHour * 60 + clockMinute + totalCorrMin;
  const roundedSec = Math.round(rawMin * 60);
  const dayOffset = Math.floor(roundedSec / 86400);
  const secOfDay = ((roundedSec % 86400) + 86400) % 86400;
  const hour = Math.floor(secOfDay / 3600);
  const minute = Math.floor((secOfDay % 3600) / 60);
  const second = secOfDay % 60;
  const normMin = secOfDay / 60;
  const branch = (normMin >= 1380 || normMin < 60) ? 0 : Math.floor((normMin - 60) / 120) + 1;
  return { lonCorrMin, eotMin, totalCorrMin, dayOffset, hour, minute, second, normMin, branch };
}

function resolveDayOffset(solar, lateZishi = 'next-day') {
  const isLateZishi = solar.branch === 0 && solar.normMin >= 1380;
  if (solar.dayOffset < 0 && isLateZishi) return lateZishi === 'next-day' ? solar.dayOffset + 1 : solar.dayOffset;
  if (solar.dayOffset !== 0) return solar.dayOffset;
  if (isLateZishi) return lateZishi === 'next-day' ? 1 : 0;
  return 0;
}

function fallbackEoT(year, month, day, clockHour = 12, clockMinute = 0) {
  const leap = isLeapAstroYear(year);
  const dim = [0, 31, leap ? 29 : 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31];
  let doy = day;
  for (let m = 1; m < month; m++) doy += dim[m];
  const gamma = (2 * Math.PI / (leap ? 366 : 365)) * (doy - 1 + (clockHour + clockMinute / 60 - 12) / 24);
  return 229.18 * (0.000075 + 0.001868 * Math.cos(gamma) - 0.032077 * Math.sin(gamma) - 0.014615 * Math.cos(2 * gamma) - 0.040849 * Math.sin(2 * gamma));
}

async function lookupTrueSolarPackage(tstZstPath, cityQuery, mmdd, isLeap) {
  const z = spawn('zstd', ['-dc', '-q', tstZstPath], { stdio: ['ignore', 'pipe', 'pipe'] });
  const rl = readline.createInterface({ input: z.stdout, crlfDelay: Infinity });
  let eotMin = null;
  let exactMatch = null;
  let partialMatch = null;
  const qLower = cityQuery ? cityQuery.trim().toLowerCase() : '';

  for await (const line of rl) {
    if (!line) continue;
    if (eotMin === null && line.includes(`"mmdd":"${mmdd}"`)) {
      const obj = JSON.parse(line);
      if (obj.type === 'eot') {
        eotMin = (!isLeap && obj.equationOfTimeMinutesNonLeap !== null)
          ? obj.equationOfTimeMinutesNonLeap
          : obj.equationOfTimeMinutes;
      }
      if (!qLower && eotMin !== null) break;
      continue;
    }
    if (qLower && line.includes('"type":"location"')) {
      const lLower = line.toLowerCase();
      if (!lLower.includes(qLower)) continue;
      const obj = JSON.parse(line);
      const cZh = (obj.city || '').toLowerCase();
      const cEn = (obj.cityEn || '').toLowerCase();
      if (cZh === qLower || cEn === qLower) {
        if (!exactMatch || (obj.pop || 0) > (exactMatch.pop || 0) || (obj.scope === 'CN-city' && exactMatch.scope !== 'CN-city')) {
          exactMatch = obj;
        }
      } else if (!partialMatch) {
        partialMatch = obj;
      }
    }
  }
  try { z.kill(); } catch {}
  return { eotMin, location: exactMatch || partialMatch };
}

async function lookupSolarDateIndex(calZstPath, astroDateStr) {
  const needle = `"s":"${astroDateStr}"`;
  const z = spawn('zstd', ['-dc', '--long=27', '-q', calZstPath], { stdio: ['ignore', 'pipe', 'pipe'] });
  const rl = readline.createInterface({ input: z.stdout, crlfDelay: Infinity });
  let found = null;
  for await (const line of rl) {
    if (line.includes(needle)) {
      found = JSON.parse(line);
      break;
    }
  }
  try { z.kill(); } catch {}
  return found;
}

async function extractChartFromShard(shardPath, universalKey) {
  const needle = `"k":"${universalKey}"`;
  const z = spawn('zstd', ['-dc', '--long=27', '-q', shardPath], { stdio: ['ignore', 'pipe', 'pipe'] });
  const rl = readline.createInterface({ input: z.stdout, crlfDelay: Infinity });
  let found = null;
  for await (const line of rl) {
    if (line.includes(needle)) {
      found = JSON.parse(line);
      break;
    }
  }
  try { z.kill(); } catch {}
  return found;
}

async function main() {
  const args = parseArgs(process.argv.slice(2));
  if (args.help || !args.date || !args.time || !args.gender) {
    usage();
    process.exit(args.help ? 0 : 1);
  }
  if (args.gender !== 'male' && args.gender !== 'female') {
    throw new Error('--gender 必须是 male 或 female');
  }

  const date = parseAstroDate(args.date);
  const tm = String(args.time).match(/^(\d{1,2}):(\d{2})$/);
  if (!tm) throw new Error(`无效时间 "${args.time}"，请使用 HH:MM（24 小时制）`);
  const clockHour = Number(tm[1]);
  const clockMinute = Number(tm[2]);
  if (clockHour < 0 || clockHour > 23 || clockMinute < 0 || clockMinute > 59) {
    throw new Error(`时刻超出范围: ${args.time}`);
  }

  const dataDir = args.dir || '.';
  const calPath = join(dataDir, 'solar-to-universal-bc4713-ad2099.jsonl.zst');
  const tstPath = join(dataDir, 'global-true-solar-time.jsonl.zst');
  const lateZishi = args['late-zishi'] || 'next-day';

  const mmdd = `${String(date.month).padStart(2, '0')}-${String(date.day).padStart(2, '0')}`;
  let lon = args.lon !== undefined ? Number(args.lon) : undefined;
  let utcOffsetMin = args.utc !== undefined ? Number(args.utc) : 480;
  let eotMin = fallbackEoT(date.year, date.month, date.day, clockHour, clockMinute);
  let matchedLoc = null;

  if (existsSync(tstPath) && (args.city || lon === undefined)) {
    const pkg = await lookupTrueSolarPackage(tstPath, args.city || '', mmdd, isLeapAstroYear(date.year));
    if (pkg.eotMin !== null) eotMin = pkg.eotMin;
    if (args.city) {
      if (!pkg.location) throw new Error(`在 global-true-solar-time.jsonl.zst 中未找到城市 "${args.city}"`);
      matchedLoc = pkg.location;
      lon = pkg.location.lon;
      utcOffsetMin = pkg.location.utcOffsetMin;
    }
  }
  if (lon === undefined || !Number.isFinite(lon)) {
    lon = 120; // 默认按东经 120° 北京时间平太阳时
  }

  const solar = calcTrueSolar({
    year: date.year,
    month: date.month,
    day: date.day,
    clockHour,
    clockMinute,
    lon,
    utcOffsetMin,
    eotMin,
  });
  const dayOffset = resolveDayOffset(solar, lateZishi);
  const chartDate = shiftAstroDate(date, dayOffset);
  const chartDateStr = formatAstroDate(chartDate.year, chartDate.month, chartDate.day);

  if (!existsSync(calPath)) {
    throw new Error(`未找到日历索引文件: ${calPath}\n请先从 Release 下载 solar-to-universal-bc4713-ad2099.jsonl.zst`);
  }
  const calRow = await lookupSolarDateIndex(calPath, chartDateStr);
  if (!calRow) {
    throw new Error(`未在 6,812 年索引中找到公历日期 ${chartDateStr}`);
  }

  const jz = calRow.jz;
  const jzPad = String(jz).padStart(2, '0');
  const jzName = `${STEMS[jz % 10]}${BRANCHES[jz % 12]}`;
  const jzPy = `${STEMS_PY[jz % 10]}${BRANCHES_PY[jz % 12]}`;
  const universalKey = `${calRow.k}-${solar.branch}-${args.gender}`;
  const shardFile = `jiazi-${jzPad}-${jzPy}.jsonl.zst`;

  const result = {
    input: {
      date: formatAstroDate(date.year, date.month, date.day),
      time: args.time,
      gender: args.gender,
      location: matchedLoc ? `${matchedLoc.country}${matchedLoc.region ? ' / ' + matchedLoc.region : ''} / ${matchedLoc.city}` : `lon=${lon}, utcOffsetMin=${utcOffsetMin}`,
      lateZishi,
    },
    trueSolarTime: {
      clock: `${String(solar.hour).padStart(2, '0')}:${String(solar.minute).padStart(2, '0')}:${String(solar.second).padStart(2, '0')}`,
      longitudeCorrectionMin: +solar.lonCorrMin.toFixed(2),
      equationOfTimeMin: +solar.eotMin.toFixed(2),
      totalCorrectionMin: +solar.totalCorrMin.toFixed(2),
      dayOffset,
      effectiveSolarDate: chartDateStr,
      hourBranch: solar.branch,
      shichen: SHICHEN_LABELS[solar.branch],
    },
    calendarLookup: {
      era: calRow.era,
      jiaziIndex: jz,
      jiaziName: jzName,
      effectiveLunarMonth: calRow.lm,
      effectiveLunarDay: calRow.ld,
      isRawLeapMonth: Boolean(calRow.leap),
      universalDayKey: calRow.k,
    },
    datasetPointer: {
      universalChartKey: universalKey,
      shardFile,
      decompressCmd: `zstd -dc --long=27 ${shardFile} | grep '"k":"${universalKey}"'`,
    },
  };

  console.log(JSON.stringify(result, null, 2));

  if (args.extract) {
    const shardPath = join(dataDir, shardFile);
    if (!existsSync(shardPath)) {
      console.error(`\n[提示] 本地未找到分片文件 ${shardPath}，请先从 GitHub Release (final-edition) 下载该分片后再加 --extract。`);
      process.exit(2);
    }
    const rec = await extractChartFromShard(shardPath, universalKey);
    if (!rec) throw new Error(`未在分片 ${shardPath} 中找到 ${universalKey}`);
    console.log('\n=== 提取结果摘要 ===');
    console.log(`命盘键: ${rec.k} | ${rec.jzName}年 ${rec.lm}月${rec.ld}日 | ${rec.wxj} | 命宫主星: ${rec.ms || '空宫借对宫'}`);
    console.log(`本命维度: ${Object.keys(rec.natal).length} | 大限步数: ${rec.daxian.length} | 流年岁数: 1..${rec.liunian.length} | 流时移宫: ${rec.flow12.length}`);
    console.log('\n--- 本命 · 命格总览（节选）---\n' + rec.natal.overview.slice(0, 600) + '...\n');
  }
}

main().catch(e => {
  console.error('ERROR:', e.message);
  process.exit(1);
});
