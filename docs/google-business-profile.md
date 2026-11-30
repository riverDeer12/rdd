# Google Business profil za RDD Software

Upute za postavljanje profila na Googleu (Google Business Profile), da se RDD
Software prikazuje u lokalnim pretragama i na Google kartama, npr. kad netko
upiše "izrada web stranica Rijeka". Stranica koja to podržava je
rdd.software/web-design-rijeka.html.

Najvažnije pravilo: **naziv, adresa i kontakt moraju biti isti** na profilu,
na stranici (podnožje, Uvjeti, podaci za tražilice u `src/index.html`) i na
LinkedInu. Google te podatke uspoređuje.

## 1. Otvaranje profila

1. Otvori https://business.google.com i prijavi se Google računom kojim ćeš
   upravljati profilom (npr. onim na koji je vezan Search Console).
2. **Naziv tvrtke:** `RDD Software`. Bez dodataka poput "izrada web stranica
   Rijeka" u nazivu: Google to smatra nepravilnim i može suspendirati profil.
3. **Kategorija:** glavna `Web dizajner` (Website designer). Dodatne:
   `Programer softvera` (Software company), `Usluga razvoja aplikacija`,
   `Konzultant za internetski marketing` samo ako to stvarno radiš.
4. **Lokacija:** izaberi da **imaš lokaciju koju klijenti mogu posjetiti: Ne**
   (rad od kuće / online). Upiši adresu `Mihovilići 2b, 51000 Rijeka` radi
   potvrde, ali ona se **neće** javno prikazivati.
5. **Područje usluge** (do 20 mjesta), isto kao na stranici za Rijeku:
   Rijeka, Opatija, Kastav, Viškovo, Kostrena, Matulji, Čavle, Bakar,
   Kraljevica, Crikvenica, Krk, Pula, Poreč, Rovinj, Labin, Delnice,
   Primorsko-goranska županija, Istarska županija, Zagreb, Hrvatska.
6. **Kontakt:** telefon koji stvarno javljaš i web stranica
   `https://rdd.software/?utm_source=google&utm_medium=organic&utm_campaign=gbp`
   (oznake na kraju omogućuju da u Google Analyticsu vidiš posjete s profila).
7. **Potvrda:** Google traži potvrdu videom, telefonom ili razglednicom. Za
   uslužne djelatnosti bez prostora najčešće je to kratki video (pokažeš
   radni prostor, računalo s otvorenom stranicom i neki dokaz obrta). Dok
   potvrda ne prođe, profil se ne prikazuje.

## 2. Podaci profila

**Opis** (do 750 znakova, bez linkova):

> RDD Software je obrt za računalno programiranje iz Rijeke. Od 2021. izrađujemo
> web stranice, web trgovine, web i mobilne aplikacije te softver po mjeri za
> tvrtke, obrte i udruge s Kvarnera, iz Istre i cijele Hrvatske, kao i za
> klijente iz Europe. Razgovarate izravno s ljudima koji grade vaše rješenje,
> na hrvatskom, engleskom, talijanskom ili njemačkom. Web stranica od 1.000 €,
> web trgovina od 2.000 €, održavanje od 50 € mjesečno. Cijene su konačne jer
> nismo u sustavu PDV-a. Domena i hosting registriraju se na vaše ime. Prvi
> razgovor od 30 minuta je besplatan.

**Datum otvaranja:** 2021.

**Radno vrijeme:** stvarno vrijeme kad odgovaraš, npr. pon–pet 9–17 h.

**Usluge** (Proizvodi/Usluge → Usluge), s cijenom "od":

| Usluga | Cijena |
|---|---|
| Izrada web stranice | od 1.000 € |
| Izrada web trgovine | od 2.000 € |
| Softver po mjeri / web aplikacija | od 3.500 € |
| Mobilna aplikacija (iOS, Android) | od 5.000 € |
| Održavanje web stranice | od 50 € / mj. |
| Održavanje aplikacije | od 150 € / mj. |
| IT konzultacije | 50 € / sat |

**Atributi:** "Online sastanci", "Pruža online procjene", jezici
(hrvatski, engleski, talijanski, njemački).

**Fotografije:**
- logo: `android-chrome-512x512.png` iz repozitorija;
- naslovna fotografija: `images/about-photo.jpg`;
- 3–6 snimki projekata iz `images/portfolio/` (Topple, Pulseboard, ReViv
  Plus, Rimap…) i demo stranica za čišćenje (`images/demo/cleaning-hr.webp`).

## 3. Nakon objave

- **Recenzije:** u profilu otvori "Zatraži recenzije" i kopiraj kratki link.
  Pošalji ga zadovoljnim klijentima (predložak maila je u
  `docs/testimonial-request.md`, umjesto pitanja za izjavu dodaj link).
  Na svaku recenziju odgovori u roku od par dana.
- **Objave:** jednom-dvaput mjesečno objavi novost, npr. novi blog članak ili
  projekt (Topple u App Storeu, demo za tvrtke za čišćenje). Objava ima gumb
  "Saznajte više" s linkom na stranicu.
- **Pitanja i odgovori:** sam postavi i odgovori na 2–3 česta pitanja
  (cijena, rok, radite li izvan Rijeke) iz FAQ-a sa stranice za Rijeku.
- **Statistika:** jednom mjesečno pogledaj "Performanse" (pretrage, klikovi
  na web stranicu, pozivi) i usporedi s Search Consoleom.

## 4. Provjera usklađenosti

Kad se profil potvrdi, provjeri da se podudara:

- naziv `RDD Software`, isti kao u podnožju stranice i na LinkedInu;
- e-mail `info@rdd.software`;
- web stranica `rdd.software`;
- adresa (skrivena na profilu) jednaka onoj u `src/index.html` i u Uvjetima.

Ako dodaš telefon na profil, dodaj ga i u podatke za tražilice
(`"telephone"` u `src/index.html`) i u podnožje stranice, da bude svugdje isti.
