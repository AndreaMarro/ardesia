"""Ricavi nominali e ore-persona di scenari esplicitamente ipotetici."""
from fractions import Fraction
import json
from math import ceil

formats = [
    ("A4_C2", 39, 570, 10), ("A4_C2_sensibilita", 45, 570, 10),
    ("B1_laboratorio_singolo_C1_C5", 19, 150, 10),
    ("C6_due_restituzioni", 29, 210, 15), ("C6_digitale", 15, 120, 8),
]

def value(number):
    return round(float(number), 2)

result = {}
for label, price, fixed, marginal in formats:
    rows = []
    for n in range(1, 7):
        hours = Fraction(fixed + n*marginal, 60)
        rows.append(dict(posti=n, minuti=fixed+n*marginal, ore=value(hours), euro=n*price,
                         euroOraLordi=value(n*price/hours)))
    floor = {str(r):ceil(Fraction(r*fixed,60*price-r*marginal)) for r in (20, 25)}
    result[label] = dict(euroPersona=price,minutiFissi=fixed,minutiPersona=marginal,
                         postiPerSogliaLordaEuroOra=floor, scenari=rows)
record = {"unita":"euro al partecipante e ore-persona del servizio, imposte e costi non detratti",
          "metodo":"I ricavi sono il prezzo per n. I minuti totali sommano il fisso e i minuti individuali per n. Le soglie 20 e 25 €/ora sono ipotesi decisionali.",
          "alternativeIncompatibili":True, "domandaOsservata":"nessun pagamento osservato, nessuna previsione di conversione", "formati":result,
          "sensibilitaA4Piena":{"prezzoPer25LordiOra": value(Fraction(25*630, 6*60)),
                                  "dueOreExtraLordiOra":value(Fraction(234*60,750)),
                                  "sediciOrePrelancioTutteImputateLordiOra":value(Fraction(234*60,1590))}}
assert result['A4_C2']['postiPerSogliaLordaEuroOra'] == {'20':6,'25':7}
assert result['A4_C2']['scenari'][5]['euroOraLordi'] == 22.29
assert result['B1_laboratorio_singolo_C1_C5']['scenari'][3]['euroOraLordi'] == 24
assert result['C6_due_restituzioni']['scenari'][3]['euroOraLordi'] == 25.78
assert result['C6_digitale']['scenari'][3]['euroOraLordi'] == 23.68
print(json.dumps(record, ensure_ascii=False, indent=2))
