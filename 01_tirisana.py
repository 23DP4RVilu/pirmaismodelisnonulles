import sys
from pathlib import Path

import pandas as pd

BASE = Path(__file__).resolve().parent
SAKUMA_FAILS = BASE / "dati" / "cs_hltv_data.csv" 
TIRAIS_FAILS = BASE / "tirs.csv"

if not SAKUMA_FAILS.exists():
    sys.exit(f"Nav atrasts fails {SAKUMA_FAILS}\n"
             "Lejupielādē datu kopu (skaties README.md) un ieliec to mapē dati/.")

df = pd.read_csv(SAKUMA_FAILS)
sakuma_rindas = len(df)
sakuma_kolonnas = df.shape[1]
izmesti = {}

print(f"Nolasīts: {SAKUMA_FAILS.name} ({sakuma_rindas} rindas, {sakuma_kolonnas} kolonnas)")

#atstāj tikai kolonnas, kas ir zināmas pirms spēles sākuma un mērķi first_team_won, jo failā ir ap 157 kolonnu, kas var saturēt gala rezultātu un izpaust atbildi modelim.
vajadzigas = [
    "date", "first_team", "second_team",
    "first_team_world_rank_#", "second_team_world_rank_#",
    "first_pick_by_first_team", "first_team_won", "url",
]
trukst = [k for k in vajadzigas if k not in df.columns]
if trukst:
    sys.exit(f"Failā nav kolonnu: {trukst}\nFaila kolonnas ir: {list(df.columns)}")
df = df[vajadzigas].copy()

#saīsina rank kolonnu nosaukumus, jo oriģinālie nosaukumi ir gari un satur simbolu "#"
df = df.rename(columns={
    "first_team_world_rank_#": "first_rank",
    "second_team_world_rank_#": "second_rank",
})

#izmet dublikātus pēc spēles saites (url), jo divas rindas ar vienu saiti ir viena un tā pati spēle, kas ierakstīta divreiz.
pirms = len(df)
df = df.drop_duplicates(subset="url", keep="first")
izmesti["Dublikāti (tā pati spēle divreiz)"] = pirms - len(df)

#pārvērš datuma tekstu par īstu datumu un izmet rindas, kur to nevar izdarīt, jo CSV failā datums ir tikai teksts, pēc kura nevar droši kārtot un no kura nevar izgūt gadu
df["date"] = pd.to_datetime(df["date"], errors="coerce")
pirms = len(df)
df = df.dropna(subset=["date"])
izmesti["Nederīgs datums"] = pirms - len(df)

#pārvērš rank kolonas par skaitļiem, jo blakus skaitļiem tajās ir teksts "Unranked" (komanda bez HLTV rank)
for kol in ["first_rank", "second_rank"]:
    nav_skaitlis = pd.to_numeric(df[kol], errors="coerce").isna()
    print(f"  Ne-skaitliskās vērtības kolonnā {kol}: {df.loc[nav_skaitlis, kol].value_counts(dropna=False).to_dict()}")
    df[kol] = pd.to_numeric(df[kol], errors="coerce")

#izmet rindas, kur kādai komandai nav skaitlisks rank, jo modelis nevar rēķināt ar tekstu "Unranked" un mēs nezinām, kurā vietā komanda patiesībā bija
pirms = len(df)
df = df.dropna(subset=["first_rank", "second_rank"])
izmesti["Nav skaitliska rank (\"Unranked\")"] = pirms - len(df)

#pārvērš 0/1 kolonnas par skaitļiem un izmet rindas, kur trūkst mērķa first_team_won vai pazīmes first_pick_by_first_team
for kol in ["first_team_won", "first_pick_by_first_team"]:
    df[kol] = pd.to_numeric(df[kol], errors="coerce")
pirms = len(df)
df = df.dropna(subset=["first_team_won", "first_pick_by_first_team"])
izmesti["Trūkst mērķa vai first_pick vērtības"] = pirms - len(df)

#izmet rindas ar neiespējamu rank(mazāku par 1) vai mērķi, kas nav 0 vai 1, jo rank nummurs sākas ar 1, bet first_team_won drīkst būt tikai 0 vai 1
slikts_rank = (df["first_rank"] < 1) | (df["second_rank"] < 1)
izmesti["Neiespējams rank (< 1)"] = int(slikts_rank.sum())
df = df[~slikts_rank]
slikts_merkis = ~df["first_team_won"].isin([0, 1])
izmesti["Mērķis nav 0 vai 1"] = int(slikts_merkis.sum())
df = df[~slikts_merkis]

#pārvērš ranka un 0/1 kolonnas par veseliem skaitļiem, jo pēc pārvēršanas ar to_numeric rank var izskatīties kā 28.0, bet rank numurs un 0/1 karodziņš ir veseli skaitļi
for kol in ["first_rank", "second_rank", "first_pick_by_first_team", "first_team_won"]:
    df[kol] = df[kol].astype(int)

#kārto spēles pēc datuma no vecākās uz jaunāko, jo oriģinālais fails sākas ar jaunākajām spēlēm un beidzas ar vecākajām
df = df.sort_values("date").reset_index(drop=True)

#izveido jaunu kolonnu year no datuma, jo modelis nevar strādāt ar datumu kā tekstu, bet gads ir vienkāršs skaitlis ar kuru var pārbaudīt vai rezultāti laika gaitā mainās
df["year"] = df["date"].dt.year


beigu_rindas = len(df)
print("-----------------------------------------------------------------")
print("TĪRĪŠANAS KOPSAVILKUMS")
print("-----------------------------------------------------------------")
print(f"Rindu skaits sākumā:   {sakuma_rindas}")
for iemesls, skaits in izmesti.items():
    print(f"  izmestas - {iemesls}: {skaits}")
print(f"Kopā izmestas:         {sum(izmesti.values())}")
print(f"Rindu skaits beigās:   {beigu_rindas}")
print(f"Kolonnu skaits:        {sakuma_kolonnas} -> {df.shape[1]}")

#pārbaude lai sākuma rindas mīnus izmestās rindas sakrīt ar beigu rindām.
assert sakuma_rindas - sum(izmesti.values()) == beigu_rindas, "Rindu skaits nesakrīt!"

df.to_csv(TIRAIS_FAILS, index=False)
print(f"Saglabāts: {TIRAIS_FAILS.name}")