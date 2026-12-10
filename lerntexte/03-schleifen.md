# Schleifen: for und while

## for-Schleife
`for` läuft über die Elemente einer Folge, z. B. einer Liste oder eines Bereichs: `for i in range(5):` liefert 0, 1, 2, 3, 4. `range(start, stop, schritt)` – der stop-Wert ist NICHT enthalten. Nimm `for`, wenn die Anzahl der Durchläufe vorher feststeht oder man über eine Sammlung läuft.

## while-Schleife
`while bedingung:` wiederholt, solange die Bedingung wahr ist. Nimm `while`, wenn vorher nicht klar ist, wie oft (z. B. „frage, bis die Eingabe gültig ist“). Vergisst man, die Bedingung im Rumpf zu ändern, entsteht eine Endlosschleife.

## break und continue
`break` beendet die Schleife sofort. `continue` überspringt den Rest des aktuellen Durchlaufs und macht mit dem nächsten weiter.

## enumerate
`for nummer, name in enumerate(namen, 1):` liefert Zähler und Element zugleich – besser als `range(len(namen))`.
