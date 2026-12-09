# Skills gegen den Strom

Konzepte für KI-Skills, die zum Nachdenken und Entschleunigen bringen

Matthias Muhlert · 7. Dezember 2026

## Stand der Umsetzung · 9. Dezember 2026

Der folgende Text dokumentiert die ursprüngliche Idee. Im Pilotprojekt haben sich zwei Regeln geändert.

- **Abschluss der Gegenakte.** Die verantwortliche Person kann ein konkretes Restrisiko begründet akzeptieren, die Behebung eines Einwands nachweisen oder festhalten, welche Grenze geprüft wurde und warum kein wesentlicher Einwand übrig blieb. Ein vorgeschriebener Resteinwand würde einen Anreiz schaffen, einen erledigten Punkt künstlich offenzuhalten. Für jeden regulären Abschluss bleibt die abgewandelte Übergabefrage Pflicht.
- **Ausstieg.** Persönliche Übungen lassen sich jederzeit ohne Begründung beenden. Im Team braucht das Überspringen einer empfohlenen Prüfung eine Zeile Begründung. Eine verpflichtende Prüfung bleibt bis zum Abschluss offen. So kann das Team seine Entscheidungen nachvollziehen, während persönliche Beweggründe privat bleiben.

Die [Regeldatei](../examples/gegenakte-rules.json) zeigt, wie ein Team seine Auslöser festlegen kann. Der [Pilotplan](design-and-pilot.md) beschreibt den Funktionsumfang und die noch offenen Versuche.

## Ausgangslage

Die meistgenutzten KI-Skills und Harnesses optimieren fast ausschließlich auf Tempo und Automatisierung. Auf der Rangliste der Registry skills.sh führt find-skills mit 4,6 Millionen Installationen, dahinter folgen Browser-Automatisierung, Videoerzeugung und Entwicklungs-Workflows (Stand 6. Dezember 2026). Die Zahlen messen allerdings Verbreitung, nicht Nutzung: Pakete und Meta-Skills verzerren sie, allein Matt Pocock und HeyGen belegen 16 der 20 Spitzenplätze.

Bei den Harnesses liegt Claude Code im Popularitätsindex von gradually.ai mit 95 von 100 Punkten vorn, gefolgt von Codex CLI, Cursor und Google Antigravity mit je 82. Alle zehn Spitzenreiter sind Coding-Agenten, die möglichst selbstständig arbeiten sollen.

Coding ist dabei nur der Vorreiter. Dieselben Skill-Formate laufen bereits in persönlichen Assistenten wie OpenClaw und erreichen damit Texte, Recherche und Alltagsentscheidungen.

Bremsende Werkzeuge gibt es durchaus, aber fast nur als Modus, den man selbst einschalten muss. OpenAI bietet seit Juli 2025 einen sokratischen Study Mode, Claude Code einen Learning-Stil, der mit TODO(human)-Markern Codestellen an den Menschen zurückgibt. Khanmigo arbeitet schon seit März 2023 so.

In den Skill-Registries kommen solche Skills dagegen kaum vor: Ein Sokratik-Skill auf skills.sh hat 342 Installationen. Erfolgreich ist Reibung dort, wo sie sich sofort auszahlt: grill-me (Platz 6, 1,6 Millionen) fragt vor dem Bauen aus und verbessert den Output noch in derselben Sitzung.

**Kernbefund:** Reibung wird angenommen, wenn sich ihr Nutzen in derselben Sitzung zeigt. Reibung, deren Nutzen später und verteilt anfällt (beim nächsten Vorfall, in der nächsten Entscheidung, bei jemand anderem), wird systematisch vernachlässigt. Nicht weil Menschen sie ablehnen, sondern weil niemand sie einplant.

Daraus folgt eine prüfbare Vorhersage: Menschennützliche Reibung setzt sich zuerst in regulierten Bereichen durch, etwa in Medizin, Audit oder haftungsrelevantem Code, nicht als Wellness-Angebot für Einzelne. Die Modi der Anbieter bleiben bis dahin eine Nische.

**Einordnung:** Die Bausteine sind bekannt, etwa Pretesting und „wünschenswerte Erschwernisse“ (Bjork, Kornell), das Pre-Mortem (Klein), Selbstbindung nach Ulysses (Elster) und die Forschung zu Sycophancy. Neu sind vor allem vier Dinge: die gedrehte Morgen-Notiz, die gepflegte verworfene Option, die Bindung an Orte im Dateisystem und das Korpus zurückgerufener Fragen.

## Wie die Ideen entstehen

Die tragenden Ideen entstehen aus zwei Werkzeugen. Das Modell aus dem Kernbefund sagt, wo sich Reibung lohnt; die gemeinsame Regel sagt, wie sie aussieht. Die Umkehrung stiller Annahmen war der erste Zugang und dient heute als Skizzenblock.

**Gemeinsame Regel:** Der Agent schließt keine Schleife, die dem Menschen gehört. Jeder Skill gibt eine konkrete offene Stelle zurück (eine Frage, eine Lücke, einen Gegenfall), nicht nur „du bist dran“. Jedes Konzept hat eine Variante für allgemeine Wissensarbeit und eine für die Arbeit in einer Harness.

**Skizzenblock:** Kehrt man die Annahmen um, die fast alle Top-Skills teilen, entstehen vier Richtungen; eine fünfte wurde verworfen.

| Stille Annahme der Top-Skills | Umkehrung | Bereich und Skill |
| --- | --- | --- |
| Formulieren ist Arbeit, die man abgeben kann | Formulieren ist Denken | Schreiben: eigene-stimme |
| Die Antwort ist das Ziel | Das Verständnis ist das Ziel | Lernen: erst-raten |
| Das Ziel steht fest, schneller ist besser | Erst klären, ob und wann | Entscheiden: nacht-drueber |
| Die KI soll zustimmen und den Weg glätten | Guter Widerstand knickt nicht beim ersten Einwand ein | Argumentieren: sturer-bock |
| Mehr Text, Code und Optionen sind besser | Klarheit entsteht durch Weglassen | Verworfen: rotstift, das deckt ein Werkzeug wie der Hemingway Editor weitgehend ab |

## Gemeinsame Architektur: die Gegenakte

Die Skills lassen sich als Sichten auf ein gemeinsames Objekt bauen. Jedes gewichtige Artefakt, etwa ein RFC, eine Architekturentscheidung oder ein größerer Pull Request, bekommt eine lebende Gegenakte mit den stärksten Einwänden, umschifften Fragen, Fehlerszenarien und verworfenen Optionen.

- sturer-bock füllt sie mit Einwänden.
- nacht-drueber liest morgens die stärkste Gegenposition daraus.
- erst-raten macht aus ihren Fehlerszenarien Tests.
- schattenplan hält dort die zweitbeste Option mit ihrer Wiedereinstiegsbedingung am Leben.
- übergabe-zeuge stellt beim Merge eine Frage, die ohne Hilfe in 60 Sekunden zu beantworten ist. Sie variiert einen gespeicherten Gegenfall, statt ihn abzufragen, sonst wird nur geprobt.

**Zwei Regeln:** Einwände schreibt eine unabhängige Instanz, die nur das Artefakt sieht, nie das Gespräch, in dem es entstand; sonst korrigiert der Agent seine eigenen Hausaufgaben. Und eine saubere Gegenakte ist ein Warnsignal: Bei Auslieferung steht mindestens ein ungelöster Einwand darin, den der verantwortliche Mensch ausdrücklich akzeptiert und zeichnet. Reife heißt dokumentiertes Restrisiko, nicht null Einwände.

Einzeln gibt es das längst als Architecture Decision Record, Pre-Mortem oder Red Team. Neu ist die Kopplung an ein lebendes Objekt mit Abnahmeprüfung: Die Organisation bekommt eine Akte fürs Audit, der Mensch das Verständnis. Und das Team bekommt ein soziales Alibi, denn Langsamkeit mit Prozess gilt als Sorgfalt, ohne Prozess als Inkompetenz; protokolliert wird deshalb die Auseinandersetzung, nicht die Verzögerung.

## Gestaltungsprinzipien

Entschleunigende Skills scheitern, wenn sie bevormunden, bei jeder Kleinigkeit bremsen, sich gratis wegklicken lassen oder ihre eigenen Kennzahlen füttern. Für alle Konzepte gelten deshalb sechs Regeln.

- **Dumme Tore, kluge Reibung:** Ob ein Skill greift, entscheiden feste Auslöser (Dateipfad, Branch, externe Empfänger, Diff-Größe, Wortzahl), keine Modellschätzung. Was er dann fragt, darf klug sein und auf Einschätzungen des Modells beruhen. Routine läuft ungebremst.
- **Offen, aber nicht gratis:** Der Skill sagt, warum er bremst. Aussteigen geht jederzeit, kostet aber eine Zeile Begründung („Warum heute ohne Bremse?“). Eine monatliche Statistik zeigt, wie oft und warum abgekürzt wurde, und macht Standardausreden sichtbar.
- **Am Menschen gemessen:** Erfolg heißt, dass eine neue Erwägung, ein benannter Fehlerfall oder eine eigene These entstanden ist. Ein besserer Output allein zählt nicht.
- **Goodhart-fest:** Keine Kennzahl darf belohnen, was sich billig erzeugen lässt, etwa gekippte Entscheidungen, Zufriedenheit oder Pflichtantworten. Antworten an Toren werden stichprobenartig blind bewertet.
- **Kurz und gedeckelt:** Höchstens drei Fragen am Stück. Alle Skills teilen sich ein Reibungsbudget, sonst summieren sich einzeln dosierte Skills zur Zumutung. Das Budget ist nicht flach: Bei Knappheit gewinnt das höchste Risiko, freiwillige Reibung weicht, und harte Tore wie ein Production-Merge zählen nie dagegen.
- **Mit Eigenheit:** Jeder Skill hat eine unverwechselbare Eigenart, die im Kopf bleibt, so wie die Sonntagsruhe der brieftaube.

## Konzept 1: Schreiben (eigene-stimme)

eigene-stimme schreibt keinen einzigen Satz um, sondern spiegelt nur, was ein ungeduldiger Leser aus dem Entwurf mitnimmt. Schon ein Umformulierungsvorschlag pro Absatz spült eigenwillige Prosa weich; deshalb bleibt jede Formulierung bei der Person.

**Ablauf**

1. Die Person schreibt den Rohentwurf, ohne Vorfragen und ohne Vorlage, und notiert getrennt davon in einem Satz, was ankommen soll.
2. Ein blinder Leser, der diese Absicht nicht kennt, fasst zusammen, was ein ungeduldiger Leser mitnimmt: die Kernaussage, die Stelle, an der er abspringt, und wo er das Gegenteil verstehen könnte.
3. Die Person vergleicht Absicht und Lesart selbst, so kann der Agent keine Übereinstimmung herbeireden. Sie darf nur den Text ändern, nie dem Leser erklären, was gemeint war, und jeder Durchgang beginnt mit einem frischen Leser.

**Eigenheit, der Glättungs-Detektor:** Auf Wunsch markiert der Agent Sätze, die einer generischen Modell-Fortsetzung stark ähneln, aber nur an tragenden Stellen wie Thesen und Behauptungen. Übergänge und schlichte Sätze bleiben unmarkiert, sonst bestraft der Detektor gute einfache Prosa und züchtet Manierismen.

**Wann aktiv:** Texte mit Gewicht unter eigenem Namen, etwa Essays, Bewerbungen und schwierige Mails. In der Harness: RFCs, Architekturdokumente, PR-Beschreibungen, Incident-Berichte. Auslöser sind Dateien in /essays oder /rfcs, Mails an externe Empfänger und Texte ab 300 Wörtern.

**Erfolgsmaß:** Absicht und Lesart decken sich nach höchstens zwei Durchgängen, und die Person kann ihre Thesen ohne Blick auf den Text verteidigen.

## Konzept 2: Lernen (erst-raten)

erst-raten zeigt eine Antwort erst, nachdem die Person selbst eine Vermutung gewagt hat. Die Lernforschung kennt das als Pretesting-Effekt: Wer vorher rät, behält die richtige Antwort besser, auch wenn die Vermutung falsch war.

**Ablauf**

1. Bei einer Wie- oder Warum-Frage bittet der Agent zuerst um eine Vermutung; ein Satz genügt.
2. Dann erklärt er und knüpft an die Vermutung an: was stimmte und wo der Denkfehler lag.
3. Zum Abschluss erklärt die Person das Gelernte in zwei Sätzen zurück. Der Agent korrigiert nur, was falsch ist.
4. Einige Tage später stellt der Agent per geplanter Aufgabe eine einzige Frage dazu.

**Coding-Variante:** Eine Zusammenfassung des Diffs prüft oft nur, ob man die Erklärung des Agenten nachsprechen kann. Stattdessen wettet die Person auf ein Szenario, in dem die Änderung still scheitern könnte, und der Agent macht daraus den billigsten Test, der in einer Sandbox läuft. So wird die Vermutung zum echten Test, und Verständnis und Output arbeiten zusammen statt gegeneinander.

**Eigenheit, die gezielte Niete:** Im freiwilligen, deutlich gekennzeichneten Trainingsmodus baut der Agent absichtlich subtile Denkfehler ein und deckt sie nach der Abnahme auf. Die Zahl pro Runde schwankt, manchmal keine, manchmal zwei, und die Aufgabe lautet „wie viele, und wo?“. Über die Zeit sinkt die Häufigkeit gegen null; das Ganze läuft nur in Übungs-Repositories, außerhalb baut der Agent nie absichtlich Fehler ein.

**Wann aktiv:** Wie- und Warum-Fragen, bei denen die Person verstehen will, nicht nur erledigen. In der Harness: Änderungen am Branch production, Diffs ab etwa 200 Zeilen und Code in heiklen Bereichen wie Authentifizierung, Zahlungen oder Datenmigrationen.

**Erfolgsmaß:** Treffer bei der Wiederholungsfrage nach einigen Tagen und der Anteil nicht ritueller Antworten an Toren, blind bewertet. Im Coding zählen Fehlerszenarien, die zu Tests wurden, und gefundene Nieten.

## Konzept 3: Entscheiden (nacht-drueber)

nacht-drueber verhindert, dass wichtige Entscheidungen im selben Gespräch fallen, in dem sie aufkommen. Am nächsten Morgen kommt aber nicht die alte Notiz zurück: Wer nur seinen sauber formulierten Argumenten von gestern zustimmt, zementiert sie, statt sie zu prüfen.

**Ablauf**

1. Zuerst die Frage nach dem Ob: Muss das überhaupt entschieden werden, und was passiert, wenn man nichts tut? „Nichts tun“ steht immer mit auf der Liste.
2. Für jede Option fragt der Agent, was die Person in einem Jahr daran bereuen könnte. Dazu ein kurzes Pre-Mortem: Angenommen, es ist schiefgegangen, warum?
3. Die Person hält ihre Neigung als Es-sei-denn-Satz fest: „Ich entscheide X, es sei denn …“. Eine eigene Empfehlung gibt der Agent nicht.
4. Am nächsten Morgen kommt per geplanter Aufgabe die gedrehte Fassung, und geprüft wird die Klausel, nicht die Neigung. Erst danach fällt die Entscheidung.

**Eigenheit, die gedrehte Morgen-Notiz:** Die gestrige Neigung bleibt verborgen. Stattdessen präsentiert der Agent das stärkste Argument der abgelehnten Option und die Frage, die gestern elegant umschifft wurde. Wer die Entscheidung danach immer noch will, hat sie verdient.

**Wann aktiv:** Entscheidungen, die sich schwer rückgängig machen lassen, etwa Jobwechsel, größere Anschaffungen oder Zusagen an andere. In der Harness: Architecture Decision Records, Dateien in /strategie und Pläne mit Migrationen oder Vertragsänderungen. Die Schwelle legt die Person selbst fest.

**Erfolgsmaß:** Ob über Nacht eine neue Erwägung formuliert wurde. Ob die Wahl kippt, ist kein Maß: Ein guter Prozess bestätigt manchmal die gestrige Neigung, und eine Kipp-Quote als Ziel würde den Agenten zum Anwalt der Gegenseite machen.

## Konzept 4: Nach der Entscheidung (schattenplan)

schattenplan hält die abgelehnte Option am Leben, nicht als Reue, sondern als Tür. Entscheidungswerkzeuge schließen Entscheidungen, und Organisationen hängen dann an festgeschriebenen Wegen, weil die Alternative tot ist. Reibung heißt hier nicht bremsen, sondern Rückkehrwege offenhalten.

**Ablauf**

1. Nach nacht-drueber wird die zweitbeste Option nicht verworfen. Sie bekommt eine beobachtbare Wiedereinstiegsbedingung, etwa „wenn Anbieter B SOC 2 hat“ oder „wenn das Team mehr als sechs Personen hat“.
2. Dazu kommen ein geschätzter Rückkehrpreis in Stunden und ein Verfallsdatum: Nach sechs Monaten wird der Schatten archiviert, außer man erneuert ihn.
3. Der Agent prüft die Bedingung monatlich oder bei passenden Ereignissen, knapp und ohne Vollanalyse.
4. Tritt sie ein, kommt eine Tür, kein Urteil: „Bedingung E2 ist eingetreten, die verworfene Option ist jetzt prüfbar, Rückkehr kostet etwa X Stunden.“ Wer sie öffnet, durchläuft zuerst einen Zyklus nacht-drueber.

**Eigenheit, die Klingel:** Der Schatten meldet sich nur, wenn seine Bedingung eintritt, nie aus Zweifel. Architektur-Reviews lesen dann nur die Schatten, die geklingelt haben, nicht alle Entscheidungen.

**Wann aktiv:** Jede Entscheidung, die nacht-drueber durchlaufen hat. In der Harness: Architecture Decision Records mit Alternativen sowie Anbieter- und Technologiewahl.

**Erfolgsmaß:** Die Zeit, bis eine Rückkehrmöglichkeit erkannt wird, und sinkende geschätzte Rückkehrkosten. Die Zahl der Kehrtwenden ist kein Maß, sie würde Wankelmut belohnen.

**Einordnung:** Realoptionen, Alternativen in Architecture Decision Records und umkehrbare Entscheidungen sind bekannt. Neu ist die aktiv gepflegte verworfene Option mit vorab festgelegten, beobachtbaren Bedingungen.

## Weitere Richtungen

Vier Skizzen ergänzen die Konzepte, alle noch ohne ausgearbeiteten Ablauf.

**sturer-bock:** Sprachmodelle geben bei Widerspruch oft sofort nach. sturer-bock vertritt eine begründete Gegenposition und legt vor dem Streit offen, was ihn umstimmen würde, etwa drei konkrete Bedingungen. Die Person gewinnt durch Erfüllen, nicht durch Ausdauer; alternativ übernimmt sie ausdrücklich die Verantwortung, dann räumt der Agent und protokolliert das.

**wo-irrt-er:** Vor einer substanziellen Antwort markiert die Person die Stelle, der sie am wenigsten traut. Der Abgleich mit tatsächlichen Fehlern aus Tests oder Quellen ergibt mit der Zeit eine persönliche Kurve, wie gut das eigene Misstrauen kalibriert ist. Das ist eine messbare Form von Urteilskraft, zuerst in Bereichen, in denen sich Fehler prüfen lassen.

**agent-ausfall-tag:** Geplante, begrenzte Tage ohne Agent, eine Art Chaos Engineering für die menschliche Schicht. Die Kennzahl für Organisationen lautet: Welcher Anteil der Arbeit übersteht einen Modellausfall?

**der-fremde:** Alle Harnesses verkaufen Gedächtnis, dieser Skill verkauft geplante Amnesie. Einmal im Monat erklärt die Person ein Projekt in höchstens fünf Sätzen einem Agenten ohne jeden Kontext. Er darf eine Frage stellen und rekonstruiert dann, was er verstanden hat und was er selbstsicher falsch annimmt.

Korrigieren ist verboten, ändern darf man nur die Beschreibung, und jeder Durchgang bringt einen neuen Fremden mit anderer Rolle. Maßstab ist, ob der Fremde den Hauptfehlerfall des Projekts vorhersagen kann; sagt er einen trivialen voraus, versteckt die Beschreibung den harten Teil.

## Der verrückte Skill: brieftaube

brieftaube beantwortet höchstens eine Frage pro Tag, und zwar erst am nächsten Morgen, als Brief. Dahinter steckt eine ernste Beobachtung: Viele Fragen lösen sich auf, sobald man sie sorgfältig aufschreibt.

- **Kleines Röllchen:** Ein Brief hat höchstens 150 Wörter und braucht trotzdem Anliegen, bisher Versuchtes und eine eigene Vermutung. Ist er länger, verweigert die Taube den Start: „Zu schwer für den Flug.“
- **Zustellung am Morgen:** Die Antwort kommt ebenfalls als Brief und endet immer mit einer Gegenfrage.
- **Rückruf:** Wer vor der Zustellung merkt, dass sich die Frage erledigt hat, ruft die Taube zurück. Der Zähler unterscheidet dabei zwei Fälle: gelöst oder nur weggedrückt.
- **Eigenheiten:** Sonntags fliegt sie nicht. Bei zu vielen Briefen in einer Woche wird sie müde und schreibt nur noch drei Sätze.
- **Wiederholungsdetektor:** Zurückgerufene Fragen werden nach Bedeutung gebündelt. Dieselbe Frage in Varianten über Monate deutet auf etwas hin, dem man ausweicht; der Monatsbrief spricht es behutsam an.
- **Nur lokal:** Kein Team-Dashboard, keine Auswertung für andere. Sonst wird der intimste Datensatz zum Überwachungsinstrument.

Das Korpus der zurückgerufenen Fragen ist das eigentliche Produkt, ein Datensatz, den nur dieses Design erzeugt. Schon das Kürzen auf 150 Wörter liefert oft die halbe Lösung. Technisch reichen geplante Aufgaben und eine Briefvorlage.

## Das Adoptionsproblem

Freiwillige Skills erreichen vor allem Menschen, die ohnehin reflektiert arbeiten, und die Anbieter bieten Bremsen als Modus an, nicht als Voreinstellung. Ihre Wettbewerbswährung sind Tempo, erledigte Aufgaben und Tokenverbrauch. Ein Produkt, das ungefragt bremst, verliert gegen das glattere.

Nach dem Kernbefund ist das kein Wertekonflikt, sondern ein Problem der zeitlichen Verteilung: Der Nutzen fällt später und oft bei anderen an. Die Hebel sind deshalb Stellschrauben desselben Problems.

- **Spiel statt Diät** senkt die Kosten im Moment. Skills, die nach Verzicht klingen, werden deinstalliert; solche, die wie Handwerk, Ritual oder Spiel wirken, werden weiterempfohlen.
- **Ort statt Willenskraft** bindet das Ich, das späten Nutzen gering schätzt. /essays erzwingt eigene-stimme, der Branch production erst-raten, /strategie nacht-drueber; einmal in Ruhe eingerichtet, wirkt das wie ein Ulysses-Vertrag.
- **Organisationen als Käufer** holen Nutzen, der bei anderen anfällt, ins eigene Budget. Wer Code, Verträge oder Bewertungen ausrollt, die im Ernstfall niemand mehr versteht, trägt ein Haftungsrisiko, und dafür lassen sich Budgets begründen.
- **Sichtbare Kennzahlen** machen späten Nutzen früh sichtbar. Das Messdesign ist deshalb kein Beiwerk, sondern der Mechanismus, der die Fehlanreize ausgleicht.

Spiel und Audit ziehen allerdings in verschiedene Richtungen. Vermutlich sind es zwei Produkte: ein spielerisches für Einzelne, verkauft als Entschleunigung, und Gegenakte mit übergabe-zeuge für Teams, verkauft als Härtung.

Der erste Pilot gehört deshalb in ein Team-Repository, nicht zu freiwillig Reflektierten. Gemessen werden die noch genutzten Tore in Woche 4, der Anteil nicht ritueller Antworten (blind bewertet) und das Ergebnis eines Ausfall-Tags in Woche 8.

Die ehrlichste Kennzahl der nächsten KI-Generation ist vielleicht nicht die Zahl gesparter Minuten, sondern die Antwort auf eine schlichte Frage: Was davon könnten wir noch, wenn das Modell morgen ausfällt?

## Quellen

- [skills.sh: Skills Leaderboard](https://skills.sh/)
- [skills.sh: mattpocock/skills](https://skills.sh/mattpocock/skills)
- [Skillselion: Top 100 Agent Skills, Stand 6. Dezember 2026](https://skillselion.com/leaderboard)
- [gradually.ai: AI harnesses compared, Popularitätsindex](https://www.gradually.ai/en/harnesses/)
- [skills.sh: socratic (neurofoo)](https://www.skills.sh/neurofoo/agent-skills/socratic)
- [ClawHub: Socrates](https://clawhub.ai/hongyi3/socrates)
- [OpenAI: Introducing study mode, 29. Juli 2025](https://openai.com/index/chatgpt-study-mode/)
- [Claude Code Docs: Output styles](https://code.claude.com/docs/en/output-styles)
- [Microsoft: Khan Academy and Microsoft partner (Khanmigo seit März 2023)](https://news.microsoft.com/source/features/ai/khan-academy-and-microsoft-partner-to-expand-access-to-ai-tools/)

**Literatur**

- Bjork, R. A. (1994): Memory and metamemory considerations in the training of human beings (wünschenswerte Erschwernisse)
- Kornell, N., Hays, M. J., Bjork, R. A. (2009): Unsuccessful retrieval attempts enhance subsequent learning
- Klein, G. (2007): Performing a Project Premortem, Harvard Business Review
- Elster, J. (1979): Ulysses and the Sirens
- Sharma, M. et al. (2023): Towards Understanding Sycophancy in Language Models
