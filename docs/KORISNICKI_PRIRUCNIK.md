# Korisnički priručnik: rdd.software

Ovaj priručnik opisuje što se na web stranici RDD Softwarea može napraviti i kako.
Namijenjen je dvjema skupinama:

- **posjetiteljima** (potencijalnim klijentima) koji traže informacije, cijene ili žele poslati upit,
- **vlasniku stranice** koji odobrava nove članke na blogu i prati radi li stranica.

Tehnički detalji (kako je stranica izgrađena, kako se mijenja kod) nisu dio ovog priručnika.

## Sadržaj

1. [O stranici](#o-stranici)
2. [Početak: jezik i tema](#početak-jezik-i-tema)
3. [Za posjetitelje](#za-posjetitelje)
4. [Za vlasnika stranice](#za-vlasnika-stranice)
5. [Česta pitanja i rješavanje problema](#česta-pitanja-i-rješavanje-problema)

---

## O stranici

**rdd.software** je web stranica tvrtke RDD Software (R.D.D., obrt za računalno programiranje),
malog tima iz Rijeke koji od 2021. izrađuje web stranice, web trgovine, web i mobilne
aplikacije i softver po mjeri.

- Adresa: Mihovilići 2b, 51000 Rijeka
- E-mail: info@rdd.software
- LinkedIn: poveznica **LinkedIn** u podnožju svake stranice

Stranica postoji na četiri jezika: hrvatskom, engleskom, talijanskom i njemačkom.
Hrvatska verzija je na osnovnoj adresi (npr. `rdd.software/pricing.html`), a ostale imaju
oznaku jezika u adresi (`rdd.software/en/…`, `rdd.software/it/…`, `rdd.software/de/…`).

Na stranici se ne otvara korisnički račun i nema prijave. Sve što posjetitelj radi
(izračun cijene, vodič, obrazac) dostupno je odmah, bez registracije.

---

## Početak: jezik i tema

### Kako se bira jezik

**Čemu služi:** da stranicu čitate na svom jeziku.

**Kako stranica sama bira jezik.** Kad prvi put otvorite hrvatsku adresu (bez `/en/`, `/it/`, `/de/`):

1. Stranica pita besplatni servis GeoJS iz koje ste države (iz IP adrese određuje samo državu).
2. Prema državi otvara odgovarajući jezik:
   - Hrvatska, Bosna i Hercegovina: hrvatski,
   - Italija, San Marino, Vatikan: talijanski,
   - Njemačka, Austrija, Švicarska, Lihtenštajn: njemački,
   - sve ostale države: engleski.
3. Taj se rezultat pamti u vašem pregledniku, pa se upit ne šalje ponovno.

Ako otvorite adresu s `/en/`, `/it/` ili `/de/`, stranica vas nikamo ne preusmjerava:
prikazuje se jezik iz adrese.

**Kako ručno promijeniti jezik:**

1. Na računalu: u gornjem izborniku kliknite oznaku jezika **HR**, **EN**, **IT** ili **DE**.
2. Na mobitelu: u gornjoj traci dodirnite oznaku trenutnog jezika (npr. **HR** sa strelicom),
   a zatim odaberite **Hrvatski**, **English**, **Italiano** ili **Deutsch**.
3. Otvara se ista stranica na odabranom jeziku.

> Slika: gornji izbornik na računalu s oznakama HR / EN / IT / DE i padajući izbornik jezika na mobitelu.

**Napomene:**

- Ručni odabir pamti se u pregledniku i ima prednost pred automatskim. Ako ste jednom
  odabrali npr. engleski, hrvatske poveznice otvarat će vam se na engleskom dok ponovno
  ne kliknete **HR**.
- Ako se država ne može odrediti (npr. blokator oglasa zaustavi upit ili servis ne odgovori
  unutar 1,5 sekunde), stranica se otvara na jeziku vašeg preglednika ako ga ima (hrvatski,
  engleski, talijanski ili njemački), inače na engleskom, i pri sljedećem posjetu pokušava ponovno.
- Pri prvom posjetu stranica može na trenutak ostati prazna dok se jezik ne odredi.
- Demo stranice (vidi niže) imaju vlastiti izbor jezika.

### Tamna i svijetla tema

**Čemu služi:** stranicu možete gledati na tamnoj ili svijetloj pozadini.

**Gdje je:** gumb sa suncem ili mjesecom u gornjem izborniku (opis gumba: **Tamna ili svijetla tema**).

1. Kliknite gumb.
2. Tema se odmah mijenja i pamti za sljedeće posjete.

**Napomene:**

- Dok sami ne odaberete temu, stranica prati postavku vašeg uređaja (svijetli ili tamni način).
  Ako uređaj ne javlja postavku, prikazuje se tamna tema.
- Kalendar za rezervaciju konzultacija također prati odabranu temu.

### Što stranica sprema u vašem pregledniku

U lokalnu pohranu preglednika spremaju se samo postavke: odabrani jezik, automatski određeni
jezik, tema i odluka o kolačićima. Dok prelazite s izračuna cijene ili vodiča na kontakt obrazac,
vaš odabir privremeno se čuva u pregledniku i briše čim se upiše u obrazac. Ništa od toga se ne
šalje tvrtki. Sve možete obrisati brisanjem podataka stranice u postavkama preglednika.

---

## Za posjetitelje

### Navigacija

**Gornji izbornik** (na mobitelu iza ikone s tri crtice): **O nama**, **Projekti**, **Cjenik**,
**Blog**, **Kontakt**, izbor jezika i gumb za temu. Klik na **RDD.** vodi na početnu stranicu.

**Podnožje** svake glavne stranice ima tri skupine poveznica:

- **Usluge:** **Sve usluge**, **Izrada web stranica**, **Mobilne aplikacije**, **Softver po mjeri**, **Održavanje**, **Cjenik**
- **Tvrtka:** **O nama**, **Projekti**, **Demo primjeri**, **Kako radimo**, **Blog**, **Kontakt**
- **Pratite nas:** **LinkedIn** i adresa e-pošte

Ispod su **Izjava o privatnosti**, **Opći uvjeti poslovanja**, **Postavke kolačića** i podaci o obrtu.
Na podstranicama se iznad naslova prikazuje putanja (npr. **Početna** › **Blog** › naslov članka).

Na mobitelu se na stranicama usluga, cjeniku i blogu, nakon malo pomicanja prema dolje, na dnu
ekrana pojavljuje gumb **Pošaljite upit**. Vodi na kontakt obrazac, a skriva se blizu podnožja
i dok je otvorena obavijest o kolačićima.

### Početna stranica

Početna stranica ima redom: uvod s gumbima **Zatražite ponudu** i **Pogledajte projekte**,
odjeljak **O nama** s pregledom usluga i cijena „od”, **Kako radimo** (četiri koraka:
Upoznavanje, Ponuda, Razvoj, Objava i podrška), **Nedavni projekti**, **Česta pitanja**
i na kraju kontakt obrazac i rezervaciju konzultacija.

**Projekti:** klik na projekt otvara stranicu s opisom (izazov, rješenje, tehnologije,
galerija slika i ključne značajke). Slike u galeriji listate strelicama **‹** i **›** ili
povlačenjem prstom, a klik na sliku otvara je preko cijelog zaslona (zatvara se s **×**).
Poveznica **Pogledaj projekt** vodi na stvarnu stranicu ili aplikaciju klijenta.

### Usluge i cjenik

**Čemu služi:** pregled usluga i početnih cijena.

**Gdje je:** **Sve usluge** u podnožju i **Cjenik** u gornjem izborniku. Svaka glavna usluga
ima svoju stranicu (**Izrada web stranica**, **Mobilne aplikacije**, **Softver po mjeri**,
**Održavanje**). Postoje i stranice za posebne djelatnosti: web stranice za apartmane, restorane,
frizerske i kozmetičke salone, izlete i najam, tvrtke za čišćenje te izrada web stranica
u Rijeci. Sve su navedene na stranici **Sve usluge**, u odjeljku **Za vašu djelatnost**.

Stranica **Kako radimo** (u podnožju, na početnoj ispod koraka suradnje i na stranici
**Sve usluge**) opisuje šest koraka suradnje, okvirne rokove i način plaćanja.

Na stranici **Cjenik**:

1. Pročitajte napomenu na vrhu: cijene su u eurima i konačne (obrt nije u sustavu PDV-a);
   cijene označene s „od” su početne, a konačna se dogovara ponudom.
2. Ispod okvirnog izračuna su tablice po skupinama: razvoj softvera po mjeri, web stranice
   i web trgovine, digitalna transformacija, konzultacije, tehnička podrška, brending,
   dizajn proizvoda. Stupac **Sidrena cijena** pokazuje cijenu koja je vrijedila na navedeni datum.
3. Cijeli cjenik možete preuzeti kao tablicu klikom na **Preuzmi cjenik (.csv)**.

Stranica **Održavanje** u tablici uspoređuje paket za web stranicu (od 50 € mjesečno) i za
aplikaciju (od 150 € mjesečno) te navodi što nije uključeno i kako se održavanje otkazuje.

### Okvirni izračun cijene

**Čemu služi:** u nekoliko klikova vidite okvirnu cijenu i rok za svoj projekt.

**Gdje je:** na stranici **Cjenik**, odjeljak **Okvirni izračun** (odmah ispod uvoda).

1. Pod **1. Što trebate?** odaberite: **Web stranica**, **Web trgovina**, **Web aplikacija**
   ili **Mobilna aplikacija**.
2. Pod **2. Koliki je projekt?** odaberite **Manji**, **Srednji** ili **Veći**.
3. Pod **3. Logo i vizualni identitet** odaberite **Već ih imam**, **Samo logotip** ili
   **Cijeli vizualni identitet**.
4. Pod **4. Dodatno** po želji označite **UX/UI dizajn i klikabilni prototip**,
   **Analiza procesa i plan digitalizacije** i/ili **Održavanje nakon objave**.
5. Desno (na mobitelu ispod) odmah se mijenja **Okvirna cijena**, s okvirnim rokom i, ako ste
   označili održavanje, mjesečnim iznosom održavanja.
6. Ako želite ponudu, kliknite **Zatražite ponudu** (vidi [Kako izračun popunjava obrazac](#kako-izračun-ili-vodič-popunjavaju-obrazac)).

> Slika: odjeljak Okvirni izračun s odabranim opcijama i prikazanom okvirnom cijenom.

**Napomene:** izračun je okviran i služi za orijentaciju. Točnu cijenu i rok daje besplatna
pisana ponuda. Za srednje i veće projekte uz rok piše „ili više”.

### Demo kalkulatora cijene

**Čemu služi:** pokazuje kakav kalkulator RDD Software može ugraditi u stranicu uslužne
tvrtke. Primjer je tvrtka za čišćenje, a **cijene u primjeru su izmišljene**.

**Gdje je:** stranica **Kalkulator cijene** (poveznica među projektima na početnoj stranici,
na stranici **Demo primjeri** i u vodiču **Pomoć**).

1. Upišite **Površina prostora (m²)** ili pomaknite klizač (10 do 500 m²).
2. Odaberite **Vrsta čišćenja**: **Redovno čišćenje**, **Generalno čišćenje** ili **Čišćenje nakon radova**.
3. Po želji označite **Pranje prozora**.
4. Pod **Okvirna cijena** odmah se prikazuje raspon i cijena po m². Za male površine
   primjenjuje se minimalni iznos od 50 €, o čemu piše ispod cijene.
5. Ako želite ovakav kalkulator na svojoj stranici, kliknite **Želim kalkulator**. Otvara se
   kontakt obrazac s već upisanim opisom primjera.

### Vodič „Pomoć”

**Čemu služi:** brzo vas usmjerava na pravu stranicu ili do kontakt obrasca. To nije chat
s osobom: ne tipkate, nego birate ponuđene odgovore.

**Gdje je:** gumb **Pomoć** u donjem desnom kutu glavnih stranica (početna, usluge, cjenik,
blog, demo primjeri, pravne stranice).

1. Kliknite **Pomoć**. Otvara se prozor **Kako vam možemo pomoći?**
2. Odaberite jedan od odgovora, npr. **Treba mi web stranica**, **Treba mi web trgovina**,
   **Treba mi aplikacija ili softver**, **Već imam web stranicu**, **Koliko košta?**,
   **Želim razgovarati s vama** ili **Nešto drugo**.
3. Vodič odgovara kratkim objašnjenjem (s cijenama „od” i rokovima) i poveznicama na
   stranice s više detalja. Za neke odgovore nudi i sljedeće pitanje.
4. Ako niste našli što tražite, kliknite **Nisam pronašao/la što tražim**, a zatim
   **Otvori kontakt obrazac**. U poruku je već upisano što ste birali.
5. **← Na početak** vraća na prvo pitanje. Prozor zatvarate s **×**, tipkom Esc ili ponovnim
   klikom na **Pomoć**.

> Slika: otvoren prozor vodiča s porukom „Bok! 👋 Odaberite što vas zanima.” i ponuđenim odgovorima.

**Napomene:** vodič ništa ne šalje tvrtki. Ako ste prihvatili kolačiće, u Google Analytics se
bilježi samo koje ste odgovore kliknuli.

### Kontakt obrazac

**Čemu služi:** slanje upita ili pitanja izravno na e-mail tvrtke.

**Gdje je:** na dnu početne stranice, odjeljak **Javite nam se** (poveznica **Kontakt** u
izborniku i svi gumbi **Pošaljite upit** / **Zatražite ponudu** vode ovamo).

1. Upišite **Ime i prezime** i **E-mail** (obavezno).
2. Po želji upišite **Tvrtka (neobavezno)**.
3. Po želji odaberite **Vrsta projekta** (npr. **Web stranica**, **Web trgovina**,
   **Web aplikacija**, **Mobilna aplikacija**, **Softver po mjeri**,
   **Održavanje i podrška**, **Još ne znam**, **Nešto drugo**).
4. Po želji odaberite **Okvirni budžet**: **Još ne znam**, **Do 1.000 €**,
   **1.000 – 3.000 €**, **3.000 – 10.000 €** ili **Više od 10.000 €**.
5. U **Poruka** ukratko opišite projekt ili pitanje (obavezno).
6. Po želji odaberite **Kako ste nas našli? (neobavezno)**.
7. Kliknite **Pošalji upit**. Dok se šalje, na gumbu piše **Šaljem…**

> Slika: ispunjen kontakt obrazac i poruka o uspješnom slanju ispod gumba.

**Što se događa nakon slanja:**

- Ako je sve u redu, ispod gumba piše: *Hvala! Upit je poslan, javit ćemo vam se što prije.*
  Obrazac se isprazni.
- Upit stiže na adresu tvrtke putem servisa FormSubmit, a vi na upisanu adresu dobivate
  automatsku potvrdu primitka na jeziku stranice.
- Ako nešto nedostaje: *Ispunite ime, ispravnu e-mail adresu i poruku.*
- Ako slanje ne uspije zbog tehničke greške, prikazuje se poruka s prijedlogom da pokušate
  ponovno ili pišete na info@rdd.software. Upisani tekst ostaje u obrascu.

Desno od obrasca, pod **Što slijedi nakon upita**, opisano je što slijedi: odgovor, besplatne
konzultacije od 30 minuta i prijedlog rješenja s procjenom opsega i cijene.

#### Kako izračun ili vodič popunjavaju obrazac

Kad kliknete **Zatražite ponudu** u okvirnom izračunu, **Želim kalkulator** u demo
kalkulatoru ili **Otvori kontakt obrazac** u vodiču:

1. Otvara se početna stranica na kontakt obrascu.
2. **Vrsta projekta** već je odabrana (prema odabranoj vrsti projekta).
3. Kod okvirnog izračuna odabran je i **Okvirni budžet** (prema sredini izračunatog raspona);
   kod demo kalkulatora budžet je **1.000 – 3.000 €**.
4. **Poruka** počinje sažetkom, npr. *Okvirni izračun s cjenika: Web stranica, Manji (1.000 € – 1.300 €).*
5. Dopišite detalje, upišite ime i e-mail i kliknite **Pošalji upit**.

Sažetak se upisuje samo ako je polje **Poruka** prazno, i samo jednom (nakon osvježavanja
stranice više se ne upisuje). Sve upisano možete slobodno promijeniti prije slanja.

### Rezervacija besplatnih konzultacija

**Čemu služi:** odabir termina za besplatni online razgovor od 30 minuta.

**Gdje je:** na početnoj stranici ispod kontakt obrasca, odjeljak **Radije razgovor?**
Gumbi **Rezervirajte konzultacije** na drugim stranicama vode ovamo.

1. Kliknite **Prikaži slobodne termine**.
2. Učitava se kalendar servisa Cal.com s prikazom po mjesecima. Prikazuju se samo slobodni termini.
3. Odaberite dan i termin, upišite podatke i potvrdite rezervaciju u kalendaru.
4. Potvrdu dobivate od Cal.coma, a termin se upisuje u kalendar tvrtke.

> Slika: otvoren kalendar s mjesečnim prikazom i slobodnim terminima.

**Napomene:**

- Kalendar se učitava tek kad kliknete gumb; prije toga se ništa ne preuzima s Cal.coma.
- Ako ste u kontakt obrascu već upisali ime i e-mail, kalendar ih preuzima.
- Kalendar je na jeziku stranice (za svaki jezik postoji zaseban događaj) i prati tamnu
  ili svijetlu temu.

### Obavijest o kolačićima i „Postavke kolačića”

**Čemu služi:** odlučujete smije li stranica koristiti Google Analytics (brojanje posjeta).

**Gdje je:** traka na dnu ekrana pri prvom posjetu; kasnije poveznica **Postavke kolačića**
u podnožju.

1. Pri prvom posjetu pojavljuje se traka s tekstom *Koristimo kolačiće Google Analyticsa…*
   i poveznicom **Izjava o privatnosti**.
2. Kliknite **Prihvati** ili **Odbij**. Traka nestaje, a odluka se pamti.
3. Za promjenu odluke kliknite **Postavke kolačića** u podnožju; traka se ponovno prikazuje.

**Napomene:**

- Google Analytics učitava se samo nakon **Prihvati**. Nakon **Odbij** ne učitava se, a
  postojeći kolačići Google Analyticsa brišu se.
- Kontakt obrazac, kalendar i ostale funkcije rade jednako bez obzira na odluku.
- Na stranicama s opisom pojedinačnih projekata nema ni trake ni analitike.

### Blog i RSS

**Čemu služi:** praktični članci o izradi web stranica, trgovina i aplikacija (cijene,
održavanje, domena i hosting, GDPR, lokalni SEO i sl.).

**Gdje je:** **Blog** u gornjem izborniku.

1. Na stranici **Blog** članci su poredani od najnovijeg. Uz svaki je datum i autor.
2. Kliknite naslov ili **Pročitajte članak →**.
3. Na kraju članka su prijedlozi pod **Pročitajte i**.
4. Klik na ime autora otvara stranicu autora s popisom svih članaka.

**RSS:** za praćenje novih članaka u čitaču vijesti upišite adresu `https://rdd.software/feed.xml`
(hrvatski), odnosno `…/en/feed.xml`, `…/it/feed.xml` ili `…/de/feed.xml`. Na stranici nema
vidljivog gumba za RSS; mnogi čitači adresu pronađu sami kad im date adresu bloga.

### Demo stranice

**Čemu služi:** isprobavanje gotovih primjera stranica za izmišljene tvrtke prije narudžbe.

**Gdje je:** **Demo primjeri** u podnožju.

- **Apartman Lumen:** stranica apartmana s kalendarom dostupnosti i izračunom cijene po
  sezoni i broju gostiju. Jezici: hrvatski, njemački, talijanski, engleski.
- **Sjaj Plus:** stranica tvrtke za čišćenje s cijenama po m² i kalkulatorom koji upis
  prenosi u kontakt obrazac. Jezici: hrvatski, engleski, talijanski, njemački.
- **Kalkulator cijene:** vidi [Demo kalkulatora cijene](#demo-kalkulatora-cijene).

1. Kliknite **Otvori demo** uz željeni primjer.
2. Isprobajte kalendar, kalkulator i obrasce.
3. Žuta traka na vrhu podsjeća da je riječ o demo stranici; poveznica **Želim ovakvu stranicu →**
   vodi na stranicu RDD Softwarea o toj vrsti web stranica.

**Napomene:** tvrtke, cijene i kontakti su izmišljeni. **Obrasci na demo stranicama ništa ne
šalju**, a gumbi za poziv i WhatsApp samo prikazuju poruku da je riječ o demo stranici.
Za stvarni upit koristite kontakt obrazac na rdd.software.

### Stranica 404 (stranica ne postoji)

Ako otvorite pogrešnu ili zastarjelu adresu, prikazuje se stranica **404** s porukom
**Ova stranica ne postoji.** i poveznicama **Početna stranica**, **Projekti** i **Kontakt**.
Jezik ove stranice mijenja se na licu mjesta klikom na **HR**, **EN**, **IT** ili **DE**.

---

## Za vlasnika stranice

Ovaj dio opisuje svakodnevne, netehničke zadatke na GitHubu. Za sve navedeno dovoljno je
biti prijavljen na GitHub i otvoriti repozitorij stranice.

### Novi članak na blogu: pregled i objava

**Čemu služi:** novi članak (na sva četiri jezika) priprema se i objavljuje automatski.
Od 18. 12. 2026. pull request se spaja odmah nakon provjera, bez čekanja na vaše odobrenje,
a vi članak pregledate na stranici.

**Kako stiže:**

1. Na dan predviđen rasporedom (`docs/blog-schedule.md`) članak se priprema na zasebnoj grani
   i otvara kao *pull request* naslovljen **Blog: <naslov članka>**.
2. Na pull requestu se automatski pojavljuje komentar koji vas spominje (*novi članak čeka
   vaš pregled*). GitHub vam zbog toga šalje e-mail, ako su vam uključene obavijesti za
   spominjanja (GitHub → Settings → Notifications).

**Kako ga pregledati:**

1. Otvorite pull request iz e-maila ili s kartice **Pull requests** u repozitoriju.
2. U opisu pročitajte uvodni odlomak i poveznicu na članak.
3. Pull request je već spojen ili će biti za nekoliko minuta; ne trebate ništa kliknuti.
4. Članak je na stranici nekoliko minuta nakon spajanja (vidi [Kako provjeriti je li promjena vidljiva](#kako-provjeriti-je-li-promjena-vidljiva-na-stranici)).

> Slika: pull request „Blog: …” s komentarom koji spominje vlasnika i gumbom „Merge pull request”.

**Ako nešto treba promijeniti ili članak ne želite na stranici:** javite to Claudeu (u razgovoru
ili komentarom na pull requestu). Ispravak ili uklanjanje članka ide kao novi pull request.

**Nakon objave, LinkedIn:** kad je članak vidljiv na rdd.software, sustav ga pokušava sam
objaviti na LinkedIn stranici tvrtke. Ako to nije moguće (automatska objava nije uključena ili
LinkedIn odbije), na kartici **Issues** otvara se zadatak **LinkedIn: <naslov članka>** s
gotovim tekstom i slikom. Kopirajte tekst, dodajte sliku, objavite na stranici tvrtke i
zatvorite zadatak.

Pravila po kojima se članci pišu (teme, stil, činjenice) su u
[docs/blog-guide.md](blog-guide.md).

### Tjedna provjera stranice

**Čemu služi:** svaki ponedjeljak ujutro (oko 6:17 zimi, odnosno 7:17 ljeti po hrvatskom
vremenu) sustav automatski provjerava stranicu uživo:

- otvaraju li se sve stranice na sva četiri jezika,
- rade li sve poveznice, slike i datoteke (i one prema drugim stranicama),
- odgovara li servis kontakt obrasca (FormSubmit),
- postoje li događaji za rezervaciju u Cal.com kalendaru za svaki jezik.

**Što dobivate:**

- **Ako sve radi, ne dobivate ništa.** Rezultat je vidljiv samo na kartici **Actions**,
  radnja **Site check**.
- **Ako nešto ne radi,** na kartici **Issues** otvara se zadatak **Provjera stranice: nešto ne radi**
  koji vas spominje, pa stiže e-mail. U zadatku je kratko izvješće na hrvatskom:
  - **Ne radi:** stvarni problemi (npr. neispravna poveznica ili servis koji ne odgovara),
  - **Provjeriti ručno:** upozorenja koja ne moraju biti greška (npr. vanjska stranica koja
    blokira automatske provjere).
- Dok je zadatak otvoren, nove greške dodaju se kao komentari. Kad sve ponovno radi, zadatak
  se **zatvara sam** s porukom da je provjera prošla.

**Ručno pokretanje provjere:**

1. Otvorite karticu **Actions**.
2. Lijevo odaberite **Site check**.
3. Kliknite **Run workflow**, pa ponovno **Run workflow**.

> Slika: kartica Actions s odabranom radnjom „Site check” i gumbom „Run workflow”.

### Kako provjeriti je li promjena vidljiva na stranici

Nakon spajanja pull requesta (ili druge izmjene stranice) stranica se gradi automatski.

1. Otvorite karticu **Actions**.
2. Pronađite najnoviju radnju **Build pages**.
   - Žuti kružić: još radi.
   - Zelena kvačica: stranice su izgrađene i poslane na objavu.
   - Crveni križić: izgradnja ili provjera poveznica nije uspjela i **promjena nije objavljena**.
     Javite se osobi koja tehnički održava stranicu.
3. Nakon zelene kvačice pričekajte nekoliko minuta (objava na GitHub Pages) i otvorite stranicu.
4. Ako i dalje vidite staru verziju, osvježite stranicu (Ctrl+F5 ili Cmd+Shift+R).

Za nove članke vrijedi i jednostavnija provjera: članak se pojavio na vrhu stranice **Blog**.

### Ostale upute

- Google Business profil (prikaz na Google kartama i u lokalnim pretragama):
  [docs/google-business-profile.md](google-business-profile.md)
- Cloudflare (HTTPS, sigurnosna zaglavlja, predmemorija, brisanje stare slike iz predmemorije):
  [docs/cloudflare.md](cloudflare.md)
- Pravila i raspored pisanja bloga: [docs/blog-guide.md](blog-guide.md),
  [docs/blog-schedule.md](blog-schedule.md)
- Predložak zamolbe klijentu za izjavu o suradnji: [docs/testimonial-request.md](testimonial-request.md)

---

## Česta pitanja i rješavanje problema

**Stranica mi se otvara na pogrešnom jeziku.**
Kliknite željeni jezik u izborniku (**HR**, **EN**, **IT**, **DE**). Odabir se pamti. Ako se
na hrvatskoj adresi uvijek otvara engleski, vjerojatno blokator oglasa sprječava određivanje
države, a preglednik je postavljen na engleski; ručni odabir to rješava.

**Promijenio/la sam temu ili jezik, a sljedeći put je opet staro.**
Postavke se pamte u pregledniku. U privatnom načinu rada ili ako brišete podatke stranica
po zatvaranju preglednika, ne mogu se zapamtiti.

**Obavijest o kolačićima stalno se pojavljuje.**
Preglednik ne sprema odluku (privatni način ili blokirana pohrana). Odluka tada vrijedi samo
za trenutnu stranicu.

**Kontakt obrazac javlja grešku pri slanju.**
Pokušajte ponovno nakon nekoliko trenutaka. Ako i dalje ne radi, pošaljite poruku izravno na
info@rdd.software. Tekst iz obrasca ostaje upisan, pa ga možete kopirati.

**Nisam dobio/la potvrdu na e-mail nakon slanja upita.**
Provjerite mapu neželjene pošte i jeste li ispravno upisali adresu.

**Kalendar za rezervaciju se ne prikazuje.**
Kalendar se učitava s Cal.coma tek nakon klika na **Prikaži slobodne termine**. Ako se ni tada
ne pojavi, blokator sadržaja možda blokira Cal.com. Pošaljite upit kroz obrazac i navedite da
želite termin.

**Upit s demo stranice nije stigao.**
Demo stranice namjerno ništa ne šalju. Koristite kontakt obrazac na rdd.software.

**(Vlasnik) Spojio/la sam članak, ali ga nema na stranici.**
Provjerite radnju **Build pages** na kartici **Actions** (vidi gore). Crveni križić znači da
objava nije uspjela.

**(Vlasnik) Ne dobivam e-mail za nove članke ili probleme.**
Na GitHubu provjerite Settings → Notifications: obavijesti za spominjanja (*@mentions*)
moraju biti uključene za e-mail.

**(Vlasnik) Ne znam radi li tjedna provjera.**
Na kartici **Actions** otvorite **Site check**: tamo je popis svih pokretanja s rezultatom.
