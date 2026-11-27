import sys
from pathlib import Path

import pandas as pd
from sklearn.dummy import DummyClassifier
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score
from sklearn.model_selection import train_test_split

BASE = Path(__file__).resolve().parent
TIRAIS_FAILS = BASE / "tirs.csv"

if not TIRAIS_FAILS.exists():
    sys.exit("Nav atrasts tirs.csv. Vispirms palaid: python 01_tirisana.py")

df = pd.read_csv(TIRAIS_FAILS)

#so prognozē un pēc kā
MERKIS = "first_team_won"   # 1 = uzvarēja pirmā komanda, 0 = uzvarēja otrā komanda
PAZIMES = ["first_rank", "second_rank", "first_pick_by_first_team", "year"]

X = df[PAZIMES]   #ieejas dati modelim
y = df[MERKIS]    #pareizā atbilde

print(f"Dati: {len(df)} rindas. Mērķis: {MERKIS}. Pazīmes: {PAZIMES}")
print(f"Pirmā komanda uzvarēja {y.mean() * 100:.1f} % spēļu.")

#sadala datus 80 % treniņam 20 % testam
#random_state=42 nodrošina, ka sadalījums katru reizi ir vienāds, stratify=y saglabā uzvaru un zaudējumu proporciju abās daļās.
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42, stratify=y
)
print(f"Treniņa rindas: {len(X_train)}, testa rindas: {len(X_test)}")

#bāzes līnija kas vienmēr prognozē visbiežāko atbildi
baseline = DummyClassifier(strategy="most_frequent")
baseline.fit(X_train, y_train)
baseline_acc = accuracy_score(y_test, baseline.predict(X_test))
biezaka_klase = baseline.predict(X_test)[0]

#random forest modelis
#max_depth=4 ierobežo katra koka dziļumu, lai modelis nekļūtu pārāk sarežģīts un pārāk pielāgots treniņa datiem
model = RandomForestClassifier(n_estimators=200, max_depth=4, random_state=42)
model.fit(X_train, y_train)
prognoze = model.predict(X_test)
model_acc = accuracy_score(y_test, prognoze)

#modelis un bāzes līnija blakus
starpiba = (model_acc - baseline_acc) * 100 
kluda = 1.96 * (model_acc * (1 - model_acc) / len(y_test)) ** 0.5 * 100
print()
print("-----------------------------------------------------------------")
print("REZULTĀTI TESTA DATOS")
print("-----------------------------------------------------------------")
print(f"Modelis (Random Forest):{model_acc:.3f}({model_acc * 100:.1f} %)")
print(f"Bāzes līnija (vienmēr prognozē {biezaka_klase}):{baseline_acc:.3f}({baseline_acc * 100:.1f} %)")
print(f"Starpība: {starpiba:+.1f} procentpunkti (aptuvena kļūdas robeža ±{kluda:.1f} procentpuntki)")

if starpiba <= 0:
    print("SECINĀJUMS: modelis NEPĀRSPĒJ bāzes līniju. Tas ir derīgs rezultāts, bet jāsaka skaidri: modelis nav labāks par vienkāršu minēšanu.")
elif starpiba <= kluda:
    print("SECINĀJUMS: modelis nedaudz pārspēj bāzes līniju, bet starpība ir mazāka par kļūdas robežu, tāpēc to nevar droši uzskatīt par īstu uzlabojumu.")
else:
    print("SECINĀJUMS: modelis pārspēj bāzes līniju, un starpība ir lielāka par kļūdas robežu, tātad tā visticamāk nav nejaušība.")

#kuras kolonnas modelim bija vissvarīgākās
vaznibas = pd.Series(model.feature_importances_, index=PAZIMES).sort_values(ascending=False)
print()
print("KOLONNU SVARĪGUMS (cik daudz katra kolonna palīdzēja kokiem pieņemt lēmumus)")
for kolonna, vertiba in vaznibas.items():
    print(f"  {kolonna:<26} {vertiba * 100:5.1f} %")
top2 = list(vaznibas.index[:2])
print(f"Divas vissvarīgākās kolonnas: {top2[0]} un {top2[1]}")

#kļūdas rindas kurās modelis bija visdrošāks, bet kļūdījās
#pārliecība ir lielākā varbūtība, ko modelis piešķīra kādai no abām atbildēm.
testa_tabula = df.loc[X_test.index].copy()
testa_tabula["prognoze"] = prognoze
testa_tabula["parliecibas"] = model.predict_proba(X_test).max(axis=1)
kludas = testa_tabula[testa_tabula["prognoze"] != testa_tabula[MERKIS]]
kludas = kludas.sort_values("parliecibas", ascending=False)

print()
print(f"Modelis kļūdījās {len(kludas)} no {len(testa_tabula)} testa rindām. Piecas kļūdas ar lielāko pārliecību:")
for _, r in kludas.head(5).iterrows():
    print(f"{str(r['date'])[:10]}  {r['first_team']} (#{r['first_rank']}) pret {r['second_team']} (#{r['second_rank']})"
          f"patiesība: {r[MERKIS]}, modelis teica: {r['prognoze']} ({r['parliecibas'] * 100:.0f} % pārliecība)")
    print(f"{r['url']}")