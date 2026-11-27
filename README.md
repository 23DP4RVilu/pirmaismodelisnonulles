# Pirmais modelis no nulles

Dati ir profesionālu Counter-Strike: Global Offensive (CS:GO) spēļu datu kopa no HLTV.org. Modelis mēģina prognozēt, vai spēli uzvarēs "pirmā" tabulā norādītā komanda, un tiek salīdzināts ar vienkāršu "bāzes līniju" (vienmēr minēt visbiežāko atbildi).

## Ko projekts dara

1. "01_tirisana.py" nolasa neapstrādāto failu "dati/cs_hltv_data.csv", iztīra to (teksts "Unranked" rank kolonnās, dublikāti, nederīgas vērtības u.c.), izdrukā, cik rindu bija sākumā, cik izmestas katra iemesla dēļ un cik palika, un saglabā rezultātu failā "tirs.csv". Oriģinālais fails netiek mainīts.
2. "02_modelis.py" nolasa "tirs.csv", sadala datus 80 % treniņam un 20 % testam, apmāca "RandomForestClassifier", izdrukā modeļa precizitāti blakus bāzes līnijai, divas vissvarīgākās kolonnas un dažas modeļa kļūdas.
3. "rezultati.md" apraksta rezultātus un atbild uz uzdevuma jautājumiem.

## Kā palaist

1. Uzstādi python 3 (testēts ar python 3.14.10).
2. Uzstādi bibliotēkas:

   ```
   pip install pandas scikit-learn
   ```

3. Lejupielādē datu kopu no kaggle.com (vajadzīgs bezmaksas konts). Saite ir failā "dati/AVOTS.txt". Failu "cs_hltv_data.csv" ieliec mapē "dati/" neizmainītu.
4. Palaid datu tīrīšanu:

   ```
   python 01_tirisana.py
   ```

5. Palaid modeli:

   ```
   python 02_modelis.py
   ```

## Nepieciešamās python bibliotēkas

- "pandas" priekš darbu ar tabulām
- "scikit-learn" priekš modeli, datu sadalīšanu un precizitātes mērīšanu

