# Deterministic Playbook Runner

[English README](README.md)

DPR exécute un Markdown approuvé, conserve les reçus et vérifie les résultats.
Les playbooks partagent un moteur Python et un catalogue d'opérations.

**Alpha : fichiers locaux sur macOS, contrat structuré.** La prose libre donne
un brouillon `UNRESOLVED` à compléter et relire. Le LLM est optionnel, sans
autorité sur le verdict.

![Un contrat approuvé passe par un broker protégé, puis un vérificateur contrôle les sorties et les reçus.](docs/assets/dpr-overview.fr.png)

## Choisir DPR ou garder son script

DPR peut servir lorsqu'un worker confiné doit suivre un contrat local approuvé
sans fournir lui-même ses preuves. Garder un script de confiance ou une CI qui
réalise déjà les contrôles nécessaires. Le [guide de choix](docs/when-to-use.fr.md)
explique aussi pourquoi une déclaration signée ne prouve pas qu'un test a tourné.

Le [troisième exemple](docs/records-example.md) conserve deux fiches actives du
même groupe et totalise cinq unités, sans modifier le moteur. Le parcours
fournit les commandes complètes. Sans fiche active, ce contrat termine aussi
`COMPLET`, avec un total nul : il n'impose pas de minimum métier.

## Compiler un playbook

Depuis la racine du dépôt, avec Python Homebrew 3.11+ sur Apple Silicon :

```sh
DPR_PYTHON=/opt/homebrew/bin/python3
"$DPR_PYTHON" -m dpr compile examples/invoices.md
```

La politique testée demande Seatbelt et Homebrew sous `/opt/homebrew`. Sans
confinement, le worker est refusé. Suivre [le parcours guidé](docs/getting-started.md)
pour approuver, exécuter et vérifier sans LLM.

## Faire écrire le playbook par Claude

Ouvrir Claude Code dans le clone et appeler `/dpr`. Le [parcours en français](docs/write-a-playbook.fr.md) montre chaque étape, avec un [prompt à copier](prompts/structure-playbook.fr.md) et un [contrat commenté](examples/document.fr.md). Codex partage le même skill via `$dpr`.

L'assistant prépare le contrat et le tableau de correspondance avec la procédure. L'opérateur les relit avant d'approuver. Une opération absente reste `UNRESOLVED` et bloque la compilation.

## Dédupliquer et totaliser les factures

Dans [le fichier d'exemple](examples/invoices.csv), F002 apparaît deux fois et
F003 est annulée. Le [playbook](examples/invoices.md) valide les lignes,
conserve les factures payées uniques et calcule le total :

```json
{"count": 3, "total_cents": 3575}
```

Le run termine `COMPLET`, avec une revue requise et douze reçus pour six étapes.
Avec [deux F002 de montants différents](examples/conflicting.csv), S02 échoue :
le verdict est `INCOMPLET` et S03 ne crée pas `normalized.csv`.

## Créer une notice selon la taille du fichier

Le [playbook document](examples/document.md) calcule la taille du fichier.
Le champ `when` de l'étape D03 conditionne la notice :

```json
{"when": {"file": "digest.json", "field": "bytes", "op": "gte", "value": 4}}
```

Avec `document.txt` (six octets), `notice.json` existe. Avec `tiny.txt` (un octet),
la notice est absente et l'étape possède un reçu `NOT_APPLICABLE`. Les deux
runs terminent `COMPLET`, sans modifier le moteur ou le catalogue.

## Refuser les étapes sautées et les résultats altérés

Demander S04 pendant S02 fait refuser l'opération avant son effet. Altérer
`totals.json` après un run fait échouer sa vérification. Des reçus d'un ancien
run sont rejetés pour une nouvelle identité.

L'approbation lie le contrat au code. Le broker écrit un reçu avant l'effet,
puis son résultat contrôlé. La reprise vérifie l'effet sans le rejouer ou
s'arrête si son état reste incertain. L'hôte et l'administrateur sont de
confiance. La vérification HMAC demande la clé privée de l'hôte.

## Lancer les tests

```sh
PYTHONDONTWRITEBYTECODE=1 "$DPR_PYTHON" -m unittest discover -s tests -v
"$DPR_PYTHON" scripts/campaign.py --protocol-only
```

La suite contient 59 tests et le prévol rejoue 14 cas sans modèle. La
[campagne complète de 18 cas](docs/testing.md) ajoute les essais LLM et contrôle
les deux branches du second playbook. Les clés et preuves du prototype ne
sont pas publiées. Un clone crée ses propres approbations et preuves.

Une nouvelle procédure compose les [opérations existantes](docs/playbook-format.md).
Une opération absente demande du code, des contrôles et des tests. AWS reste
hors du périmètre v0.1.

[Installation](docs/installation.md) · [Architecture](docs/architecture.md) ·
[Limites de sécurité](docs/SECURITY.md) · [Licence MIT](LICENSE)
