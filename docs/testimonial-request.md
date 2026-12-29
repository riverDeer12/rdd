# Zamolba klijentu za izjavu o suradnji

Predložak e-maila kojim prijašnje klijente molite za kratku izjavu i pisani
pristanak za objavu na rdd.software. Pošaljite ga osobno, s vlastitog
e-maila, i prilagodite prvi odlomak svakom klijentu. Odgovor na e-mail s
potvrđenim pristankom sačuvajte (to je vaš dokaz privole prema GDPR-u).

---

## Hrvatski

**Naslov:** Kratka izjava o našoj suradnji na projektu [naziv projekta]

Poštovani/Poštovana [ime],

nadam se da ste dobro i da [naziv projekta] i dalje radi kako treba. Bilo mi je zadovoljstvo raditi s vama na [kratko: što smo radili, npr. izradi web stranice i administracije].

Uređujem web stranicu rdd.software pa vas želim zamoliti za kratku izjavu o našoj suradnji, dvije do četiri rečenice. Ako vam pomaže, možete odgovoriti na neko od ovih pitanja:

- Kakav ste problem ili potrebu imali prije projekta?
- Kako vam je izgledala suradnja (komunikacija, rokovi, prilagodbe)?
- Što se promijenilo otkad rješenje koristite?

Izjavu bih objavio/la na stranici rdd.software (u sve četiri jezične verzije, uz prijevod na engleski, talijanski i njemački) te eventualno na LinkedIn stranici RDD Software. Uz izjavu bih naveo/la podatke koje ovdje odaberete:

- [ ] ime i prezime
- [ ] radno mjesto
- [ ] naziv tvrtke
- [ ] fotografiju (možete je priložiti ili mi dopustiti da koristim onu s LinkedIna)
- [ ] samo inicijale i djelatnost (npr. „M. K., turistička agencija")

Ako se slažete, molim vas da u odgovoru napišete izjavu i ovu rečenicu:

> „Suglasan/suglasna sam da R.D.D., obrt za računalno programiranje, vl. Milan Trbojević, objavi moju izjavu i gore označene podatke na web stranici rdd.software i na svojim profilima na društvenim mrežama."

Pristanak možete povući u bilo kojem trenutku jednim e-mailom na info@rdd.software i izjavu ću ukloniti u najkraćem roku. Podaci se koriste samo za ovu svrhu, a više o tome piše u Izjavi o privatnosti: https://rdd.software/privacy.html

Naravno, ništa od ovoga nije obavezno. Ako vam nije zgodno, slobodno samo odgovorite da ne želite i sve je u redu.

Unaprijed hvala!

Lijep pozdrav,
Milan Trbojević
RDD Software
info@rdd.software · https://rdd.software

---

## English

**Subject:** A short statement about our work on [project name]

Dear [name],

I hope you are well and that [project name] is still running smoothly. It was a pleasure working with you on [briefly: what we did].

I am updating rdd.software and would like to ask you for a short statement about our collaboration, two to four sentences. If it helps, you could answer one of these:

- What problem or need did you have before the project?
- How was the collaboration (communication, deadlines, changes)?
- What has changed since you started using the solution?

I would publish the statement on rdd.software (in all four language versions, translated into Croatian, Italian and German) and possibly on the RDD Software LinkedIn page, together with the details you tick here:

- [ ] full name
- [ ] job title
- [ ] company name
- [ ] photo (attach one or let me use your LinkedIn photo)
- [ ] initials and industry only (e.g. "M. K., travel agency")

If you agree, please include your statement and this sentence in your reply:

> "I agree that R.D.D., obrt za računalno programiranje, vl. Milan Trbojević may publish my statement and the details ticked above on rdd.software and on its social media profiles."

You can withdraw your consent at any time by emailing info@rdd.software, and I will remove the statement as soon as possible. The details are used only for this purpose; more in the privacy policy: https://rdd.software/en/privacy.html

Of course, none of this is required. If you would rather not, just say so and that is completely fine.

Thank you in advance!

Best regards,
Milan Trbojević
RDD Software
info@rdd.software · https://rdd.software

---

## Objava potvrđene izjave

Odjeljak „Što kažu klijenti” na početnoj stranici čita `src/testimonials.json`.
Dok je popis prazan (`[]`), odjeljka nema ni na stranici ni u njezinu kodu.

Repozitorij je javan: u datoteku ide samo izjava koju je klijent pisano
potvrdio, uz pristanak za objavu. E-mail s potvrdom čuvajte kod sebe, ne ovdje.

```json
[
  {
    "quote": {"hr": "…", "en": "…", "it": "…", "de": "…"},
    "name": "Ime i prezime",
    "role": {"hr": "…", "en": "…", "it": "…", "de": "…"},
    "company": "Naziv tvrtke",
    "project": "apex-performance-details.html",
    "confirmed": "GGGG-MM-DD"
  }
]
```

`confirmed` je datum klijentove potvrde. `project` nije obavezan. Ako nešto
nedostaje, `tools/build.py` prekida izradu i ispisuje što. Kad klijent povuče
pristanak, obrišite njegov zapis.
