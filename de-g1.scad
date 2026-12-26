/*
German Grade 1 Braille (Deutsche Vollschrift)
Based on the official BSKDL / liblouis German tables:
  de-g1.ctb, de-g1-core.cti, de-g0-core.uti, de-chardefs6.cti,
  latinLetterDef6Dots.uti, litdigits6Dots.uti, spaces.uti
Licensed under LGPL 2.1 (matching liblouis and brailleSCAD).
*/

_br_litdigit = "0123456789";
_br_lowercase = "abcdefghijklmnopqrstuvwxyz\u00e4\u00f6\u00fc\u00df";
_br_math = "+<=>\u00b1\u00d7\u00f7\u2212";
_br_noletsignafter = ".'";
_br_punctuation = "!\"'()*,-./:;?[]{}\u00ab\u00bb\u2013\u2014\u2018\u2019\u201a\u201b\u201c\u201d\u201e\u201f\u2039\u203a";
_br_sign = "#$%&@\\^_|\u00a7\u00b0\u2026\u20ac";
_br_space = "\t \u0009\u000a\u000b\u000c\u000d\u00a0\u2000\u2001\u2002\u2003\u2004\u2005\u2006\u2007\u2008\u2009\u200a\u200b\u202f\u2800\ufeff";
_br_uppercase = "ABCDEFGHIJKLMNOPQRSTUVWXYZ\u00c4\u00d6\u00dc\u1e9e";

braille_case_table = [
  ["ABCDEFGHIJKLMNOPQRSTUVWXYZ\u00c4\u00d6\u00dc\u1e9e"],
  ["abcdefghijklmnopqrstuvwxyz\u00e4\u00f6\u00fc\u00df"]
];

braille_char_table = [
  // Whitespace
  ["\t", [0]],
  [" ", [0]],
  ["\u0009", [0]],
  ["\u000a", [0]],
  ["\u000b", [0]],
  ["\u000c", [0]],
  ["\u000d", [0]],
  ["\u00a0", [0]],
  ["\u2000", [0]],
  ["\u2001", [0]],
  ["\u2002", [0]],
  ["\u2003", [0]],
  ["\u2004", [0]],
  ["\u2005", [0]],
  ["\u2006", [0]],
  ["\u2007", [0]],
  ["\u2008", [0]],
  ["\u2009", [0]],
  ["\u200a", [0]],
  ["\u200b", [0]],
  ["\u202f", [0]],
  ["\u2800", [0]],
  ["\ufeff", [0]],

  // Lowercase Latin letters (a-z)
  ["a", [1]],
  ["b", [12]],
  ["c", [14]],
  ["d", [145]],
  ["e", [15]],
  ["f", [124]],
  ["g", [1245]],
  ["h", [125]],
  ["i", [24]],
  ["j", [245]],
  ["k", [13]],
  ["l", [123]],
  ["m", [134]],
  ["n", [1345]],
  ["o", [135]],
  ["p", [1234]],
  ["q", [12345]],
  ["r", [1235]],
  ["s", [234]],
  ["t", [2345]],
  ["u", [136]],
  ["v", [1236]],
  ["w", [2456]],
  ["x", [1346]],
  ["y", [13456]],
  ["z", [1356]],

  // German umlauts and sharp s (ä, ö, ü, ß)
  ["\u00e4", [345]],
  ["\u00f6", [246]],
  ["\u00fc", [1256]],
  ["\u00df", [2346]],

  // Literary digits (0-9)
  ["0", [245]],
  ["1", [1]],
  ["2", [12]],
  ["3", [14]],
  ["4", [145]],
  ["5", [15]],
  ["6", [124]],
  ["7", [1245]],
  ["8", [125]],
  ["9", [24]],

  // German punctuation (BSKDL / de-chardefs6.cti)
  ["!", [235]],
  ["\"", [236]],
  ["'", [6]],
  ["(", [2356]],
  [")", [2356]],
  ["*", [35]],
  [",", [2]],
  ["-", [36]],
  [".", [3]],
  ["/", [5,2]],
  [":", [25]],
  [";", [23]],
  ["?", [26]],
  ["[", [6,2356]],
  ["]", [6,2356]],
  ["{", [5,12356]],
  ["}", [5,12356]],
  ["\u00ab", [236]],
  ["\u00bb", [356]],
  ["\u2013", [6,36]],
  ["\u2014", [6,36]],
  ["\u2018", [6,236]],
  ["\u2019", [6,356]],
  ["\u201a", [6,236]],
  ["\u201b", [6,356]],
  ["\u201c", [356]],
  ["\u201d", [356]],
  ["\u201e", [236]],
  ["\u201f", [356]],
  ["\u2039", [6,236]],
  ["\u203a", [6,356]],

  // Signs & math
  ["#", [4,3456]],
  ["$", [4,234]],
  ["%", [3456,245,356]],
  ["&", [5,136]],
  ["+", [4,235]],
  ["<", [4,246,3]],
  ["=", [4,2356]],
  [">", [4,135,3]],
  ["@", [4,345]],
  ["\\", [4,34]],
  ["^", [4,2346]],
  ["_", [4,456]],
  ["|", [5,36]],
  ["\u00a7", [346]],
  ["\u00b0", [4,356]],
  ["\u00b1", [4,235,36]],
  ["\u00d7", [4,236]],
  ["\u00f7", [4,25]],
  ["\u2026", [3,3,3]],
  ["\u20ac", [4,15]],
  ["\u2212", [4,36]]
];

braille_table = [
  // BSKDL indicator opcodes
  ["capsletter", [46]],
  ["begcapsword", [45]],
  ["endcapsword", [6]],
  ["numsign", [3456]],
  ["letsign", [6]],

  // The 8 official German Vollschrift Lautgruppen (de-g1-core.cti)
  ["always", "sch", [156]],
  ["always", "au", [16]],
  ["always", "eu", [126]],
  ["always", "ei", [146]],
  ["always", "ch", [1456]],
  ["always", "st", [23456]],
  ["always", "\u00e4u", [34]],
  ["always", "ie", [346]],

  // German punctuation & number rules (de-g0-core.uti)
  ["prepunc", "\"", [236]],
  ["postpunc", "\"", [356]],
  ["endnum", "\"", [6,356]],
  ["prepunc", "\u00ab", [236]],
  ["postpunc", "\u00ab", [356]],
  ["prepunc", "\u00bb", [236]],
  ["postpunc", "\u00bb", [356]],
  ["midnum", ",", [2]],
  ["midnum", ".", [3]],
  ["endnum", ";", [6,23]],
  ["endnum", "?", [6,26]],
  ["endnum", "!", [6,235]],
  ["endnum", ":", [6,25]],
  ["midnum", "/", [5,2]],
  ["endnum", "/", [5,2]],
  ["always", "/", [5,2]],
  ["always", "...", [3,3,3]],
  ["always", ". . .", [3,3,3]],
  ["always", " - ", [0,6,36,0]],
  ["always", "--", [6,36]],
  ["always", "%", [3456,245,356]],
  ["always", "&", [5,136]],
  ["always", "\u20ac", [4,15]],
  ["always", "$", [4,234]]
];
// EOF
