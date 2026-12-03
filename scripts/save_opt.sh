#!/usr/bin/env bash
# Sichert den Optimierungsstand (OUT = Arbeitskopie des Branches ergebnisse-opt) als NEUEN Commit.
# Kein Force-Push: jeder Zwischenstand bleibt im Verlauf erhalten. Fehler beim Sichern brechen die Optimierung nicht ab.
set -u
D="${OUT:-results/opt}"
cd "$D" 2>/dev/null || { echo "Kein Ergebnisordner $D"; exit 0; }
git add -A
if git diff --cached --quiet 2>/dev/null; then
  echo "Nichts Neues zu sichern"
  exit 0
fi
git commit -q -m "Optimierung $(date -u +%FT%H:%M) [skip ci]"
for i in 1 2 3 4; do
  if git push -q origin HEAD:refs/heads/ergebnisse-opt; then
    echo "Gesichert $(date -u +%FT%H:%M)"
    exit 0
  fi
  sleep $((i * 5))
done
echo "Sichern fehlgeschlagen; nächster Versuch beim nächsten Sicherungszeitpunkt" >&2
exit 0
