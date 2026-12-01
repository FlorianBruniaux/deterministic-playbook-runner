# Perplexity prompt: alternatives to Deterministic Playbook Runner

Copy the prompt below into Perplexity Research. Refresh the date when reusing it.

```text
Recherche en français, à jour au 1er décembre 2026. Je cherche des projets open source et des papiers pour transformer un playbook Markdown en workflow exécutable dont on puisse vérifier les étapes, même si le LLM tente de contourner la procédure.

Projet de référence :
https://github.com/FlorianBruniaux/deterministic-playbook-runner

Lis son README et sa documentation de sécurité avant de comparer. DPR est un prototype Python pour fichiers locaux sur macOS. Un contrat Markdown structuré devient un plan fermé, approuvé par hash. Un contrôleur autorise les étapes. Un broker exécute les opérations, contrôle leurs effets et émet des reçus HMAC liés au run et à l'entrée. Le worker confiné ne possède ni la clé ni le droit d'écrire les preuves. Un vérificateur contrôle le résultat. La prose libre produit actuellement un brouillon UNRESOLVED à compléter et relire. Le projet ne garantit pas la fidélité sémantique d'une traduction automatique.

Question : quelles briques existantes peut-on réutiliser pour passer d'un playbook à un contrat exécutable validé, sans recoder un runner pour chaque procédure ? Quelle part exige encore des opérations, des postconditions et des règles de reprise codées à la main ?

Sépare impérativement ces propriétés :
1. Fidélité de traduction du texte vers le contrat, ambiguïtés et validation humaine ou formelle.
2. Ordre, conditions et transitions imposés par du code extérieur au LLM.
3. Exécution réelle et contrôles métier observés indépendamment du worker.
4. Authenticité des preuves, protection des clés et du vérificateur, liaison au run et à l'entrée, refus du rejeu.
5. Reprise après crash, effets incertains, idempotence et limites du exactly-once.

Explore les compilateurs de skills/runbooks, DSL, machines à états, moteurs de workflow durables, brokers de capacités, attestations de processus et travaux de vérification. Vérifie notamment Calcifier, SLC + Playbook, SOPkit, Devkit, FlowForge, Sanna, in-toto et Temporal, puis cherche d'autres candidats sans te limiter à cette liste. Distingue produit exécutable, bibliothèque, papier, tutoriel et catalogue de liens.

Pour chaque candidat retenu, donne le dépôt ou papier exact, la licence, l'activité récente vérifiée, le format d'entrée et l'artefact exécutable produit. Cite les fichiers, fonctions, tests ou sections officielles qui montrent le mécanisme. Précise qui contrôle les effets, l'état, les clés et le verdict. Cherche les fallbacks vers un agent libre, les gates optionnels et les chemins qui autorisent l'avancement sur une simple déclaration de succès.

Utilise ce scénario comparatif : snapshot d'un CSV de factures → validation → déduplication des factures payées → somme → décision conditionnelle → rapport. L'entrée comporte F002 deux fois. Une variante donne deux montants contradictoires pour F002 et doit échouer à la validation avant la normalisation.

Examine ces contournements : sauter la validation, demander une étape hors ordre, fournir un faux résultat cohérent, réutiliser de vrais reçus d'un ancien run, changer l'entrée, appeler un oracle de signature, altérer une sortie, rendre le stockage des preuves indisponible, puis interrompre le processus entre effet et reçu. Distingue test publié, observation de code, promesse du README et NON VÉRIFIÉ. Ne prétends pas avoir exécuté un test que tu n'as pas lancé.

Rends une shortlist de 8 à 12 candidats avec sources primaires, les 3 plus proches à qualifier, les faux équivalents, les papiers pertinents et une recommandation argumentée : réutiliser un projet, combiner des briques ou garder un moteur minimal maison. Indique ce qu'on gagne et ce qu'on doit encore développer.

Un journal, un hash, une signature ou une machine à états ne suffisent pas à prouver qu'un effet métier a eu lieu. Un appel de commande réussi ne prouve pas sa postcondition. Un compilateur LLM n'est pas une preuve d'équivalence avec la prose. Ne présume ni qu'une garantie universelle à 100 % existe, ni que tout doit être recodé. Explicite les hypothèses, les limites et les informations manquantes. Donne des liens directs vérifiables et la date de consultation, sans inventer de métriques.
```
