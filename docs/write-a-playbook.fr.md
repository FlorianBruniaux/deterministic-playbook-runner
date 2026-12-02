# Écrire son premier playbook avec Claude

Un playbook DPR est un Markdown contenant des blocs JSON. Claude peut les proposer. L'opérateur relit leur correspondance avec sa procédure avant de les approuver. Le runner exécute ensuite ce contrat avec les opérations déjà implémentées.

```mermaid
flowchart TD
    A[Procédure et exemple d'entrée] --> B[Claude propose le Markdown et son tableau de correspondance]
    B --> C{Obligations représentables et compilation réussie ?}
    C -->|Non| D[UNRESOLVED : préciser la procédure ou développer une primitive séparément]
    C -->|Oui| E[Revue humaine du contrat et des attendus]
    E --> F[Approbation de cette version]
    F --> G[Runner : ordre, effets contrôlés et reçus]
    G --> H[Vérification des résultats et des reçus]
```

Avant de rédiger, lire le [guide de choix](when-to-use.fr.md). Un script ou une CI
existante peut suffire. Vérifier ce que chaque opération prouve et laisser les
obligations absentes `UNRESOLVED`. Si DPR n'ajoute aucune protection utile,
le parcours s'arrête au verdict justifié, sans brouillon ni compilation, sauf
demande explicite d'un essai pédagogique.

## 1. Partir d'une procédure concrète

Le [texte source fourni](../examples/document-source.fr.md) demande de copier un document, mesurer ses octets, créer une notice à partir de quatre octets et écrire un rapport. L'entrée [document.txt](../examples/document.txt) fait six octets. [tiny.txt](../examples/tiny.txt) en fait un.

Pour sa propre procédure, fournir les entrées, les sorties attendues et les cas qui doivent arrêter le traitement. « Vérifie que tout va bien » ne définit pas un contrôle. « Le fichier contient au moins quatre octets » en définit un. Ne pas fournir de secrets ou de données de production pour cet essai.

## 2. Demander le brouillon à Claude

Ouvrir une nouvelle session Claude Code **à la racine du clone DPR**. Le dépôt fournit `CLAUDE.md` et le skill `/dpr`. Dans Claude, saisir :

```text
/dpr Aide-moi à structurer examples/document-source.fr.md avec examples/document.txt comme entrée d'exemple. Écris un brouillon et le tableau de correspondance dans un nouveau dossier drafts/. Compile seulement. Arrête-toi avant toute approbation ou exécution.
```

Pour utiliser sa propre procédure, copier le [prompt complet](../prompts/structure-playbook.fr.md) et remplacer ses chemins d'entrée. Avec Codex, appeler `$dpr` dans une nouvelle session à la racine du dépôt. Si le client ne découvre pas le skill, lui demander explicitement de lire `.agents/skills/dpr/SKILL.md`, puis lui donner le même prompt.

Claude doit produire :

- `playbook.md`, le contrat proposé.
- `review.md`, une ligne par obligation source, sa correspondance et les points non résolus.
- La sortie réelle de compilation, ou `NON TESTÉ` si la commande n'a pas tourné.

Si une obligation demande AWS ou une autre opération absente, Claude doit la conserver avec `action: UNRESOLVED`. Ce brouillon ne compile pas. Une déclaration JSON de succès ne remplace pas l'effet demandé.

## 3. Lire les blocs structurés

L'[exemple commenté complet](../examples/document.fr.md) contient quatre étapes. Son premier bloc déclare leur ordre :

```json
{"schema":1,"id":"document-fr","steps":["D01","D02","D03","D04"]}
```

Chaque titre `## D01 ...` possède exactement un bloc `dpr-step`. Voici D02 :

````markdown
## D02 Mesurer les octets de la copie

```dpr-step
{"id":"D02","action":"files.digest@1","args":{"source":"document.snapshot.txt","target":"digest.json"}}
```
````

`id` relie le bloc à sa position. `action` nomme une opération du catalogue, avec sa version. `args` précise ses entrées et sorties. `when`, facultatif, décrit une condition fermée. Les phrases autour des blocs expliquent le contrat, elles ne sont pas exécutées.

Les contrôles existent dans DPR, ils ne sont pas générés par Claude :

| Obligation source | Étape et opération | Résultat et contrôle |
| --- | --- | --- |
| Copier sans modifier l'original | D01, `files.snapshot@1` | Copie identique aux octets d'entrée et SHA-256 recalculé. |
| Mesurer la copie | D02, `files.digest@1` | `digest.json` contient le SHA-256 et la taille en octets recalculés. |
| Créer la notice à partir de quatre octets | D03, `json.emit@1` avec `when` sur `bytes >= 4` | JSON exact si vrai. Fichier absent et reçu `NOT_APPLICABLE` si faux. |
| Rassembler les empreintes | D04, `files.report@1` | `bundle.json` référence les sorties précédentes et leurs empreintes recalculées. |

Une étape produit un reçu de début avant son effet puis un reçu de résultat contrôlé. D03 possède aussi ses deux reçus lorsque sa condition est fausse. Un échec arrête la progression. Ces règles viennent du moteur, pas d'une phrase libre dans le playbook.

## 4. Compiler sans approuver

Depuis la racine du dépôt, choisir le Python compatible selon [l'installation](installation.md). Les commandes suivantes utilisent l'exemple fourni. Pour relire une proposition de Claude, remplacer `DPR_SOURCE` par le chemin de son `playbook.md`.

```sh
DPR_PYTHON=/opt/homebrew/bin/python3
DPR_SOURCE=examples/document.fr.md
mkdir -p drafts
DPR_LESSON="$(mktemp -d "$PWD/drafts/lesson.XXXXXX")"
"$DPR_PYTHON" -m dpr compile "$DPR_SOURCE" > "$DPR_LESSON/plan.json"
cat "$DPR_LESSON/plan.json"
```

Si la compilation échoue, s'arrêter ici. Corriger la cause ou préciser la procédure. Ne retirer aucune obligation pour obtenir un succès. La compilation refuse les actions inconnues et les références en avant. Elle ne démontre pas que Claude a bien traduit la source.

## 5. Relire la correspondance avant d'autoriser

Comparer la source, `review.md` et les blocs JSON. Pour l'exemple : D02 doit compter les **octets**, D03 doit utiliser `gte` et `4`, et aucune consigne ne doit avoir disparu. Le tableau de Claude est une proposition à vérifier.

Vérifier ces attendus métier, indépendamment de ce qu'a proposé Claude :

| Entrée | Taille attendue | Notice attendue |
| --- | --- | --- |
| `document.txt` | 6 octets | Présente. |
| `tiny.txt` | 1 octet | Absente, étape D03 `NOT_APPLICABLE`. |
| Texte UTF-8 `éé` | 4 octets | Présente. |
| Texte ASCII `abc` | 3 octets | Absente. |

Un opérateur doit décider que le contrat correspond à son besoin. Extraire un hash ou obtenir une compilation verte ne remplace pas cette décision. Si Claude accompagne cette étape, lui donner l'accord pour la version et le hash relus. Il ne doit pas s'autoattribuer cet accord.

## 6. Approuver, exécuter et vérifier

**Après la revue et l'accord de l'opérateur**, continuer dans le même terminal :

```sh
DPR_PLAN_SHA="$("$DPR_PYTHON" -c 'import json,sys; print(json.load(open(sys.argv[1]))["plan_sha256"])' "$DPR_LESSON/plan.json")"
"$DPR_PYTHON" -m dpr approve "$DPR_SOURCE" --expect "$DPR_PLAN_SHA" > "$DPR_LESSON/approval.json"
DPR_APPROVAL="$("$DPR_PYTHON" -c 'import json,sys; print(json.load(open(sys.argv[1]))["approval"])' "$DPR_LESSON/approval.json")"
"$DPR_PYTHON" -m dpr run "$DPR_APPROVAL" examples/document.txt --run-dir "$DPR_LESSON/document" > "$DPR_LESSON/result.json"
cat "$DPR_LESSON/document/digest.json"
cat "$DPR_LESSON/document/notice.json"
DPR_RUN_ID="$("$DPR_PYTHON" -c 'import json,sys; print(json.load(open(sys.argv[1]))["run_id"])' "$DPR_LESSON/result.json")"
"$DPR_PYTHON" -m dpr verify "$DPR_APPROVAL" "$DPR_LESSON/document" --run-id "$DPR_RUN_ID" --input examples/document.txt
```

Attendus : `bytes` vaut 6, la notice contient `{"reason":"document has at least four bytes"}`, le verdict est `COMPLET` et `events.jsonl` contient huit reçus. Le run ID vient du lancement de confiance, pas du dossier de preuves qu'on tente d'authentifier.

Essayer la branche sans notice dans un **nouveau dossier de run** :

```sh
"$DPR_PYTHON" -m dpr run "$DPR_APPROVAL" examples/tiny.txt --run-dir "$DPR_LESSON/tiny" > "$DPR_LESSON/tiny-result.json"
test ! -e "$DPR_LESSON/tiny/notice.json"
DPR_TINY_RUN_ID="$("$DPR_PYTHON" -c 'import json,sys; print(json.load(open(sys.argv[1]))["run_id"])' "$DPR_LESSON/tiny-result.json")"
"$DPR_PYTHON" -m dpr verify "$DPR_APPROVAL" "$DPR_LESSON/tiny" --run-id "$DPR_TINY_RUN_ID" --input examples/tiny.txt
```

Attendus : un octet, aucune notice, huit reçus dont le résultat D03 `NOT_APPLICABLE`, et un verdict `COMPLET`. Le [parcours facture](getting-started.md) montre aussi comment détecter un résultat altéré.

## Ce que le harnais ajoute

`AGENTS.md` fixe le parcours de l'assistant dans ce dépôt. `CLAUDE.md` charge ces mêmes instructions. Le skill `/dpr` pour Claude et `$dpr` pour Codex donne les étapes de rédaction, de revue et de diagnostic. Sa source unique est `.agents/skills/dpr/SKILL.md`, projetée vers `.claude/skills/dpr`.

Ces fichiers n'installent aucun hook ou skill global et n'ajoutent pas de droits. Ils guident l'assistant d'aide à la rédaction, qui reste dans l'environnement de confiance de l'opérateur. Le confinement du worker et les contrôles du broker restent les protections exécutables de DPR. Le résultat ne prouve pas l'équivalence de n'importe quelle prose avec un contrat.
