# Changelog

## 0.1.1 (2026-12-23)

Corrected words, together with the JavaScript library, whose commit
[157a919](https://github.com/forzagreen/n2words/commit/157a9198bf451a1870337e7acba158c77e8ced04) this matches:

- **Hebrew, modern and Biblical**: above ten, the cardinal is the ordinal: 20th is "עשרים". 20th, 21st
  and 30th used to end alike. Ordinals now go as far as cardinals.
- **Romanian**: ordinals are "al … -lea", as in "al două sutelea" (200th, which was the same as
  100th), and go as far as cardinals. 12 is "doisprezece" in the masculine.
- **Swahili**: 10,001 is "elfu kumi, moja", no longer the same as 11,000, "elfu kumi na moja".
- **Finnish**: numbers below a million are one word with partitives, "kaksisataa", and every part of an
  ordinal is ordinal, "kahdessadas". 10^15 is "tuhat biljoonaa".
- **Hungarian**: 102 is "százkettő"; 12th is "tizenkettedik" and 13th "tizenharmadik".
- **Greek**: "δύο χιλιάδες", "δύο εκατομμύρια" and "εκατόν ένα".
- **Ukrainian and Russian**: 10,000th is one word, "десятитисячний" and "десятитысячный".
- **Lithuanian**: 2000th is "du tūkstantasis", naming the thousand once.
- **Italian**: 1,001,001 is "un milione e milleuno".
- **British English**: 1,005,000th is "one million five thousandth", without "and".
- **Polish**: 10^27 is "kwadryliard".

## 0.1.0 (2026-12-23)

First version: 51 languages in 74 regional variants, each with cardinals, ordinals and currency.

The words are those of the JavaScript library n2words at commit
[082b3ce](https://github.com/forzagreen/n2words/commit/082b3ceb6b1867bfd6fc19e606c354c7451b8a8d),
which is newer than its 6.4.0 release. They differ only past 2**53, where JavaScript rounds: in the
currency noun in Croatian, Lithuanian, Russian, Serbian and Ukrainian, and in ordinals of floats.
