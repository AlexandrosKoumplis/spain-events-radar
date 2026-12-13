# Spain Events Radar 2027 — v0.1

Προσωπικός κατάλογος εκδηλώσεων για 1 Μαρτίου – 31 Ιουλίου 2027. Η έκδοση αυτή είναι υλοποίηση πρώτου σταδίου, όχι ήδη φιλοξενούμενη υπηρεσία. 51 πραγματικές editorial καταχωρίσεις (33 ημερομηνίες δημοσιευμένες σε επίσημες πηγές, 18 αναμενόμενες χωρίς επιβεβαίωση), 55 πηγές/υποψήφιοι κατάλογοι. Δεν δημιουργούνται πλασματικά events. Οι ημερομηνίες σε κρατικούς τουριστικούς καταλόγους μπορούν να είναι προσωρινές· έλεγξε τον διοργανωτή πριν από κράτηση. Τα αρχικά pins είναι περίπου κέντρα πόλεων. Το πεδίο `verified` των editorial entries αναφέρεται στην έρευνα 13/12/2026, όχι στο live run.

## 1. Άνοιγμα τώρα (χωρίς εγκατάσταση)

Αποσυμπίεσε το ZIP. Άνοιξε `preview.html` με Chrome/Edge/Firefox. Περιέχει την αρχική βάση και το UI σε ένα αρχείο. Δεν πραγματοποιεί συλλογή δεδομένων, το PWA δεν ενεργοποιείται σε file:// και ο χάρτης απαιτεί σύνδεση προς Leaflet/OSM. Αν ο browser απαγορεύει localStorage από τοπικά αρχεία, χρησιμοποίησε το local server. Η έκδοση παραγωγής είναι ο φάκελος `site/` και ενημερώνεται από το backend, όχι το preview.

## 2. Τοπική εγκατάσταση (Windows / Mac / Linux)

Εγκατάστησε Python 3.11+ από https://www.python.org/downloads/ (Windows: Add Python to PATH). Άνοιξε terminal στον φάκελο project. Windows: αν `python` δεν λειτουργεί χρησιμοποίησε `py`.

```sh
python -m unittest discover -s tests -v
python backend/radar.py --seed-only
python -m http.server 8000 --bind 127.0.0.1 --directory site
```

Άνοιξε http://127.0.0.1:8000. Σε δεύτερο terminal, `python backend/radar.py` επιχειρεί πραγματική συλλογή. Δεν χρειάζονται dependencies. Για Ticketmaster Windows PowerShell: `$env:TICKETMASTER_API_KEY="your-key"`; macOS/Linux: `export TICKETMASTER_API_KEY="your-key"`. Μην αποθηκεύσεις κλειδί σε αρχείο frontend ή git. Μετά το run, Refresh στο site φορτώνει το νέο JSON. Για νέο standalone preview: `python backend/preview.py`.

## 3. Cloud deployment — δωρεάν στόχος

Αρχιτεκτονική: GitHub Actions (Python scheduled backend) → μόνιμο SQLite στο repository + JSON snapshot → GitHub Pages (HTTPS frontend). Δεν χρειάζεται να μένει ανοιχτός ο υπολογιστής. Το site εξυπηρετεί ανάγνωση των τελευταίων δημοσιευμένων δεδομένων, όχι live API query κάθε επίσκεψη. Αυτή η αρχιτεκτονική επιλέχθηκε για μικρό κόστος και απλότητα, αντί για μόνιμο application server. Το repository και η event βάση είναι δημόσια στο δωρεάν GitHub Pages. **Μην ανεβάζεις προσωπικές προτιμήσεις, backup, tokens ή προσωπικά στοιχεία.** Έλεγξε τους όρους επαναδημοσίευσης κάθε πηγής, ιδίως Ticketmaster, πριν ενεργοποιήσεις δημόσιο export. Εάν χρειάζεσαι ιδιωτική φιλοξενία, χρησιμοποίησε ιδιωτικό hosting που επιτρέπει το συγκεκριμένο workflow ή ξεχωριστό authentication layer· δεν περιλαμβάνεται.

1. Δημιούργησε λογαριασμό GitHub και νέο public repository `spain-events-radar`, default branch `main`, χωρίς αυτόματο README. Αποσυμπίεσε και ανέβασε **όλα** τα αρχεία (και τον κρυφό φάκελο `.github`). Προτίμησε GitHub Desktop ή git CLI αντί drag-and-drop που μπορεί να παραλείψει dotfiles.
2. Με git CLI, στον φάκελο που περιέχει `README.md`:
   ```sh
   git init -b main
   git add .
   git commit -m "Initial Spain Events Radar"
   git remote add origin https://github.com/YOUR_USERNAME/spain-events-radar.git
   git push -u origin main
   ```
3. Repository → Settings → Pages → Build and deployment → Source: **GitHub Actions**. Settings → Actions → General: επέτρεψε Actions και, εφόσον απαιτείται, write permissions. Ενεργοποίησε το workflow αν εμφανιστεί σχετικό κουμπί. Το workflow δηλώνει `contents: write`, `pages: write`, `id-token: write`.
4. Actions → Update radar and publish → Run workflow → main. Δες το log Collect and export και Publish. Το URL προκύπτει από το deployment· συνήθως `https://YOUR_USERNAME.github.io/spain-events-radar/`. Δεν είναι ήδη ενεργό και δεν αποτελεί URL που δημιουργήθηκε από εμάς.
5. Το workflow προγραμματίζεται καθημερινά στις 05:23 UTC (06:23 χειμώνα / 07:23 θερινή ώρα Βαρκελώνης). Μπορεί να καθυστερήσει σε υψηλό φόρτο. Το GitHub απενεργοποιεί schedules δημόσιων repositories μετά από 60 ημέρες αδράνειας· τα καθημερινά commits βοηθούν, αλλά παρακολούθησε αν συνεχίζουν να τρέχουν. Η ρύθμιση δεν είναι εγγύηση SLA. Το job έχει timeout 20 λεπτά. Κάθε run αποθηκεύει audit log και snapshot με commit. Αν το job αποτύχει πριν το commit ή deployment, το site διατηρεί προηγούμενο snapshot.
6. Refresh: φορτώνει τη δημοσιευμένη βάση. Στο GitHub Pages προσφέρει άνοιγμα της σελίδας Actions, όπου ο ιδιοκτήτης πατά **Run workflow**. Δεν είναι ανώνυμο API trigger (θα απαιτούσε authenticated backend). Μόλις ολοκληρωθεί το publish, ξαναπάτησε Refresh.
7. Για να βεβαιωθείς ότι έγινε πρώτη πραγματική συλλογή, άνοιξε Sources & Update Status. `ok` σημαίνει επιτυχία συγκεκριμένου adapter (ενδέχεται 0 events εντός περιόδου). `error` σημαίνει αποτυχία και `skipped` σημαίνει ελλιπές credential. `last_success` είναι η τελευταία επιτυχία οποιασδήποτε live πηγής, όχι όλων. Αν χρειαστεί schema update, τα δοκιμαστικά fixtures δεν αρκούν· εξέτασε το πραγματικό response και ενημέρωσε τον adapter.

## 4. Ticketmaster & Telegram

Ticketmaster: https://developer.ticketmaster.com/ → εγγραφή developer / application και Discovery API key. Έλεγξε τους όρους API για αποθήκευση/αναδημοσίευση και εικόνες πριν το χρησιμοποιήσεις με δημόσιο Pages. Repository Settings → Secrets and variables → Actions → New repository secret → `TICKETMASTER_API_KEY`. Ο collector παραλείπει ES/PT αν δεν υπάρχει. Το τεκμηριωμένο default είναι 5.000 requests/day και 5 requests/s· ο κώδικας περιορίζει paging ανά μήνα και απορρίπτει truncated αποτέλεσμα αντί να εμφανίζει ψευδή πλήρη κάλυψη. Για πολύ μεγάλο result set χρειάζεται province partitioning. Δεν παρέχεται seat-level availability.

Telegram (προαιρετικό): Στο Telegram μίλησε με @BotFather, `/newbot`, δημιούργησε bot και κράτησε το token ιδιωτικό. Άνοιξε το bot και στείλε `/start`. Για να βρεις chat ID, χρησιμοποίησε ασφαλές τοπικό script ή το Bot API `getUpdates` από δικό σου υπολογιστή (μην κοινοποιήσεις token). Πρόσθεσε `TELEGRAM_BOT_TOKEN` και `TELEGRAM_CHAT_ID` ως GitHub Actions secrets. Στην επόμενη εκτέλεση ο κώδικας επιχειρεί daily digest των καταγεγραμμένων αλλαγών. Αφαίρεσε το secret για απενεργοποίηση. Δεν δοκιμάστηκε εξωτερική αποστολή. Δεν υποστηρίζει ακόμα προσωπικά push, email, scheduled weekly/monthly αποστολή, ή ειδοποίηση για κάθε αγαπημένο. Weekly/monthly preview υπάρχουν στο UI. ICS περιλαμβάνει alarm δύο ημερών, το οποίο εξαρτάται από την εφαρμογή ημερολογίου.

## 5. Κινητό

Μετά το HTTPS deployment, άνοιξε το URL στο Chrome Android → μενού → Add to Home Screen / Install app, ή Safari iPhone → Share → Add to Home Screen. Manifest, icons και service worker περιλαμβάνονται. Offline cache είναι για τελευταία δημοσιευμένη βάση/UI· εξωτερικοί χάρτες/εικόνες απαιτούν internet. Δεν έχει επιβεβαιωθεί εγκατάσταση PWA σε πραγματική συσκευή.

## 6. Πηγές και επαναλαμβανόμενο κόστος

Το `site/data/sources.json` είναι κατάλογος 55 πηγών/υποψηφίων· όχι 55 ενεργά API. Οι πηγές επίσημων ημερομηνιών είναι ανά event. Οι πηγές χωρίς επιβεβαιωμένη άδεια bulk reuse δεν συλλέγονται αυτόματα. Δεν υπάρχει scraper για RA/DICE/Fever/Eventbrite κ.λπ. Ο κατάλογος είναι αφετηρία για επέκταση, όχι πλήρης έρευνα κάθε δήμου.

- Catalunya: https://datos.gob.es/es/catalogo/a09002970-agenda-cultural-de-catalunya-metadatos-cultural-la-localitzacions — επίσημο Socrata dataset, adapter με aliases (live schema pending).
- Barcelona: https://datos.gob.es/es/catalogo/l01080193-listado-de-eventos-diarios-de-la-ciudad-de-barcelona — CKAN catalogue, JSON distribution adapter (live schema pending).
- Madrid: https://datos.madrid.es/dataset/300107-0-agenda-actividades-eventos — JSON distribution.
- Euskadi: https://opendata.euskadi.eus/catalogo/-/kulturklik-agenda-cultural/ — GeoJSON distribution (live schema pending).
- Ticketmaster: https://developer.ticketmaster.com/products-and-docs/apis/discovery-api/v2/ — requires key, ES/PT adapters.
- Spain.info: https://www.spain.info/es/agenda/ — editorial, no approved bulk feed established. VisitPortugal likewise.
- Eventbrite: https://www.eventbrite.com/platform/new/api — docs exist, broad discovery not established. Bandsintown: https://help.artists.bandsintown.com/en/articles/7053475-what-is-the-bandsintown-api — artist-specific API unless authorized. Other candidate feeds are not claimed active.

Hosting comparison (research 13 Dec 2026):

| Service | Finding | Decision |
|---|---|---|
| GitHub Actions + Pages | Standard public runners/Pages generally free, schedule can be delayed; public inactivity rule | Selected, 0 € target |
| Cloudflare Workers + D1 | Free requests 100k/day, D1 free 100k row writes/day; free cron CPU very limited | Alternative, not implemented |
| Supabase | Free 500 MB DB, inactive projects paused after 1 week | Future auth/sync option, not implemented |
| Vercel Cron | Hobby daily cadence with hourly precision | Alternative, external DB required |

References: https://docs.github.com/en/actions/reference/workflows-and-actions/events-that-trigger-workflows#schedule ; https://docs.github.com/en/billing/concepts/product-billing/github-actions ; https://developers.cloudflare.com/workers/platform/pricing/ ; https://developers.cloudflare.com/workers/platform/limits/ ; https://developers.cloudflare.com/d1/platform/pricing/ ; https://supabase.com/pricing ; https://vercel.com/i/event-driven-architecture . Free limits/terms change. A personal public project using standard public runners and no paid API may cost 0 €/month. Custom domain optional, private hosting, licensed APIs, storage growth or paid services may cost extra. Do not enable billing without checking your account. For OSM tiles observe https://operations.osmfoundation.org/policies/tiles/ (no bulk prefetch).

## 7. Data model, safety, and limitations

`backend/radar.sqlite3`: events (JSON payload per ID), aliases (source+external ID), changes, runs. `site/data/events.json`: public event projection + 100 latest source run records and 300 latest changes. The SQLite database retains the complete history. No API keys enter the frontend. Exact normalized title+city+date+venue dedup and source external IDs; fuzzy duplicates or venue aliases can remain. Matching expected rows by exact normalized name and city can confirm them if an active feed publishes a match. Editorial sources without an authorized feed still require manual checking; absence from a feed is not cancellation. Only explicit provider statuses or changes from an owning source update dates/status. API events outside the period are not added; dates moving entirely outside the period are not reliably detected. Different sources can disagree and are not automatically adjudicated. Source descriptions may remain Spanish/Catalan/Portuguese (no translation API). Price is known only if supplied, distance straight-line approximate; no live transit costs/routes. No fake availability, photographs, costs or event schedules. Visual placeholders for entries without source images.

Frontend covers 27 navigable views (including settings), month/week/day calendar, filters, map with cluster plugin, score weights, favorites/plans, conflict checks, CSV/KML/ICS, backup import/export, dark mode and status panels. No automatic multi-device personal sync, no account system, no travel budget/time API, no live presale alerts beyond available Ticketmaster fields/daily digest, no full multilingual translation, no fully verified photo catalogue, no guarantee every event is covered. Today/Weekend refer to the current date; data window is March–July 2027. Some recurring multi-day entries are broad date ranges, not individual session schedules. Nearby non-Portugal countries are not included. No live deployment performed.

## 8. Testing

`python -m unittest discover -s tests -v` — 11 tests passed for fixtures (dedup, date changes, cancellation, expected transition, schema mismatch, API parsers, export). `node --check site/app.js` and `node --check site/sw.js` passed. Live HTTP from sandbox failed DNS; API adapters not end-to-end verified. Browser smoke test attempted with Chromium, but environment returned ERR_BLOCKED_BY_ADMINISTRATOR for localhost, file URL and intercepted test URL. No successful visual/UI runtime test is claimed. `tests/browser_test.py` can be executed in an unrestricted environment after installing playwright and setting CHROMIUM to a Chromium executable. Its test URL is intercepted, no actual public domain is needed. See TESTS.md.

## 9. Files

- `site/`: frontend HTML/CSS/JS, data, PWA manifest/icons.
- `backend/radar.py`: ingestion, SQLite, validation, history, Telegram digest.
- `backend/seed.json`: researched initial event data; `seed.py` regenerates it.
- `backend/sources.py`: source registry generator.
- `.github/workflows/update.yml`: daily + manual workflow, persistence and Pages publish.
- `preview.html`: offline snapshot preview, not production.
- `tests/`: fixture tests and attempted browser smoke test.

Next step: activate actual cloud workflow and verify each API response. Then extend licensed regional, municipal and nightlife sources; add private sync/auth, robust matching, announcement monitor and better translations. Those are not completed in this release.
