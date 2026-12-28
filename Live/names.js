// Names that must not stand on the wall. The word lists are a start, not a guarantee: whoever gets
// through can be removed in the game with a right click, and settings.json takes more words (badWords).
const anywhere = [
  // Albanian
  'pidh', 'kurv', 'qifsh', 'qifte', 'qihesh', 'byth', 'bytha', 'lavir', 'pederast', 'mutqir', 'robqir', 'motrenqir', 'nenenqir', 'shkije', 'shkja',
  // English
  'fuck', 'bitch', 'nigga', 'nigger', 'faggot', 'pussy', 'whore', 'asshole', 'motherf', 'dickhead', 'blowjob', 'porn', 'hitler', 'heilh', 'pedofil', 'pedophil', 'kidnapp', 'rapist',
  // The neighbours, also as they write about Albanians
  'siptar', 'shiptar', 'jebem', 'jebote', 'kurac', 'pizda', 'pizdu', 'malakas', 'gamoto', 'gamiso', 'cazzo', 'puttana', 'troia', 'vaffan', 'orospu', 'sikerim', 'hurensohn', 'schlampe', 'fotze'
];
// Short ones only when they stand alone: "kar" is in Oskar, "mut" in Mutlu.
const alone = [
  'kar', 'kari', 'mut', 'muti', 'mutin', 'qij', 'qir', 'qire', 'qi', 'peder', 'pederi', 'rrospi',
  'fag', 'shit', 'cunt', 'dick', 'cock', 'penis', 'sex', 'sexy', 'rape', 'nazi', 'isis', 'kkk', 'slut', 'cum', 'anal', 'nude', 'nudes',
  'picka', 'jebi', 'cetnik', 'cetnici', 'ustasa', 'cigan', 'cigani', 'sikis', 'amk', 'skata', 'poutsa', 'merda'
];
// Words of the first list that are part of a harmless name.
const harmless = /troia(?=n)/g;

const lookAlike = { '0': 'o', '1': 'i', '3': 'e', '4': 'a', '5': 's', '7': 't', '8': 'b', '@': 'a', '$': 's', '!': 'i', '|': 'i', '€': 'e', 'ı': 'i', 'ł': 'l', 'ø': 'o', 'ß': 'ss',
  'а': 'a', 'в': 'b', 'е': 'e', 'к': 'k', 'м': 'm', 'н': 'h', 'о': 'o', 'р': 'p', 'с': 'c', 'т': 't', 'у': 'y', 'х': 'x', 'і': 'i', 'ј': 'j' };
// Each letter may be repeated: "kuuurv". A double one in the list must stay at least double, so Niger is not hit.
const loose = word => word.replace(/(.)\1*/g, run => run.length > 1 ? `${run[0]}{${run.length},}` : `${run}+`);

function plain(name) {
  return name.normalize('NFKD').toLowerCase().replace(/[\p{M}'’`\u200b-\u200f\u2060\ufeff]/gu, '').replace(/[^\sa-z]/gu, c => lookAlike[c] ?? (/\p{L}/u.test(c) ? c : ' '));
}

export function nameFilter(more = []) {
  const own = more.map(word => plain(String(word)).replace(/\s+/g, '')).filter(Boolean);
  const parts = new RegExp([...anywhere, ...own].map(loose).join('|'), 'u');
  const words = new RegExp(`^(?:${alone.map(loose).join('|')})$`, 'u');
  return name => {
    // Advertising: links and addresses.
    if (/https?:|www\.|t\.me\/|\.(com|net|org|ru|xyz|gg|tv|al)\b|discord\.gg/i.test(name)) return true;
    const text = plain(name), split = text.split(/\s+/).filter(Boolean);
    // "f u c k" and "k.u.r.v.e": single letters in a row are one word.
    const joined = [];
    let run = '';
    for (const word of [...split, '']) {
      if ([...word].length === 1) { run += word; continue; }
      if (run) joined.push(run);
      run = '';
      if (word) joined.push(word);
    }
    return joined.some(word => words.test(word) || parts.test(word.replace(harmless, '')));
  };
}
