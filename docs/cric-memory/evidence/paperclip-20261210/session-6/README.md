# AND-219 — integrazione 035 e raccolta corrente C2–C6

10 dicembre 2026, ore 11:06 CET. La [candidata draft #399](https://github.com/AndreaMarro/ardesia/pull/399) è ora a `2752bd80273bcbb0533c34916cc4178eef9cafbe`: il solo wrapper editoriale 035 con i nuovi test, prove e ricevute è stato integrato dopo una rettifica e due riesami Codex statici favorevoli sulla stessa SHA. Nove test locali superati, dieci osservazioni browser già catturate, 378 controprove runtime e cinque record identici allo storico; nessuna modifica al gate originale, nessun credito di attività. La verifica di snapshot prima/dopo non costituisce isolamento atomico. Le revisioni non sono esecuzioni indipendenti dei test. [CI completa candidata](https://github.com/AndreaMarro/ardesia/actions/runs/48520968978) ancora da osservare a termine.

Per evitare la soglia disco locale di 2 GiB senza abbassarla, una [CI diagnostica isolata](https://github.com/AndreaMarro/ardesia/actions/runs/48520395081) sulla base `1351da1aa`, runtime corrente `6c14b612…`, ha concluso SUCCESS. Il ramo diagnostico non è stato integrato nella candidata: solo tre file di raccolta, test e workflow. Le 20 ricevute e i report grezzi sono nell'archivio verificato SHA-256 `b355fad93593f38594f37bd38f4cb104914e89008ff337ce368d89e8e4f7a4de`. Il comparatore originale è stato rieseguito su storico e corrente senza riscrivere oracoli o impronte.

**129 record reali**, 2.004 stati e 2.615 campioni temporali: C2 31/41, C3 36, C4 29, C5 27, C6 6. Tutti i 129 confronti parziali di matematica/compito/orologio risultano conformi nel loro perimetro. Restano 16 ID negativi di geometria o supporto/manualità; nessun nuovo ID negativo rispetto allo storico, e il rilievo geometrico SIM-C2-L005-05 non ricompare in questo confronto circoscritto. Dieci record C2 e C1 non raccolti in questa prova; non è una verifica UI, né un'approvazione scientifica. La CI completa e le prove raster/native/fallback rimangono distinte.

| Ticket | Rilievi |
| --- | --- |
| AND-268 | C2: Pitot, Couette e rapporti geometrici Poiseuille; 4 ID |
| AND-269 | C3: termometro e frecce in solidi; 2 ID |
| AND-270 | C4: frecce in sfera e manualità; 2 ID |
| AND-271 | C5: geometria glifi/frecce e supporto/manualità; 7 ID |
| AND-272 | C6: freccia in sfera; 1 ID |

I dieci moduli del lotto rilascio sono stati respinti dai due riesami: nessuno integrato. La regia ha riconciliato la decisione di rinviare tutti i respinti, senza ulteriore inferenza API. AND-219 resta aperto con i cinque figli concreti e le condizioni di accettazione. AND-21 ha ricevuta terminale Codex, ma non accettazione didattica. I tetti autorizzati del 10 dicembre alle 09:51 prevalgono sugli snapshot precedenti; riserve incerte e vincoli disco conservati. Nessun merge, pubblicazione o intervento sui dati reali.
