# Tehnička dokumentacija: rdd.software

Tehnički opis web stranice RDD Software (R.D.D., obrt za računalno
programiranje, Rijeka): kako je stranica složena, kako se gradi i objavljuje,
koji alati i pozadinski poslovi postoje i što je pri pregledu koda uočeno kao
problem. Dokument opisuje stanje repozitorija `riverDeer12/rdd` (grana
`master`).

Postupci koji su već opisani u drugim dokumentima ovdje se ne ponavljaju,
nego se na njih upućuje:

| Dokument | Sadržaj |
| --- | --- |
| [docs/blog-guide.md](blog-guide.md) | kako se piše blog članak, koraci, `meta.json` i `main.html` formati, popis tema |
| [docs/blog-schedule.md](blog-schedule.md) | raspored objava za 52 tjedna (izlaz `tools/blog_day.py --plan`) |
| [docs/cloudflare.md](cloudflare.md) | HTTPS, sigurnosna zaglavlja, pravila predmemorije u Cloudflareu |
| [docs/google-business-profile.md](google-business-profile.md) | postavljanje Google Business profila |
| [docs/testimonial-request.md](testimonial-request.md) | predložak e-maila za izjave klijenata |

## Sadržaj

1. [Pregled](#1-pregled)
2. [Arhitektura](#2-arhitektura)
   - [2.1 Build: od `src/` do objavljenih stranica](#21-build-od-src-do-objavljenih-stranica)
   - [2.2 Jezici (i18n)](#22-jezici-i18n)
   - [2.3 Privola za kolačiće i Google Analytics](#23-privola-za-kolačiće-i-google-analytics)
   - [2.4 Svijetla i tamna tema](#24-svijetla-i-tamna-tema)
   - [2.5 Vodič s gotovim odgovorima](#25-vodič-s-gotovim-odgovorima)
   - [2.6 Kontakt obrazac, procjena cijene i rezervacija](#26-kontakt-obrazac-procjena-cijene-i-rezervacija)
3. [Struktura stranica i sadržaja](#3-struktura-stranica-i-sadržaja)
4. [Alati (`tools/`)](#4-alati-tools)
5. [JavaScript moduli](#5-javascript-moduli)
6. [Pozadinski poslovi i integracije](#6-pozadinski-poslovi-i-integracije)
7. [Konfiguracija](#7-konfiguracija)
8. [Build i deploy](#8-build-i-deploy)
9. [Testovi](#9-testovi)
10. [Poznata ograničenja i nalazi](#10-poznata-ograničenja-i-nalazi)

---

## 1. Pregled

| Stavka | Vrijednost |
| --- | --- |
| Domena | `rdd.software` (datoteka `CNAME`) |
| Hosting | GitHub Pages, javni repozitorij `riverDeer12/rdd`, grana `master` |
| Ispred hostinga | Cloudflare (DNS, HTTPS, zaglavlja, predmemorija; vidi [cloudflare.md](cloudflare.md)) |
| Vrsta stranice | statična, bez poslužiteljskog koda i bez baze podataka |
| Jezici | hrvatski (zadani, bez prefiksa), engleski `en/`, talijanski `it/`, njemački `de/` |
| Izvori | `src/*.html` (42 stranice, sva četiri jezika u jednoj datoteci) |
| Generator | `tools/build.py` (Python 3, samo standardna biblioteka) |
| Vanjski servisi | Google Analytics (uz privolu), FormSubmit (kontakt obrazac), Cal.com (rezervacija konzultacija), GeoJS (država iz IP adrese), LinkedIn API, Wikimedia Commons (fotografije za blog) |

Glavna podjela repozitorija:

| Putanja | Uloga | Uređuje se ručno? |
| --- | --- | --- |
| `src/*.html` | izvori svih stranica, svi jezici jedan uz drugi | da |
| `src/testimonials.json` | potvrđene izjave klijenata za početnu stranicu; prazan popis = odjeljka nema (vidi `docs/testimonial-request.md`) | da |
| `*.html` u korijenu (osim `404.html` i `googlea…html`) | hrvatske stranice | ne, generira `tools/build.py` |
| `en/`, `it/`, `de/` | stranice na ostalim jezicima + `feed.xml` | ne, generira `tools/build.py` |
| `sitemap.xml`, `feed.xml` | mapa stranice i RSS bloga | ne, generira `tools/build.py` |
| `404.html` | stranica „nije pronađeno”, svi jezici jedan uz drugi, apsolutne putanje | da |
| `css/`, `css/fonts/` | stilovi i fontovi (lokalno posluženi, bez Google Fonts) | da |
| `js/` | skripte (vidi [poglavlje 5](#5-javascript-moduli)) | da |
| `images/` | slike; `images/og/` slike za dijeljenje, `images/blog/` fotografije u člancima | dio generiraju alati |
| `demo/` | statične demo stranice (`cleaning/`, `apartments/`, zajednički `fonts/`) | da, `build.py` ih ne dira |
| `tools/` | Python alati | da |
| `docs/` | dokumentacija za održavanje | da |
| `.github/workflows/` | GitHub Actions | da |
| `_config.yml` | Jekyll postavke za GitHub Pages (isključuje `src`, `tools`, `docs`, `tests`) | da |
| `robots.txt`, `ads.txt`, `site.webmanifest`, favicon datoteke | statične datoteke u korijenu | da |
| `RDD_cjenik_price_list.csv` | cjenik za preuzimanje (poveznica sa `src/pricing.html`) | da |

Konvencije rada:

- Promjene stranice (izvori, CSS, JS, alati) commitaju se izravno na `master`.
- Blog članci idu na granu `blog/<slug>` i u pull request prema `master`;
  PR se spaja odmah nakon provjera (trajno dopuštenje vlasnika od 18. 12. 2026.;
  detalji u [blog-guide.md](blog-guide.md)).
- GitHub Actions nakon pusha na `master` pokreće build, commita generirane
  datoteke i traži novu objavu na GitHub Pages ([poglavlje 8](#8-build-i-deploy)).

---

## 2. Arhitektura

### 2.1 Build: od `src/` do objavljenih stranica

Svaka stranica u `src/` napisana je jednom, sa sva četiri jezika jedan uz
drugi (`<span data-lang="hr">…</span><span data-lang="en">…</span>…`).
`tools/build.py` od svake izvorne stranice napravi četiri statične stranice:

```
src/pricing.html  ->  pricing.html       hrvatski (zadani, bez prefiksa)
                      en/pricing.html    engleski
                      it/pricing.html    talijanski
                      de/pricing.html    njemački
```

Redoslijed obrade jedne stranice u jednom jeziku (`main()`):

1. `render()`: ukloni elemente s `data-lang` drugih jezika (cijele retke kad
   na retku nema ničeg drugog), prevede atribute, prepiše URL-ove, pretvori
   gumbe za jezik u poveznice, upiše `<title>` i blok u `<head>`.
2. Godina u podnožju: skripta `COPYRIGHT_SCRIPT` (`document.write(...)`)
   zamjenjuje se godinom u trenutku builda.
3. `breadcrumbs()`: putanja Početna › odjeljak › stranica iznad `<h1>` i isti
   podaci kao `BreadcrumbList` JSON-LD (sve osim `index.html`).
4. `read_next()`: u blog članku popis „pročitajte i” (`<ul class="page-related">`)
   dobiva na vrh najnoviji drugi članak, ako već nije na popisu.
5. `project_data()`: stranice `*-details.html` dobivaju JSON-LD `CreativeWork`
   (naziv iz `<h1>`, opis, `og:image`, godina iz `.project-year`, živa
   poveznica iz `.project-links`).
6. `author_links()`: ime autora (`AUTHOR`) na blogu postaje poveznica na
   `author.html`; na `author.html` oznaka
   `<!-- articles: filled in by tools/build.py … -->` zamjenjuje se popisom
   svih članaka.
7. Datoteka se zapisuje samo ako se sadržaj promijenio; promijenjene
   kombinacije (stranica, jezik) pamte se za `sitemap.xml`.

Nakon svih stranica: `write_sitemap()` i, ako postoji `src/blog.html`,
`write_feeds()`.

Konvencije u izvorima (iz docstringa `build.py`):

| U izvoru | Rezultat u jeziku `xx` |
| --- | --- |
| `data-lang="xx"` na elementu | element ostaje samo u jeziku `xx` |
| `<html data-title-xx data-description-xx>` | `<title>` i meta description (obavezno za sve jezike, inače `ValueError`) |
| `data-ph-xx` | `placeholder` |
| `data-alt-xx` | `alt` |
| `data-aria-label-xx`, `data-title-xx` | `aria-label`, `title` |
| `data-content-xx` na `<meta>` | `content` (npr. `og:image` po jeziku) |
| `data-label-xx` na `<option>` | tekst opcije |
| `button.lang-switch__btn[data-set-lang]` | `<a>` na istu stranicu u drugom jeziku, aktivni dobiva `is-active` i `aria-current="page"` |

Prepisivanje URL-ova (samo za `en`, `it`, `de`): sidra, apsolutni URL-ovi,
`mailto:`/`tel:` i putanje koje počinju s `/` ostaju; poveznica na drugu
stranicu iz `src/` ostaje relativna (ista jezična mapa); sve ostalo (CSS, JS,
slike, CSV) dobiva prefiks `../`. Isto vrijedi za `srcset`.

Blok koji se umeće odmah iza `<title>` (prije `js/i18n.js`, koji ga čita):
meta description, `canonical`, `hreflang` za sva četiri jezika i
`x-default` (engleski, `X_DEFAULT`), `og:locale`, `og:title`,
`og:description`, `og:url` i RSS poveznica na feed tog jezika.

Na vrh svake generirane datoteke dodaje se komentar
`<!-- Generated by tools/build.py from src/<page> - edit the source, not this file. -->`.

**Sitemap** (`write_sitemap`): svi URL-ovi u sva četiri jezika s
`xhtml:link` alternativama; `lastmod` se postavlja na današnji datum samo za
promijenjene stranice (ostali zadržavaju prethodnu vrijednost iz postojećeg
`sitemap.xml`); promjena samo godine u podnožju (`COPYRIGHT_YEAR`) se ne
računa, pa prvi build u novoj godini ne mijenja `lastmod`. Prioritet iz rječnika
`PRIORITY`, inače `0.6`.

**RSS** (`write_feeds`): po jedan `feed.xml` za svaki jezik (`feed.xml`,
`en/feed.xml`, …), stavke se čitaju iz popisa u `src/blog.html` (regex
`ITEM`: `<time datetime>`, `.blog-list__title`, `.blog-list__excerpt`),
`pubDate` je datum članka u 07:00 UTC.

**Breadcrumb odjeljci** (`crumb_section`):

| Stranice | Odjeljak | Poveznica odjeljka |
| --- | --- | --- |
| `blog-*.html`, `author.html` | Blog | `blog.html` |
| skup `SERVICES` (`web-development`, `mobile-apps`, `custom-software`, `maintenance`, `cleaning-websites`, `web-design-rijeka`, `apartment-websites`, `restaurant-websites`, `salon-websites`, `tour-rental-websites`) | Usluge | `services.html` |
| `*-details.html` | Projekti | `index.html#works` |
| ostalo | (bez odjeljka) | Početna › stranica |

### 2.2 Jezici (i18n)

Dva mehanizma rade zajedno:

1. **Build** (`tools/build.py`) daje svakom jeziku zaseban URL; prebacivač
   jezika postaje običan skup poveznica, `hreflang` poveznice su u `<head>`.
2. **`js/i18n.js`** (u `<head>`, bez `defer`) odlučuje samo hoće li
   posjetitelja preusmjeriti, i to samo na hrvatskim (neprefiksiranim)
   stranicama:
   - adrese pod `/en/`, `/it/`, `/de/` uvijek se prikazuju kakve jesu;
   - pretraživači (regex `CRAWLER`) se nikad ne preusmjeravaju;
   - redoslijed: jezik odabran u prebacivaču (`localStorage` `rdd-lang`),
     zatim jezik države iz IP adrese (`rdd-lang-geo`, upit prema
     `https://get.geojs.io/v1/ip/country`, istek 1500 ms); ako upit ne uspije,
     jezik preglednika (`navigator.languages`, `browserLang()`) ako ga stranica
     ima, inače engleski;
   - mapa država → jezik u `COUNTRY_LANG` (HR, BA → hr; IT, SM, VA → it;
     DE, AT, CH, LI → de);
   - pri prvom posjetu stranica je skrivena klasom `i18n-pending`
     (`css/i18n.css`) dok se država ne dozna.

Stranice koje još nose sve jezike jedan uz drugi (samo `404.html`)
prebacuju jezik na mjestu: `css/i18n.css` skriva sve `[data-lang]` koji ne
odgovaraju `<html lang>`, a `i18n.js` mijenja `lang`, naslov i šalje događaj
`rdd:langchange` (sluša ga `guide.js`, `contact.js`, `booking.js`).

`i18n.js` također otvara i zatvara padajući izbornik jezika na mobitelu
(`.lang-menu`).

### 2.3 Privola za kolačiće i Google Analytics

`js/consent.js` (na kraju `<body>`):

- Google Analytics (gtag, ID u konstanti `GA_ID`) učitava se tek kad
  posjetitelj klikne „Prihvati”. Izbor se sprema u `localStorage` pod
  `rdd-consent` (`granted` / `denied`).
- Bez spremljenog izbora prikazuje se traka (`.consent-banner`, stil u
  `css/consent.css`) s tekstovima za sva četiri jezika kao `data-lang` spanovi.
- Poveznice s `[data-consent-open]` (podnožje, „Postavke kolačića”) ponovno
  otvaraju traku.
- Pri odbijanju se postavlja `ga-disable-<GA_ID>` i brišu kolačići `_ga*`
  na svim razinama domene.
- `window.rddTrack(name, params)` šalje događaj samo uz privolu. Događaji u kodu:

| Događaj | Izvor |
| --- | --- |
| `contact_click` (`method`: email / phone / linkedin) | `consent.js`, klik na `mailto:`, `tel:`, LinkedIn |
| `cta_click` (`cta`: enquiry / booking, `cta_position` iz `data-cta`) | `consent.js`, poveznice na `#contact` / `#booking` |
| `cta_click` (`cta: calculator_demo`) | `calc-demo.js` |
| `guide_open`, `guide_choice`, `guide_contact` | `guide.js` |
| `estimate_sent` | `estimate.js` |
| `generate_lead` (`method`: contact_form / consultation) | `contact.js`, `booking.js` |
| `booking_open` | `booking.js` |

Stranice projekata (`*-details.html`) ne učitavaju `consent.js`, pa na njima
nema ni trake ni Analyticsa (vidi [nalaze](#10-poznata-ograničenja-i-nalazi)).

### 2.4 Svijetla i tamna tema

- `js/theme.js` (u `<head>`, bez `defer`) postavlja `<html data-theme="dark|light">`
  prije iscrtavanja: spremljeni izbor (`localStorage` `rdd-theme`), inače
  postavka sustava (`prefers-color-scheme`).
- Dok posjetitelj sam ne odabere temu, prati promjene postavke sustava.
- Gumbi `[data-toggle-theme]` mijenjaju temu i postavljaju `aria-pressed`.
- Stranica je dizajnirana tamno; `css/theme.css` sadrži samo svijetlu paletu
  (pravila za `html[data-theme="light"]`).

### 2.5 Vodič s gotovim odgovorima

`js/guide.js` + `css/guide.css`: gumb „Pomoć” u donjem desnom kutu otvara
mali panel u kojem posjetitelj ne tipka, nego bira ponuđene odgovore.

- Tijek razgovora je u `FLOW` (čvorovi: `start`, `website`, `shop`, `app`,
  `mobile`, `webapp`, `unsure`, `existing`, `maint`, `upgrade`, `takeover`,
  `price`, `talk`, `other`). Čvor ima odgovor, poveznice (`links`), sljedeće
  izbore (`choices`) i opcionalno `contact` (vrsta projekta za kontakt obrazac).
- Tekstovi za sva četiri jezika su u `TEXT`; jezik se čita iz `<html lang>`,
  rezervni je engleski.
- „Nisam pronašao/la što tražim” šalje posjetitelja na `index.html#contact`
  s već upisanim izborima: na početnoj stranici izravno puni obrazac, inače
  zapisuje `sessionStorage` `rdd-estimate` (`{type, budget: '', summary}`),
  koji čita `contact.js`.
- Cijene u odgovorima prepisane su iz cjenika (`pricing.html`) i moraju se
  mijenjati zajedno s njim.
- Na mobitelu se panel podiže iznad trake `.sticky-cta` (MutationObserver).

### 2.6 Kontakt obrazac, procjena cijene i rezervacija

```
pricing.html (estimate.js) ──┐
price-calculator.html        │  sessionStorage 'rdd-estimate'
  (calc-demo.js) ────────────┼──────────────────────────────►  index.html#contact
guide.js (bilo koja stranica)┘   {type, budget, summary}        (contact.js: applyEstimate)
                                                                     │
                                                                     ▼
                                                          FormSubmit (AJAX, JSON)
                                                                     │
                                                                     ▼
                                                            e-mail na info@rdd.software

index.html#booking (booking.js) ──► Cal.com inline embed (učitava se tek na klik)
```

- **`contact.js`**: obrazac `#contact-form` šalje JSON na FormSubmit
  (`ENDPOINT`, nasumični alias umjesto adrese). Nazivi polja u e-mailu su
  hrvatski. Provjera: ime, ispravan e-mail i poruka. Neobavezno
  polje `cf-source` („Kako ste nas našli?”) stiže samo u e-mailu, ne u
  Analytics. Skriveno polje `_honey`
  (`#cf-hp`) služi protiv spama. Uspjeh šalje `generate_lead`.
  `applyEstimate()` jednom pročita i obriše `rdd-estimate`, odabere vrstu
  projekta (`cf-type`, `<select>`) i budžet (`cf-budget`, radio gumbi) ako
  takva vrijednost postoji, i upiše sažetak na početak poruke.
- **`estimate.js`** (`#estimate-form` na `pricing.html`): vrsta projekta,
  opseg (`SCOPE` množitelji početne cijene), vizualni identitet i dodaci daju
  raspon cijene zaokružen na 100 € i okvirni rok. Gumb `#estimate-send`
  predaje izračun kontakt obrascu; budžet se bira iz `BUDGETS` prema sredini raspona.
- **`calc-demo.js`** (`#calc-form` na `price-calculator.html`): demo
  kalkulatora za tvrtke za čišćenje s izmišljenim cijenama (`RATES`,
  `WINDOWS`, `MINIMUM`); gumb `#calc-send` predaje sažetak s fiksnim
  `type: 'Web stranica'` i `budget: '1.000 – 3.000 €'`.
- **`booking.js`** (`#cal-open`, `#cal-inline` na početnoj): ništa se ne
  učitava s Cal.coma dok posjetitelj ne klikne. Po jedan Cal.com događaj za
  svaki jezik (`CAL_LINKS`), tema prati `data-theme`, ime i e-mail se
  preuzimaju iz kontakt obrasca. Pri promjeni jezika otvoreni kalendar se zatvara.

---

## 3. Struktura stranica i sadržaja

Sve stranice osim `404.html`, verifikacijske datoteke `googlea…html` i
`demo/` nastaju iz `src/`.

| Vrsta | Izvori u `src/` | Napomene |
| --- | --- | --- |
| Početna | `index.html` | sekcije `#intro`, `#about`, `#services`, `#works`, `#faq`, `#contact`, `#booking`; jedina s kontakt obrascem i rezervacijom; bez breadcrumba |
| Usluge | `services.html` (pregled), `web-development.html`, `mobile-apps.html`, `custom-software.html`, `maintenance.html`, `cleaning-websites.html`, `web-design-rijeka.html`, `apartment-websites.html`, `restaurant-websites.html`, `salon-websites.html`, `tour-rental-websites.html` | breadcrumb Početna › Usluge › …; stil `css/pages.css`; `services.html` ih nabraja u odjeljku „Za vašu djelatnost” |
| Suradnja | `how-we-work.html` | koraci suradnje, rokovi i plaćanje prema `terms.html`; poveznica u podnožju (Tvrtka), na početnoj ispod „Kako radimo” i na `services.html`; breadcrumb Početna › Kako radimo |
| Cijene | `pricing.html` (cjenik + procjena), `price-calculator.html` (demo kalkulatora) | `pricing.html` je ujedno predložak za `tools/new_page.py` |
| Projekti | `apex-performance-details.html`, `paapica-details.html`, `petro-bulk-details.html`, `pulseboard-details.html`, `reviv-plus-details.html`, `rimap-details.html`, `snow-festival-details.html`, `topple-details.html`, `yufe-details.html` | zaseban predložak i stil `css/project_details_style.css`; build dodaje JSON-LD `CreativeWork`; nemaju `consent.js`, `guide.js`, `main.js` |
| Blog | `blog.html` (popis), `blog-*.html` (13 članaka), `author.html` | popis u `blog.html` je izvor za RSS, „pročitajte i” i popis na `author.html`; pisanje: [blog-guide.md](blog-guide.md) |
| Demo | `demos.html` (popis) + `demo/cleaning/`, `demo/apartments/` | demo stranice su samostalne, `noindex, nofollow`, jezik kroz `?lang=`, fontovi u `demo/fonts/`; `build.py` ih ne obrađuje i nisu u `sitemap.xml` |
| Pravne | `privacy.html`, `terms.html` | prioritet u sitemapu `0.3`; politika privatnosti navodi GeoJS, FormSubmit, Cal.com i Google Analytics |
| 404 | `404.html` (ručno, u korijenu) | svi jezici jedan uz drugi, apsolutne putanje (`/css/…`, `/js/…`) jer je GitHub Pages poslužuje za bilo koji URL |

Zajednički dijelovi glavnih stranica (zaglavlje, izbornik, podnožje) kopirani
su u svakom izvoru; nema sustava predložaka (includeova). `new_page.py`
nove stranice gradi kopiranjem `src/pricing.html`.

Slike:

- `images/og/<slug>-<lang>.jpg` (za društvene mreže) i `.webp` (naslovna slika
  članka i sličica u popisu) generira `tools/og_image.py`.
- `images/blog/<slug>.webp` sprema `tools/blog_photo.py`.
- Fontovi: `css/fonts.css` (uvozi ga `css/styles.css`) s lokalnim `woff2`
  datotekama u `css/fonts/`; `tools/fonts/` sadrži iste fontove kao `.ttf` za Pillow.

CSS datoteke:

| Datoteka | Namjena |
| --- | --- |
| `styles.css` | glavni stil (predložak „Luther”) |
| `fonts.css` | `@font-face` za lokalne fontove |
| `i18n.css` | prikaz samo aktivnog jezika, prebacivač jezika, `i18n-pending`, `.sticky-cta`, breadcrumb |
| `theme.css` | svijetla tema |
| `consent.css` | traka za kolačiće |
| `guide.css` | vodič |
| `home.css` | početna: hero CTA, koraci, kontakt obrazac |
| `pages.css` | stranice usluga i blog |
| `cta.css` | blok „Imate projekt na umu?” |
| `calc-demo.css` | demo kalkulator |
| `project_details_style.css` | stranice projekata |

---

## 4. Alati (`tools/`)

Svi alati pokreću se iz korijena repozitorija s `python3`. `build.py`,
`check_links.py`, `linkedin_post.py`, `site_check.py` i `blog_day.py` koriste
samo standardnu biblioteku; `og_image.py`, `blog_photo.py` i
`new_page.py --blog` trebaju **Pillow** (`pip install -r tools/requirements.txt`).

### 4.1 `build.py`

```
python3 tools/build.py
```

Gradi sve jezične verzije, `sitemap.xml` i RSS (opis u [2.1](#21-build-od-src-do-objavljenih-stranica)).
Ispisuje `built N pages x 4 languages, M files changed`. Na grešku u izvoru
(nezatvoren element s `data-lang`, nedostaje `data-title-xx` /
`data-description-xx`, nema `<h1>` za breadcrumb) prekida s `ValueError`.

### 4.2 `check_links.py`

```
python3 tools/check_links.py
```

Za sve generirane stranice (korijen i `en/`, `it/`, `de/`) provjerava da svaki
relativni `href`, `src` i `srcset` vodi na postojeću datoteku i da svako
`#sidro` postoji kao `id` u ciljnoj stranici. Preskače vanjske URL-ove, `#`,
`#0` i prazne vrijednosti. Izlazni kod 1 ako ima problema (build workflow
tada pada).

### 4.3 `new_page.py`

```
python3 tools/new_page.py <slug> --parts <dir> [--blog]
```

- Ulaz: `<dir>/<slug>.meta.json` (naslovi, opisi, opcionalno `nav`,
  `og_type`, `jsonld`; uz `--blog` obavezno `date`, `headline`, `excerpt`)
  i `<dir>/<slug>.main.html` (sadržaj `<main>`, svi jezici).
- Uzima `src/pricing.html` kao predložak (uklanja stil cjenika i
  `estimate.js`, dodaje `home.css` i `pages.css`), umeće JSON-LD po jeziku i
  na kraj sadržaja dodaje CTA blok (`CTA`).
- `--blog`: dodaje naslovne slike (`add_cover`), upisuje članak na vrh popisa
  u `src/blog.html` za sva četiri jezika (`list_on_blog`) i poziva
  `og_image.main([slug])`.
- Slug: samo mala slova, znamenke i pojedinačne crtice.
- Formati i postupak: [blog-guide.md](blog-guide.md). Nakon toga pokrenuti
  `build.py` i `check_links.py`.

### 4.4 `og_image.py`

```
python3 tools/og_image.py <slug> [<slug> ...]
```

Za svaki jezik crta sliku 1200×630 (naslov iz `<h1 class="article-title" data-lang="xx">`,
tamna pozadina, jelen iz `images/about-photo.webp`, oznaka BLOG, podnožje
„RDD Software · rdd.software”), sprema `images/og/<slug>-<lang>.jpg` i
`.webp`, i u `src/<slug>.html` postavlja `og:image` s `data-content-xx` te
`"image"` u JSON-LD-u svakog jezika.

### 4.5 `blog_photo.py`

```
python3 tools/blog_photo.py search "<english words>"
python3 tools/blog_photo.py get "File:<title>.jpg" <slug>
```

Traži fotografije na Wikimedia Commons (samo JPEG, vodoravne, širine ≥ 1600 px,
licence CC0 / javno vlasništvo / CC BY / CC BY-SA). `get` sprema
`images/blog/<slug>.webp` (širina 1200 px) i ispisuje autora, licencu i
stranicu za potpis. Kod ograničenja brzine čeka i pokušava ponovno (do 8 puta).

### 4.6 `blog_day.py`

```
python3 tools/blog_day.py          # "yes" ako je danas dan za članak, inače "no"
python3 tools/blog_day.py --next   # sljedeći termin, RFC 3339 UTC (06:58 po zagrebačkom vremenu)
python3 tools/blog_day.py --plan   # dani za sljedeća 52 tjedna
```

Jedan članak tjedno; dan u tjednu određuje SHA-256 od `rdd-blog-<godina>-<tjedan>`
(ISO tjedan), pa je nasumičan, ali stalan. „Danas” je datum u
`Europe/Zagreb`. `docs/blog-schedule.md` je izlaz `--plan`.

### 4.7 `linkedin_post.py`

```
python3 tools/linkedin_post.py <slug> [<slug> ...]
```

Objavljuje novi članak na LinkedIn stranici tvrtke (Posts API, `https://api.linkedin.com/rest`):
hrvatski naslov, sažetak iz popisa u `src/blog.html` (ili meta description),
poveznicu i sliku `images/og/<slug>-hr.jpg`. Verzija API-ja je
`LINKEDIN_VERSION` ili mjesec od prije otprilike dva mjeseca (`YYYYMM`).
Ako nema pristupnih podataka ili LinkedIn odbije objavu, otvara GitHub issue
s gotovim tekstom i slikom i spominje vlasnika repozitorija (kod greške 401
savjetuje obnovu tokena). Pokreće ga `.github/workflows/linkedin.yml`.

### 4.8 `site_check.py`

```
python3 tools/site_check.py [--site https://rdd.software/] [--report report.md]
```

Provjera žive stranice: sve stranice iz `sitemap.xml` (i njihove `hreflang`
alternative), svi linkovi, slike, stilovi i skripte (i vanjski), sidra na
vlastitim stranicama, dostupnost FormSubmita (adresa se čita iz
`js/contact.js`) i postojanje Cal.com događaja (čitaju se iz `js/booking.js`).
Domene iz `BOT_WALLS` (LinkedIn, FormSubmit) s odgovorom 403/429/999 se
preskaču; `KNOWN` sadrži poznate probleme koji idu pod „Provjeriti ručno”.
Izvještaj je na hrvatskom (Markdown); izlazni kod 1 ako nešto ne radi.

---

## 5. JavaScript moduli

| Datoteka | Gdje se učitava | Kada | Uloga |
| --- | --- | --- | --- |
| `i18n.js` | sve iz `src/` osim `services.html` i `author.html`; `404.html` | `<head>`, bez `defer` | preusmjeravanje po jeziku, jezik na mjestu (404), izbornik jezika na mobitelu |
| `theme.js` | isto kao `i18n.js` | `<head>`, bez `defer` | tema prije iscrtavanja, gumb za temu |
| `consent.js` | glavne stranice (29 izvora) i `404.html`; ne na `*-details.html` | kraj `<body>` | privola, Google Analytics, `window.rddTrack` |
| `guide.js` | iste 29 stranica (ne na 404) | kraj `<body>` | vodič s gotovim odgovorima |
| `contact.js` | `index.html` | kraj `<body>` | kontakt obrazac, prijem `rdd-estimate` |
| `booking.js` | `index.html` | kraj `<body>` | Cal.com rezervacija |
| `estimate.js` | `pricing.html` | kraj `<body>` | okvirni izračun cijene |
| `calc-demo.js` | `price-calculator.html` | kraj `<body>` | demo kalkulatora za čišćenje |
| `sticky-cta.js` | usluge, cjenik, kalkulator, `demos.html`, blog (25 izvora) | kraj `<body>` | traka „Pošaljite upit” na mobitelu nakon 500 px skrolanja; skriva se uz podnožje i dok je traka za kolačiće otvorena |
| `main.js` | glavne stranice | kraj `<body>` | iz predloška „Luther”: mobilni izbornik, isticanje aktivne sekcije, zatvaranje alert okvira, glatko skrolanje (`.smoothscroll`) |
| `plugins.js` | glavne stranice | prije `main.js` | biblioteke trećih strana: mailtoui v1.0.3 (MIT) i MoveTo |

Ključevi u pregledniku:

| Ključ | Spremište | Postavlja | Čita |
| --- | --- | --- | --- |
| `rdd-lang` | `localStorage` | `i18n.js` (klik na jezik) | `i18n.js` |
| `rdd-lang-geo` | `localStorage` | `i18n.js` (GeoJS) | `i18n.js` |
| `rdd-theme` | `localStorage` | `theme.js` | `theme.js` |
| `rdd-consent` | `localStorage` | `consent.js` | `consent.js` |
| `rdd-estimate` | `sessionStorage` | `estimate.js`, `calc-demo.js`, `guide.js` | `contact.js` (čita i briše) |

Događaj `rdd:langchange` (`CustomEvent`, `detail` = jezik) šalje samo
`i18n.js` na stranicama sa svim jezicima (404); slušaju ga `guide.js`,
`contact.js` i `booking.js`.

Sve skripte su IIFE bez ovisnosti i bez build koraka; svaki modul ima
tekstove za sva četiri jezika i engleski kao rezervu. Gdje se koristi
`localStorage`/`sessionStorage`, pristup je u `try/catch`.

---

## 6. Pozadinski poslovi i integracije

### 6.1 GitHub Actions

| Workflow | Okidač | Koraci | Dozvole | Tajne / tokeni |
| --- | --- | --- | --- | --- |
| `build.yml` („Build pages”) | push na `master` koji mijenja `src/**`, `tools/**` ili sam workflow; ručno (`workflow_dispatch`) | checkout → `python3 tools/build.py` → `python3 tools/check_links.py` → ako ima promjena, commit „Build pages from src/” kao `github-actions[bot]` i push → `gh api --method POST repos/<repo>/pages/builds` | `contents: write`, `pages: write` | `github.token` (kao `GH_TOKEN`) |
| `linkedin.yml` („LinkedIn”) | push na `master` koji mijenja `src/blog-*.html` | checkout (`fetch-depth: 0`) → novi članci = `git diff --diff-filter=A` između `before` i `GITHUB_SHA` → čekanje da `https://rdd.software/<slug>.html` vrati 200 (do 40 × 15 s) → `python3 tools/linkedin_post.py` samo za članke koji su dostupni; ostali se ne objavljuju, a run završava s greškom koja ih navodi | `contents: read`, `issues: write` | `LINKEDIN_ACCESS_TOKEN`, `LINKEDIN_ORG_ID`, `github.token` (kao `GITHUB_TOKEN`) |
| `blog-email.yml` („Blog e-mail”) | `pull_request` (`opened`, `reopened`) prema `master`, samo ako grana počinje s `blog/` | komentar na PR koji spominje vlasnika repozitorija i javlja da se članak objavljuje automatski; GitHub zbog spominjanja šalje e-mail | `pull-requests: write` | `github.token` (kao `GH_TOKEN`) |
| `site-check.yml` („Site check”) | ponedjeljkom u 05:17 UTC (`17 5 * * 1`); ručno | Python 3.12 → `python3 tools/site_check.py --report report.md` (`continue-on-error`) → otvara issue „Provjera stranice: nešto ne radi” sa spominjanjem vlasnika, dodaje komentar u već otvoreni ili ga zatvara kad sve ponovno radi | `contents: read`, `issues: write` | `github.token` (kao `GH_TOKEN`) |

Napomena: push napravljen s `GITHUB_TOKEN` ne pokreće druge workflowe, zato
`build.yml` sam traži novu objavu na GitHub Pages.

### 6.2 LinkedIn

Tok: PR `blog/<slug>` se spoji → `linkedin.yml` pronađe nove
`src/blog-*.html` → čeka da je stranica živa → `linkedin_post.py` objavi ili
otvori issue za ručnu objavu. Potrebne tajne: `LINKEDIN_ACCESS_TOKEN`
(scope `w_organization_social`) i `LINKEDIN_ORG_ID`. Slika u issueu vodi na
`images/og/<slug>-hr.jpg` u repozitoriju (`?raw=true`), što radi jer je
repozitorij javan.

### 6.3 Blog e-mail i pisanje članaka

`blog-email.yml` obavještava vlasnika da je novi članak pripremljen i da se
objavljuje automatski. Samo pisanje
članka (prema [blog-guide.md](blog-guide.md) i rasporedu iz `blog_day.py`)
ne radi nijedan workflow u repozitoriju; prema `docs/blog-schedule.md` i
docstringu `blog_day.py` to radi „tjedna rutina” izvan repozitorija koja
koristi `blog_day.py --next` za sljedeće pokretanje. Detalji te rutine iz
koda nisu vidljivi.

### 6.4 Tjedna provjera stranice

`site-check.yml` + `tools/site_check.py` ([4.8](#48-site_checkpy)). Rezultat
je issue na GitHubu (e-mail vlasniku kroz @spominjanje), ne neuspjeli build.

### 6.5 Cloudflare

Cloudflare je ispred GitHub Pages: HTTPS, sigurnosna zaglavlja (Transform
Rules) i predmemorija (slike i fontovi 1 mjesec, CSS i JS 1 dan, HTML se ne
sprema). Postavke se rade ručno u nadzornoj ploči; postupak je u
[cloudflare.md](cloudflare.md). `robots.txt` blokira AI i SEO crawlere, a
napominje da stvarnu zaštitu od scrapera daje Cloudflare.

### 6.6 Google Analytics

GA4 preko `gtag.js`, isključivo nakon privole (`consent.js`, [2.3](#23-privola-za-kolačiće-i-google-analytics)).
Nema Google Tag Managera ni drugih skripti za praćenje.

### 6.7 Ostali vanjski servisi

| Servis | Gdje | Svrha |
| --- | --- | --- |
| FormSubmit | `contact.js` | slanje upita e-mailom (prvi upit aktivira alias) |
| Cal.com | `booking.js` | rezervacija besplatnih konzultacija, po jedan događaj po jeziku |
| GeoJS | `i18n.js` | država iz IP adrese za izbor jezika (samo pri prvom posjetu hrvatskoj stranici) |
| Wikimedia Commons | `blog_photo.py` | slobodno licencirane fotografije za članke |

---

## 7. Konfiguracija

Stranica nema konfiguracijsku datoteku za okruženja; vrijednosti su
konstante u kodu. Ovdje su samo **nazivi**, nikad vrijednosti.

**GitHub Actions tajne** (Settings → Secrets and variables → Actions):

| Naziv | Koristi | Obavezno |
| --- | --- | --- |
| `LINKEDIN_ACCESS_TOKEN` | `linkedin.yml` → `linkedin_post.py` | ne; bez nje se otvara issue za ručnu objavu |
| `LINKEDIN_ORG_ID` | `linkedin.yml` → `linkedin_post.py` | ne; kao gore |

**Varijable okruženja koje čitaju alati:**

| Varijabla | Alat | Napomena |
| --- | --- | --- |
| `LINKEDIN_ACCESS_TOKEN`, `LINKEDIN_ORG_ID` | `linkedin_post.py` | iz tajni |
| `LINKEDIN_VERSION` | `linkedin_post.py` | opcionalno, nadjačava izračunatu verziju API-ja (`YYYYMM`); workflow je ne postavlja |
| `GITHUB_TOKEN` | `linkedin_post.py` (otvaranje issuea) | u workflowu `github.token` |
| `GITHUB_REPOSITORY`, `GITHUB_REPOSITORY_OWNER` | `linkedin_post.py` | postavlja GitHub Actions; za `GITHUB_REPOSITORY` postoji rezerva `riverDeer12/rdd` u URL-u slike |
| `GH_TOKEN` | `gh` CLI u `build.yml`, `blog-email.yml`, `site-check.yml` | `github.token` |

**Konstante u kodu** (mijenjaju se izmjenom datoteke):

| Konstanta | Datoteka | Značenje |
| --- | --- | --- |
| `SITE`, `LANGS`, `DEFAULT_LANG`, `X_DEFAULT`, `PRIORITY`, `SERVICES`, `AUTHOR` | `tools/build.py` | URL stranice, jezici, prioriteti sitemapa, stranice usluga za breadcrumb, autor bloga |
| `GA_ID` | `js/consent.js` | Google Analytics ID (javni podatak) |
| `ENDPOINT` | `js/contact.js` | FormSubmit alias |
| `CAL_LINKS`, `BRAND` | `js/booking.js` | Cal.com događaji i boja |
| `GEO_URL`, `COUNTRY_LANG`, `GEO_TIMEOUT` | `js/i18n.js` | servis za državu, mapa država → jezik |
| `PROJECTS`, `SCOPE`, `IDENTITY`, `EXTRAS`, `BUDGETS` | `js/estimate.js` | cijene i pretpostavke procjene |
| `FLOW`, `TEXT` | `js/guide.js` | tijek i tekstovi vodiča (sadrže cijene) |
| `BOT_WALLS`, `KNOWN` | `tools/site_check.py` | iznimke tjedne provjere |

**Ostalo:** `_config.yml` (Jekyll `exclude: src, tools, docs, tests`), `CNAME`,
`robots.txt`, `ads.txt`, `site.webmanifest`.

---

## 8. Build i deploy

Lokalno (preporučeno prije pusha):

```
python3 tools/build.py
python3 tools/check_links.py      # mora završiti s "0 problems"
```

Generirane datoteke se commitaju zajedno s izvorima, jer GitHub Pages
poslužuje repozitorij kakav jest.

Tok objave izmjene na stranici:

1. Izmjena u `src/` (ili `css/`, `js/`, `images/`) i commit izravno na `master`.
2. Ako je push dirnuo `src/**` ili `tools/**`, `build.yml` ponovno gradi
   stranice, provjerava poveznice i, ako ima razlike, commita ih i traži
   novu objavu na GitHub Pages.
3. GitHub Pages (Jekyll, s isključenim `src`, `tools`, `docs`) objavljuje
   sadržaj grane `master` na `rdd.software`.
4. Cloudflare HTML ne sprema u predmemoriju, pa je nova stranica odmah
   vidljiva; CSS i JS mogu biti stari do 1 dan ako se ne promijeni `?v=`
   u adresi.

Tok objave blog članka: grana `blog/<slug>` → PR (`blog-email.yml` obavijesti
vlasnika) → spajanje → `build.yml` i `linkedin.yml` na `master`. Koraci
pisanja: [blog-guide.md](blog-guide.md).

Promjene u `css/` i `js/` ne pokreću `build.yml` (nema potrebe za buildom);
objavljuju se izravno pushom. Pri promjeni CSS-a ili JS-a treba povećati
`?v=` u svim izvorima koji ga učitavaju (i u `404.html`), zbog predmemorije.

---

## 9. Testovi

Testovi se nalaze u mapi `tests/`. Ne trebaju dodatne pakete: Python dio koristi
`unittest`, a JavaScript dio ugrađeni `node:test` (Node 22). Pokretanje iz
korijena repozitorija:

```
python3 -m unittest discover -s tests
node --test tests/js/
```

| Datoteka | Što pokriva |
|---|---|
| `tests/support.py` | zajednički pomoćnici: privremena kopija repozitorija (`repo_copy()`), pokretanje alata samo izvan pravog repozitorija (`run_tool()`) |
| `tests/test_build_helpers.py` | `page_url`, `relative_url`, `feed_url`, `crumb_section`, nazivi i struktura breadcrumba, `project_data` |
| `tests/test_build_render.py` | pretvaranje izvorne stranice u četiri jezika (naslovi, opisi, canonical, hreflang, URL-ovi), popis bloga, „Pročitajte i“ |
| `tests/test_build_output.py` | `build.py` i `check_links.py` na privremenoj kopiji: linkovi, jedinstveni ID-ovi, JSON-LD, sitemap, RSS |
| `tests/test_sources.py` | sadržaj u `src/`: naslov i opis po jeziku, `data-lang` blokovi, prevedeni atributi, linkovi i sidra, ID-ovi koje skripte traže, polja kontakt obrasca |
| `tests/test_blog_day.py` | odabir dana za blog članak (`blog_day.py`) |
| `tests/test_linkedin_post.py` | tekst objave i zahtjevi prema LinkedInu i GitHubu, s lažnim `urlopen` (bez mreže) |
| `tests/test_new_page.py` | `new_page.py` u privremenoj mapi |
| `tests/test_site_check.py` | tjedna provjera stranice protiv lažnog weba |
| `tests/js/*.test.js` | `i18n.js`, `estimate.js`, `calc-demo.js`, `contact.js`, `theme.js`, `consent.js` i podaci vodiča iz `guide.js`, u `node:vm` s malim lažnim DOM-om (`harness.js`) |

Testovi ne mijenjaju repozitorij (sve što pišu ide u privremene mape) i ne
koriste mrežu. Workflow `build.yml` pokreće oba skupa testova prije builda, pa
neispravna promjena u `src/`, `tools/` ili `tests/` zaustavlja objavu.

Svjesno nisu pokriveni: `og_image.py` i `blog_photo.py` (Pillow, mreža),
ponašanje vodiča u pregledniku, `booking.js` (Cal.com), `main.js`, `plugins.js`
i `sticky-cta.js`.

---

## 10. Poznata ograničenja i nalazi

Nalazi su uočeni čitanjem koda i pisanjem testova. Riješeni su prekriženi; otvoreni čekaju odluku vlasnika.

| # | Što | Gdje | Zašto je važno | Prijedlog |
| --- | --- | --- | --- | --- |
| 1 | ~~`services.html` i `author.html` ne učitavaju `js/i18n.js` ni `js/theme.js`~~ | `src/services.html`, `src/author.html` | riješeno: obje skripte dodane u `<head>` | – |
| 2 | ~~Vodič za „Još ne znam” šalje vrstu projekta koje nema u `cf-type`~~ | `src/index.html` | riješeno: opcija „Još ne znam” dodana u `<select>` na sva četiri jezika | – |
| 3 | ~~Stranice projekata nemaju `consent.js` i `guide.js`~~ | `src/*-details.html` | riješeno: dodani `consent.js`, `guide.js`, njihov CSS i poveznica „Postavke kolačića” u podnožju | – |
| 4 | ~~Neusklađeno verzioniranje CSS/JS (`?v=`)~~ | `src/*.html`, `404.html` | riješeno: sve datoteke imaju `?v=`, iste verzije na svim stranicama i u `404.html` | – |
| 5 | ~~`new_page.py` ugrađuje zastarjele verzije CSS-a~~ | `tools/new_page.py` | riješeno: `stylesheet_href()` uzima najnoviju verziju iz `src/` | – |
| 6 | Cijene su prepisane na više mjesta | `js/guide.js`, `js/estimate.js`, `src/pricing.html`, `RDD_cjenik_price_list.csv` | ublaženo: testovi (`estimate.test.js`, `guide-data.test.js`, `test_sources.py`) padaju kad se cijene u vodiču, procjeni i cjeniku razilaze; CSV nije pokriven | pri promjeni cijena ažurirati i CSV |
| 7 | ~~Demo za čišćenje nema njemački~~ | `demo/cleaning/index.html` | riješeno: dodan DE (`?lang=de`), njemačke stranice vode na njega, nova snimka `images/demo/cleaning-de.webp` | – |
| 8 | ~~`.idea/` je u gitu~~ | – | riješeno: uklonjen iz gita (`git rm --cached`), ostaje u `.gitignore` | – |
| 9 | ~~Nova mapa `tests/` bit će javno objavljena~~ | `_config.yml` | riješeno: `tests` dodan u `exclude` | – |
| 10 | `ads.txt` s AdSense izdavačem, a na stranici nema AdSense koda | `ads.txt` | vjerojatno ostatak, ali ga briše samo vlasnik ako se AdSense stvarno ne koristi | čeka odluku |
| 11 | ~~`site.webmanifest` bez naziva i s bijelim bojama~~ | `site.webmanifest` | riješeno: `RDD Software` / `RDD`, boje `#141516` | – |
| 12 | Nekorištene datoteke | `images/signature_logo.png`; `images/blog/*.jpg` (6 datoteka) | na stranici se ne koriste, ali `signature_logo.png` vjerojatno koristi potpis e-maila s adrese rdd.software, a `.jpg` slike mogu biti povezane izvana | ostavljeno; ukloniti tek kad vlasnik potvrdi da se ne koriste |
| 13 | ~~Poveznica na politiku privatnosti u traci za kolačiće je relativna~~ | `js/consent.js` | riješeno: apsolutne poveznice po jeziku (`/privacy.html`, `/en/privacy.html`…) | – |
| 14 | ~~LinkedIn workflow objavljuje i ako članak nije dostupan~~ | `.github/workflows/linkedin.yml` | riješeno: objavljuju se samo dostupni članci, ostali se navode u grešci runa | – |
| 15 | ~~Ime trake za kolačiće nije prevedeno~~ | `js/consent.js` | riješeno: `aria-label` prema jeziku stranice, mijenja se i na `404.html` | – |
| 16 | ~~Promjena godine mijenja `lastmod` svih stranica~~ | `tools/build.py` | riješeno: godina u podnožju (`COPYRIGHT_YEAR`) ne računa se kao promjena sadržaja | – |
| 17 | ~~Pogrešan naslov odjeljka u kodu~~ | `tools/build.py` | riješeno: odjeljci „RSS feeds” i „sitemap” | – |
| 18 | ~~Ovisnost o Pillowu nije zapisana~~ | `tools/requirements.txt` | riješeno | – |
| 19 | Rutina koja piše blog članke nije u repozitoriju | zakazani zadatak u Claudeu (claude.ai), izvan repozitorija | radi prema [blog-guide.md](blog-guide.md) i danima iz [blog-schedule.md](blog-schedule.md) (`tools/blog_day.py`); promjene upute za pisanje rade se u `blog-guide.md` | dokumentirano |
| 20 | ~~Posjetitelj iz Hrvatske dobije engleski kad provjera zemlje ne uspije~~ | `js/i18n.js` | riješeno: prije engleskog provjerava se jezik preglednika | – |
| 21 | ~~Talijanski iznosi bez točke za tisućice („1000 €”)~~ | `js/estimate.js`, `js/calc-demo.js`, `demo/cleaning/index.html` | riješeno: `useGrouping: 'always'` | – |
| 22 | ~~Mrvica puta: spajanje riječi samo za `[a-zäöüß]`, oznake unutar riječi postaju razmak~~ | `tools/build.py` (`breadcrumbs`) | riješeno: dodana hrvatska i talijanska slova, samo `<br>` postaje razmak | – |
| 23 | ~~`linkedin_post.py` traži sažetak i izvan hrvatskog popisa~~ | `tools/linkedin_post.py` (`article`) | riješeno: traži samo u hrvatskom bloku | – |
| 24 | ~~Alati ne zatvaraju datoteke (`open().read()`)~~ | `tools/*.py` | riješeno: `with open(...)` | – |
| 25 | ~~Izjava o privatnosti ne spominje privremeni `rdd-estimate`~~ | `src/privacy.html` (2.6) | riješeno: dodan odlomak na sva četiri jezika | – |
