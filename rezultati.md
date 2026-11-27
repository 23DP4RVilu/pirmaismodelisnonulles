# Rezultāti: CS:GO spēļu uzvarētāja prognoze

## 1. Kas ir šie dati un no kurienes tie nāk?

Dati ir professionālu Counter-Strike: Global Offensive (CS:GO, tagad Counter-Strike 2) spēļu tabula. Katra rinda ir vien asavstarpēja spēle starp 2 komandām. Dati sākotnēji nāk no HLTV.org, kas ir galvenā profesionālā Counter-Strike statistikas vietne, un Kaggle lietotājs viniciusromanosilva tos ir sakopojis failā "cs_hltv_data.csv". Es failu lejupielādēju 24/11/2026 no Kaggle (saite un licence ir failā "dati/AVOTS.txt").

Failā ir 157 kolonnas un 3490 rindas. Modelim izmantoju tikai tās kolonnas, kas ir zināmas pirms spēles sākuma: 
Abu komandu HLTV rank numuru ("first_rank", "second_rank"), kuru karti izvēlējās pirmā komanda "first_pick_by_first_team" un gads ("year"). Prognozējamā kolonna ir "first_team_won" (1 = uzvarēja pirmā komanda, 0 = uzvarēja otrā). Kolonnas ar gala rezultātu (piemēram, "first_team_total_score" vai "first_team_won") apzināti neizmantoju, jo tās jau pasaka atbildi.

## 2. Kas ar datiem bija nepareizi un ko ar tiem izdarīju?

Sākumā bija 3490 rindas, beigās palika 3444 rindas; kopā izmestas 46 rindas.

| Problēma | Ko izdarīju |
|---|---|
| Rank kolonnās blakus skaitļiem ir teksts "Unranked", tāpēc kolonnas bija teksta tipa | pārvērsu par skaitļiem; rindas ar "Unranked" izmetu |
| Dublikāti (viena spēle divreiz, pēc "url") | atstāju tikai pirmo |
| Nederīgs datums | izmetu |
| Trūkst "first_team_won" vai "first_pick_by_first_team" | izmetu|
| Neiespējams rank (< 1) vai mērķis, kas nav 0 vai 1 | izmetu |
| Liekā kolonna "Unnamed: 0" un kolonnas ar gala rezultātu | neiekļāvu tīrajā fail |

## 3. Ko modelis prognozē un cik labi?

Modelis (Random Forestjeb daudz lēmumu koku, kas balso) prognozē, vai spēli uzvarēs pirmā komanda. Apmācīju to uz 80 % datu (2755 rindas) un pārbaudīju uz 20 % (689 rindas), ko modelis iepriekš nebija redzējis.

| | Precizitāte testa datos |
|---|---|
| Modelis | 64.6% |
| Bāzes līnija (vienmēr prognozē visbiežāko atbildi 1) | 57.2% |
| Starpība | +7.4 procentpunkti (kļūdas robeža +- 3.6 procentpunkti) |

Secinjājums, modelis pārspēj bāzes līniju par 7,4 procentpunktiem (64,6 % pret 57,2 %). Starpība ir aptuveni divreiz lielāka par kļūdas robežu (+-3,6 procentpunkti), tāpēc modelis skaidri pārspēj minēšanu un tā visticamāk nav nejaušība. Tomēr uzlabojums ir mērens: modelis joprojām kļūdās aptuvein trešdaļā spēļu (244 no 689), tāpēc tas nav drošs prognozetājs.

## 4. Kuras divas kolonnas izrādījās svarīgākās un vai tas ir loģiski?

Svarīgākās kolonnas ir "second_rank" (47.2%) un "first_rank" (45.8%).

Tas ir loģiski, jo HLTV rank numurs ir komandas spēka mērs (1 = labākā komanda), un stiprāka komanda parasti uzvar biežāk. Pārējām kolonnām ("first_pick_by_first_team", "year") svarīgums ir daudz mazāks, kas arī ir saprotami, jo tās neko tiešu nesaka par komandu spēku.

## 5. Viena konkrēta rinda, kurā modelis kļūdās

| Lauks | Vērtība |
|---|---|
| Datums | 17/09/2019 |
| Spēle | AVANGAR (#4) pret Illuminar (#69) |
| Kas notika patiesībā | Illuminar uzvarēja |
| Ko prognozēja modelis | AVANGAR uzvarēs  ar 87% pārliecību |
| Saite uz spēli | https://www.hltv.org/matches/2336178/avangar-vs-illuminar-european-champions-cup |

Modelis redzēja tikai rank numurus. AVANGAR bija #4, bet Illuminar #69, tāpēc modelis ar 87 % pārliecību paredzēja AVANGAR uzvaru. Patiesībā AVANGAR zaudēja ar 0:2 Illuminar labā (Inferno 9:16 un Vertigo 13:16). AVANGAR zaudēja pat uz Inferno, ko pati izvēlējās, un to zaudēja ar lielāku atšķirību, bet Vertigo bija tuvāk. Tas liecina, ka rank numurs neparāda, cik labi komanda tajā dienā spēlē konkrētajās kartēs. Modelis nezina arī to, ka šī bija izslēgšanas spēle A grupā, kurā zaudētājs izkrīt, un šādās spēlēs rezultāts var būt mazāk paredzams, jo "best-of-3" spēlēs ar nelielām atšķirībām var izšķirt visu spēli, tāpēc arī spēcīgās komandas var zaudēt.

## 6. Ko ar šo modeli NEDRĪKST darīt?

Modeli nedrīkst izmantot, lai azartspēļu vietnēs liktu naudu uz reālām CS spēlēm. Iemesli:

1. Modelis zina tikai rank numurus, gadu un kura komanda izvēlējās kuru karti pirmo "first_pick_by_first_team", bet nezina komandu formu, sastāva maiņas, kartes un daudz citu.
2. Tā precizitāte (64.6%*) ir tālu no drošas, un bukmekeri jau ņem vērā daudz vairāk informācijas un savos koeficientos iekļauj savu maržu.
3. Dati ir no CS:GO laikmeta spēlēm (tikai no 16/12/2017 līdz 02/06/2021), bet spēle ir nomainīta uz CS2, tāpēc modelis var neatbilst mūsdienu spēlēm.

## Pašvērtējums

- Kas izdevās: Izdevās iztīrīt datus un apmācīt modeli
- Kas neizdevās: Modelis kļūdījās aptuveni aptuveni trešdaļu spēļu, un python atjaunināšana aizņēma ilgāk nekā gaidīju.
- Ko nākamreiz darītu citādi: Izvēlētos cerams mūsdienīgāku datu kopu. Sāktu darbu ātrāk.
