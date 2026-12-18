# RDD Software blog: how articles are written

One article a week, on a day picked by `tools/blog_day.py`. Each article is
prepared on its own branch, opened as a pull request and merged right away
once the checks pass (Milan's standing permission of 18 December 2026); he
reads it on the live site and asks for changes if needed. This file is the brief for whoever writes the next one,
person or Claude.

## Steps

1. Take the first topic under **Topics** that is not ticked. Before writing,
   read the titles and lead paragraphs of every published article (the
   blog-*.html files in src/) and make sure the new one answers a different
   question. If it would repeat one of them, skip it and take the next topic.
   See **No repeats, always tied to a service** below.
2. Pick a short English slug starting with `blog-`, e.g. `blog-website-maintenance`.
3. Find one free photo that fits the topic, for the middle of the article:
   `python3 tools/blog_photo.py search "Unsplash <english words>"` lists
   freely licensed photos on Wikimedia Commons (prefer the CC0 Unsplash ones),
   then `python3 tools/blog_photo.py get "File:<title>.jpg" <slug>` saves it as
   images/blog/<slug>.webp and prints its author, licence and page. Choose a
   photo that shows the subject plainly (a desk, a laptop, servers, a phone),
   not a person posing for the camera, and not one already used on the blog.
   If Commons does not answer after a few tries, write the article without
   the photo and say so in the pull request description.
4. Write two draft files in a scratch directory outside the repository:
   `<slug>.meta.json` and `<slug>.main.html` (formats below).
5. Create the page, list it on the blog and draw its share images
   (images/og/<slug>-hr|en|it|de.jpg for LinkedIn and link previews, and the same
   as .webp, shown under the article's title and in the blog list):
   `python3 tools/new_page.py <slug> --parts <dir> --blog`
   Commit the images too. When the pull request is merged, the LinkedIn
   workflow shares the article on the company page by itself.
6. Link to the new article from one or two related published articles or
   service pages (their "Pročitajte i / Read next / Leggi anche / Weiterlesen"
   list, all four languages), if it fits naturally.
7. Tick the topic below and add the slug next to it.
8. `python3 tools/build.py` and `python3 tools/check_links.py` (must report 0 problems).
9. Read the Croatian text once more as a client would. Fix anything that
   sounds translated, salesy or invented.
10. Commit on a branch `blog/<slug>`, push it and open a pull request into
   `master` titled `Blog: <Croatian title>`, with the Croatian lead paragraph
   and the list of languages in the description. Never push to `master`.
11. Wait until the checks on the pull request pass, then merge it
   (`gh api -X PUT repos/riverDeer12/rdd/pulls/<n>/merge -f merge_method=merge`
   or the Merge button). After the merge, wait for "Build pages" and
   "pages build and deployment" to succeed and open the article on
   rdd.software in all four languages. If the merge is refused, leave the pull
   request open and say so.

## Facts you may use

Use only these. Never invent clients, results, statistics, market figures,
competitor prices, testimonials, awards, certifications or technologies.

- RDD Software is R.D.D., obrt za računalno programiranje, owned by Milan
  Trbojević, Rijeka, Croatia. A team building websites, online shops, web and
  mobile apps and custom software since 2021, for clients across Europe;
  meetings are online; languages hr, en, it, de.
- Not registered for VAT, so all prices are final.
- Prices ("from" = starting price, final price depends on scope):
  presentation website from 1.000 € (2 to 4 weeks), online shop from 2.000 €
  (4 to 8 weeks), custom web application from 3.500 € (2 to 4 months), mobile
  app iOS/Android from 5.000 € (2 to 4 months), UX/UI design and prototype from
  700 €, process analysis and digitalisation plan from 600 €, logo from 300 €,
  visual identity package from 800 €, programming 45 € per hour, system
  integration and automation 45 € per hour, IT consulting 50 € per hour,
  website maintenance from 50 € per month, app maintenance from 150 € per
  month, technical support call-out 40 € per hour.
  Timelines start once materials and the advance payment arrive.
- Terms: 50 % advance and the rest on delivery unless the offer says
  otherwise; bugs reported within 3 months of handover are fixed free; after
  payment all rights to code and design pass to the client; domain and
  hosting are registered in the client's name; every project, maintenance
  included, can be cancelled with 3 months' notice unless the offer says
  otherwise. Maintenance packages (maintenance.html): website from 50 € a
  month with up to 3 small changes a month of up to 1 working hour each,
  app from 150 € a month. Free 30-minute consultation (index.html#booking),
  enquiry form (index.html#contact), all services (services.html), maintenance packages (maintenance.html), price list (pricing.html), terms (terms.html).
- Projects (describe them only like this):
  Topple, sliding puzzle game with gravity for iPhone and iPad (App Store),
  Android (Google Play) and the browser: 120 levels, daily puzzle, endless mode, leaderboards and Game
  Center (topple-details.html);
  Pulseboard, private web dashboard that collects Facebook, Instagram, TikTok
  and YouTube analytics for several profiles in one place, refreshed automatically
  with read-only access (pulseboard-details.html);
  Paapica, public collection of healthy home recipes with search by
  ingredients, serving scaling, nutrition per serving and an admin side that
  imports recipes from Excel, photos or video links (paapica-details.html);
  Rimap, regional digital innovation platform connecting academia, businesses
  and public institutions in Primorje-Gorski Kotar County (rimap-details.html);
  YUFE, innovation platform for cross-border collaboration between academia
  and the economy across Europe (yufe-details.html);
  Apex Performance Fit, web app with iOS and Android apps connecting personal trainers and
  athletes: scheduling, session credits, progress tracking
  (apex-performance-details.html);
  ReViv Plus, online shop for a dietary supplement with card payments and
  Box Now parcel locker delivery (reviv-plus-details.html);
  Petro&Bulk Solutions, website for petroleum and biofuel trading
  (petro-bulk-details.html);
  Snow Festival Sljeme, event website with programme and tickets
  (snow-festival-details.html).
- Service pages: web-development.html, mobile-apps.html, custom-software.html.

## No repeats, always tied to a service

Every article exists to bring a reader closer to one of RDD's services, so:

- Each topic below names the service page it leads to. The article must link
  to that page in the body (where the reader naturally needs it, not only at
  the end) and to pricing.html or the price estimate (pricing.html#estimate)
  when prices come up. Where it fits, mention a real project from the list
  above as an example and link to it.
- One question per article. Do not repeat what a published article already
  explains (prices, choosing between website and app, preparing a brief, and
  each topic you tick from now on); link to that article instead.
- Do not reuse a published title, slug, lead paragraph or the same outline.
  A topic about something RDD does not offer (e.g. general marketing, social
  media management, hardware) is out of scope.
- When the list runs out, add 10 new topics in the same format, each tied
  to a service on the price list, check them against the published list, and
  continue.

## Writing rules

- Croatian first, then English, Italian and German. Each language must read
  as if written in it, not translated word for word.
- Practical and honest, not salesy. Short paragraphs, concrete examples.
  Address the reader as "vi" / "you" / "tu" (Italian is informal on this
  site) / "Sie".
- No dashes as punctuation (no —, no – between words, no &mdash;): use a
  comma, a colon or a new sentence. Number ranges like 2&ndash;4 are fine.
- Prices: hr `od 1.000&nbsp;€`, en `from €1,000`, it `da 1.000&nbsp;€`,
  de `ab 1.000&nbsp;€`. `&nbsp;` before € and %, `&amp;` for &.
- Croatian body about 900 to 1,300 words; other languages similar.
- Link naturally to at least one service page and to pricing.html or another
  article. End with a short invitation to the free consultation.
- Title (meta) up to about 65 characters ending in ` - RDD Software`;
  description up to 160 characters.

## meta.json

```json
{
  "title":       {"hr": "… - RDD Software", "en": "…", "it": "…", "de": "…"},
  "description": {"hr": "…", "en": "…", "it": "…", "de": "…"},
  "headline":    {"hr": "<h1 text>", "en": "…", "it": "…", "de": "…"},
  "excerpt":     {"hr": "<one or two sentences for the blog list>", "en": "…", "it": "…", "de": "…"},
  "date": "YYYY-MM-DD",
  "nav": "blog",
  "og_type": "article",
  "jsonld": {
    "hr": {"@context": "https://schema.org", "@type": "BlogPosting",
           "headline": "…", "description": "…", "inLanguage": "hr",
           "datePublished": "YYYY-MM-DD", "dateModified": "YYYY-MM-DD",
           "author": {"@type": "Person", "name": "Milan Trbojević"},
           "publisher": {"@type": "Organization", "name": "RDD Software",
                         "logo": {"@type": "ImageObject", "url": "https://rdd.software/android-chrome-512x512.png"}},
           "image": "https://rdd.software/images/about-photo.jpg",
           "mainEntityOfPage": "https://rdd.software/<slug>.html"},
    "en": {"…": "same, inLanguage en, https://rdd.software/en/<slug>.html"},
    "it": {"…": "same, inLanguage it, https://rdd.software/it/<slug>.html"},
    "de": {"…": "same, inLanguage de, https://rdd.software/de/<slug>.html"}
  }
}
```

## main.html

Copy the structure of an existing article exactly, for example the
`<main>` content of `src/blog-website-cost.html` without its
`<section class="project-cta">` (new_page.py adds the call to action):

- intro section: pretitle `Blog`, one `<h1 class="article-title" data-lang="xx">`
  per language, one `<p class="article-meta" data-lang="xx">` per language with
  `<time datetime="YYYY-MM-DD">` (hr `19. listopada 2026.`, en `19 October 2026`,
  it `19 ottobre 2026`, de `19. Oktober 2026`), `Milan Trbojević` and the
  reading time (`N min čitanja`, `N min read`, `N min di lettura`, `N Min. Lesezeit`).
  Do not add a breadcrumb: tools/build.py puts Početna › Blog › title above the
  pretitle, and its structured data in the head, by itself;
- article section: one `<article class="article page-body" data-lang="xx">` per
  language with `<p class="page-lead">`, `<h2>`, `<p>`, lists, optionally one
  `table.price-table` and one `div.article-tip`, and the photo from step 3 in
  front of an `<h2>` near the middle (alt text describes the photo in that
  language; the caption names the author, links the Commons page and gives the
  licence; an unknown author is "nepoznati autor / unknown author / autore
  sconosciuto / unbekannter Autor"):
  `<figure class="article-figure"><img src="images/blog/<slug>.webp" width="1200" height="…" loading="lazy" decoding="async" alt="…"><figcaption>Fotografija | Photo | Foto | Foto: <a href="<commons page>" rel="noopener">Author</a>, Unsplash (CC0)</figcaption></figure>`,
  then `<p class="article-author">`
  and the "read next" list (`<h2>Pročitajte i</h2><ul class="page-related">…`;
  tools/build.py later puts the newest article at its top by itself, and links
  the author's name to author.html, which lists every article);
- the file ends with the closing lines
  `                </div>\n            </div>\n\n        </section> <!-- end s-page -->`.

## Topics

Published:
- [x] Koliko košta izrada web stranice u 2026.? (blog-website-cost)
- [x] Web stranica, web trgovina ili web aplikacija: što vam zapravo treba? (blog-website-or-web-app)
- [x] Kako pripremiti upit za izradu softvera i dobiti točnu ponudu (blog-project-brief)
- [x] Održavanje web stranice: što uključuje i kada se isplati (blog-website-maintenance)
- [x] Domena i hosting: kako ih odabrati i zašto moraju biti na vaše ime (blog-domain-hosting)
- [x] GDPR i kolačići: što web stranica male tvrtke mora imati (blog-gdpr-cookies)
- [x] Web trgovina za mali biznis: plaćanje, dostava i pravila prije prve prodaje (blog-online-shop-launch)
- [x] eRačun od 2027.: što obrtnici i male tvrtke izvan sustava PDV-a moraju pripremiti (blog-e-invoice-2027) → custom-software.html
- [x] Zašto krenuti s manjom prvom verzijom aplikacije (MVP) (blog-mvp-first-version)
- [x] Mobilna aplikacija ili web stranica prilagođena mobitelima? (blog-mobile-app-or-website)
- [x] Kako pripremiti tekstove i fotografije za novu web stranicu (blog-website-content)
- [x] Lokalni SEO: kako da vas pronađu kupci iz vašeg grada (blog-local-seo)
- [x] Automatizacija ponavljajućih poslova u malom poduzeću (blog-small-business-automation) → custom-software.html
- [x] Brzina web stranice: zašto je važna i kako je provjeriti (blog-website-speed) → web-development.html, maintenance.html

Next, in this order (→ service page the article leads to):
- [ ] Višejezična web stranica: kada se isplati i kako je napraviti dobro → web-development.html
- [ ] Digitalizacija malog poduzeća: od Excel tablica do vlastite aplikacije → custom-software.html (analiza procesa od 600 €)
- [ ] Softver po mjeri ili gotovo rješenje: kako odlučiti → custom-software.html
- [ ] UX/UI dizajn i klikabilni prototip: zašto štede novac → mobile-apps.html i custom-software.html (UX/UI od 700 €)
- [ ] Logo i vizualni identitet: što dobivate i zašto prije web stranice → pricing.html#branding (logo od 300 €, identitet od 800 €)
- [ ] Od upita do objave: kako izgleda suradnja s malim timom → index.html#booking (besplatne konzultacije)
- [ ] Tko je vlasnik koda i dizajna: na što pripaziti u ugovoru → terms.html i custom-software.html
- [ ] Online rezervacije i kalendar na web stranici → web-development.html, primjer Apex Performance Fit
- [ ] Kako mjeriti uspjeh web stranice: Analytics i Search Console → web-development.html
- [ ] Sigurnost web stranice: osnovne mjere koje svaka stranica treba → web-development.html (održavanje)
- [ ] Održavanje aplikacije nakon objave: ažuriranja, nove verzije iOS-a i Androida → mobile-apps.html (od 150 €/mj.)
- [ ] Povezivanje sustava: kad web trgovina, knjigovodstvo i CRM razgovaraju → custom-software.html
