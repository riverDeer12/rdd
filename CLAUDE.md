# CLAUDE.md

## Status projekta (STATUS.md)

`STATUS.md` u korijenu repozitorija je kratki pregled stanja projekta. Iz njega se puni vlasnikov dashboard svih projekata.

- Na kraju svake sesije u kojoj si nešto promijenio ažuriraj `STATUS.md` i stavi ga u isti commit ili PR kao i samu promjenu.
- Ažuriraj: **Verzija**, **Zadnje ažurirano** (današnji datum), **Zadnje isporučeno** (najnovije gore, s datumom, najviše 6 stavki, starije briši) i **Čeka** (što je otvoreno i na kome: na tebi, na klijentu, na App Storeu ili Google Playu…).
- **Status** je jedno od: Aktivan, Čeka, Miruje, Gotov.
- **Klijent** mijenjaj samo kad znaš da se promijenio dogovor ili komunikacija. Ne izmišljaj; ako nešto ne znaš, ostavi kako je.
- Piši kratko i na hrvatskom, jedna stavka u jednom retku. Bez tajni, ključeva, lozinki i osobnih podataka (osim imena kontakt osobe).

## Pull requestovi i spajanje

Vlasnik je 18. 12. 2026. dao trajno dopuštenje: PR-ove koje otvoriš spoji u `master` odmah, bez čekanja na njegov pregled.

- Prije spajanja lokalno pokreni `python3 tools/build.py`, `python3 tools/check_links.py` (mora biti 0 problema), `python3 -m unittest discover -s tests` i `node --test tests/js/`, i pričekaj da provjere na PR-u prođu. Ako nešto ne prolazi, ne spajaj nego popravi ili javi vlasniku.
- Spajanje promjene u `src/`, `tools/` ili `tests/` odmah objavljuje rdd.software. Nakon spajanja pričekaj da „Build pages” i „pages build and deployment” uspiju i provjeri promijenjene stranice na živoj stranici.
- Iznimka su blog članci iz zakazane rutine (`docs/blog-guide.md`): oni i dalje čekaju da ih vlasnik pregleda i spoji.
- Ako spajanje iz tvog okruženja nije moguće, javi to vlasniku i ostavi PR otvoren.
