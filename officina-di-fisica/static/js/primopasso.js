export const primiPassi = {
  C1: {
    title: "Un carrello prende velocità",
    prompt: "Su un binario rettilineo, la velocità di un carrello passa da +2 m/s a +8 m/s in 3 s. Quanto vale l’accelerazione media?",
    choices: [
      { text: "6 m/s²", why: "La velocità aumenta di 6 m/s. Dividi questa variazione per i secondi trascorsi.", ok: false },
      { text: "2 m/s²", why: "In 3 s la velocità aumenta di 6 m/s, in media di 2 m/s ogni secondo.", ok: true },
      { text: "5 m/s²", why: "La media dei due valori di velocità vale 5 m/s e ha ancora le unità di una velocità.", ok: false }
    ],
    explanation: [
      "Sottrai la velocità iniziale da quella finale. Ottieni 8 − 2 = 6 m/s.",
      "Dividi per la durata della misura. L’accelerazione media vale (6 m/s) / (3 s) = 2 m/s²."
    ],
    check: "Moltiplica 2 m/s² per 3 s e aggiungi i 2 m/s iniziali. Ritrovi 8 m/s.",
    retry: {
      prompt: "Sullo stesso binario la velocità passa da +9 m/s a +3 m/s in 2 s. Quanto vale l’accelerazione media, con il suo segno?",
      answer: -3, unit: "m/s²",
      solution: "La velocità diminuisce. La variazione è 3 − 9 = −6 m/s. Dividendo per 2 s ottieni −3 m/s²."
    }
  },
  C2: {
    title: "Due sonde sott’acqua",
    prompt: "Due sonde si trovano a 40 cm e 90 cm sotto la superficie dell’acqua ferma. Di quanto è maggiore la pressione sulla sonda più profonda? Usa densità 1000 kg/m³ e g = 10 m/s².",
    choices: [
      { text: "4 kPa", why: "È l’aumento di pressione dalla superficie alla prima sonda. Parti dalla prima sonda e scendi fino alla seconda.", ok: false },
      { text: "9 kPa", why: "Hai misurato l’aumento dalla superficie. Anche la sonda a 40 cm ha già acqua sopra di sé.", ok: false },
      { text: "5 kPa", why: "Le sonde sono separate da 50 cm in verticale. Mezzo metro d’acqua aggiunge 5 kPa.", ok: true }
    ],
    explanation: [
      "La pressione in superficie è comune alle due misure e si cancella nella differenza. Il dislivello è 90 − 40 = 50 cm, cioè 0,50 m.",
      "Moltiplica densità, accelerazione di gravità e dislivello. Ottieni 1000 × 10 × 0,50 = 5000 Pa, cioè 5 kPa."
    ],
    check: "Con questi dati un metro d’acqua aggiunge 10 kPa. Per mezzo metro il valore si dimezza.",
    retry: {
      prompt: "Sposta le sonde a 20 cm e 100 cm di profondità nella stessa acqua. Di quanto aumenta la pressione fra le due sonde?",
      answer: 8, unit: "kPa",
      solution: "Il dislivello è 80 cm, cioè 0,80 m. L’aumento vale 10 kPa per metro × 0,80 m = 8 kPa."
    }
  },
  C3: {
    title: "Acqua a due temperature",
    prompt: "Mescoli 100 g d’acqua a 20 °C e 300 g d’acqua a 60 °C. Il recipiente è isolato e assorbe calore trascurabile. Assumi calore specifico costante. Quale temperatura raggiunge la miscela?",
    choices: [
      { text: "50 °C", why: "L’acqua calda ha massa tripla. Si raffredda di 10 °C mentre l’altra si scalda di 30 °C.", ok: true },
      { text: "40 °C", why: "Questa media darebbe la temperatura finale se le due masse d’acqua fossero uguali.", ok: false },
      { text: "30 °C", why: "Questo valore si otterrebbe con 300 g d’acqua fredda e 100 g d’acqua calda. Controlla le masse.", ok: false }
    ],
    explanation: [
      "Il calore ceduto dall’acqua calda eguaglia quello assorbito dall’acqua fredda. Il calore specifico è uguale per entrambe le porzioni e si semplifica.",
      "Pesa ogni temperatura con la sua massa in grammi. La temperatura finale vale (100 × 20 + 300 × 60) / 400 = 50 °C."
    ],
    check: "Confronta massa per variazione di temperatura in valore assoluto. Ottieni 100 × 30 = 300 × 10.",
    retry: {
      prompt: "Nelle stesse condizioni mescoli 200 g d’acqua a 20 °C e 100 g a 80 °C. Qual è la temperatura finale?",
      answer: 40, unit: "°C",
      solution: "La massa totale è 300 g. La media pesata vale (200 × 20 + 100 × 80) / 300 = 40 °C."
    }
  },
  C4: {
    title: "Due resistenze in parallelo",
    prompt: "Colleghi due resistori da 6 Ω e 3 Ω in parallelo a un generatore ideale da 12 V. Quale corrente totale eroga il generatore?",
    choices: [
      { text: "2 A", why: "Questa è la corrente nel ramo da 6 Ω. Aggiungi quella che scorre nell’altro ramo.", ok: false },
      { text: "6 A", why: "Il generatore alimenta entrambi i rami e fornisce 2 A + 4 A.", ok: true },
      { text: "4 A", why: "Questa è la corrente nel ramo da 3 Ω. Anche il ramo da 6 Ω assorbe corrente.", ok: false }
    ],
    explanation: [
      "In parallelo i resistori hanno gli stessi 12 V ai capi. Per la legge di Ohm dividi la tensione per ciascuna resistenza.",
      "Le correnti sono 12 V / 6 Ω = 2 A e 12 V / 3 Ω = 4 A. Al nodo la corrente totale si divide fra i due rami, quindi vale 6 A."
    ],
    check: "La resistenza equivalente vale 12 V / 6 A = 2 Ω. È minore di entrambe le resistenze, come ci si aspetta in parallelo.",
    retry: {
      prompt: "Sostituisci il resistore da 3 Ω con un altro da 6 Ω. Il generatore resta a 12 V. Quale corrente eroga ora?",
      answer: 4, unit: "A",
      solution: "Ciascun resistore da 6 Ω è percorso da 2 A. Il generatore fornisce in totale 2 A + 2 A = 4 A."
    }
  },
  C5: {
    title: "La nota più grave di una corda",
    prompt: "Una corda tesa lunga 2 m è fissa alle due estremità. Le onde viaggiano a 80 m/s. Qual è la frequenza fondamentale della corda?",
    choices: [
      { text: "40 Hz", why: "Hai usato 2 m come lunghezza d’onda. Nel modo fondamentale la corda contiene mezza lunghezza d’onda.", ok: false },
      { text: "80 Hz", why: "A 80 Hz la lunghezza d’onda sarebbe 1 m. Sulla corda starebbero quattro mezze onde.", ok: false },
      { text: "20 Hz", why: "La lunghezza d’onda è doppia rispetto alla corda. Dividendo 80 m/s per 4 m ottieni 20 Hz.", ok: true }
    ],
    explanation: [
      "Le estremità fisse restano ferme. Nel modo fondamentale la corda ha un solo ventre, al centro, e i due estremi sono nodi consecutivi.",
      "Fra due nodi consecutivi c’è mezza lunghezza d’onda. La lunghezza d’onda è quindi 4 m. La frequenza vale velocità divisa per lunghezza d’onda, cioè 20 Hz."
    ],
    check: "Un impulso impiega 4 m / (80 m/s) = 0,05 s per andare e tornare. Questo tempo coincide con il periodo fondamentale di 1/20 s.",
    retry: {
      prompt: "Riduci a 1 m la lunghezza della parte vibrante, sempre fissa agli estremi. La velocità resta 80 m/s. Quanto vale ora la frequenza fondamentale?",
      answer: 40, unit: "Hz",
      solution: "La lunghezza d’onda diventa 2 m. Dividendo 80 m/s per 2 m ottieni 40 Hz, il doppio di prima."
    }
  },
  C6: {
    title: "Il lavoro di una pompa",
    prompt: "In 5 s una pompa trasferisce 3 L d’acqua fra due vasche aperte, superando un dislivello di 2 m. Qual è la potenza media utile per il solo sollevamento? Usa 1 kg per litro e g = 10 m/s².",
    choices: [
      { text: "12 W", why: "La massa di 3 kg guadagna 60 J di energia potenziale in 5 s. Sono 12 J al secondo.", ok: true },
      { text: "60 W", why: "Il prodotto fra massa, gravità e dislivello dà 60 J. Per trovare la potenza occorre ancora dividere per il tempo.", ok: false },
      { text: "6 W", why: "Questo risultato corrisponde a un dislivello di 1 m. Ogni litro sale di 2 m.", ok: false }
    ],
    explanation: [
      "Tre litri d’acqua hanno massa 3 kg. Moltiplica la massa per g e per il dislivello. L’energia potenziale aumenta di 3 × 10 × 2 = 60 J.",
      "La potenza media utile è l’energia guadagnata dall’acqua divisa per il tempo. Ottieni 60 J / 5 s = 12 W."
    ],
    check: "Ogni secondo salgono in media 0,6 kg. A ogni chilogrammo servono 20 J, quindi in un secondo servono 12 J.",
    retry: {
      prompt: "La pompa solleva 2 L d’acqua di 3 m in 10 s. Con gli stessi valori di densità e gravità, qual è la potenza media utile per il sollevamento?",
      answer: 6, unit: "W",
      solution: "La massa è 2 kg e l’energia aumenta di 2 × 10 × 3 = 60 J. In 10 s la potenza media utile vale 6 W."
    }
  }
}
