# Deterministic Playbook Runner

[English README](README.md)

**Exécuter un playbook approuvé et vérifier les preuves de chaque étape.**

DPR transforme un Markdown structuré en contrat exécuté par un moteur Python
commun. Le broker contrôle l'ordre et les opérations, conserve les reçus de
début et de résultat, puis le vérificateur recalcule les contrôles. Un agent
peut demander une étape, mais son texte ne décide pas du verdict.

![Du Markdown structuré au contrat approuvé, puis aux opérations contrôlées et aux preuves vérifiées. Le worker confiné ne possède pas la clé d’approbation.](docs/assets/dpr-workflow.fr.png)

La v0.1 couvre les fichiers locaux sur macOS. Elle ne traduit pas automatiquement
une prose libre en programme équivalent et ne contient aucune opération AWS.

## Démarrer sans LLM

Depuis la racine du dépôt, sur un Mac Apple Silicon avec Python Homebrew :

```sh
DPR_PYTHON=/opt/homebrew/bin/python3
"$DPR_PYTHON" --version
PYTHONDONTWRITEBYTECODE=1 "$DPR_PYTHON" -m unittest discover -s tests -v
"$DPR_PYTHON" -m dpr compile examples/invoices.md
```

Python 3.11 ou supérieur est requis. La politique de confinement testée autorise
Homebrew sous `/opt/homebrew`. Si le sandbox OS manque, le worker est refusé.
Aucun compte LLM n'est nécessaire pour ces commandes.

## Essayer un traitement

Le [parcours guidé](docs/getting-started.md) fait exécuter les commandes réelles :

1. Compiler et relire le contrat des factures.
2. Approuver l'empreinte précise de cette version.
3. Lancer le cas nominal : 3 factures, 3575 centimes, `COMPLET`.
4. Fournir l'entrée contradictoire : arrêt en S02 et `INCOMPLET`.
5. Altérer une copie des résultats : vérification refusée.

Chaque nouvel essai possède son propre répertoire. Les anciennes preuves ne
sont pas écrasées. L'approbation et la clé restent dans `.dpr/`, hors du bundle
du run et ignorées par Git. Une modification du contrat ou du code approuvé
demande une nouvelle approbation.

## Réutiliser le moteur

Le second [playbook document](examples/document.md) utilise D01-D04. Avec six
octets, il crée une notice. Avec un octet, la notice est absente et l'étape
possède un reçu `NOT_APPLICABLE`. Les deux runs terminent `COMPLET`, sans
modification du moteur ou du catalogue entre les deux contrats.

Une nouvelle procédure compose les [opérations existantes](docs/playbook-format.md).
Une opération absente demande une implémentation, des contrôles et des tests.

Pour un Markdown libre :

```sh
"$DPR_PYTHON" -m dpr draft /path/to/existing.md > candidate.md
```

Le brouillon conserve le texte et crée des actions `UNRESOLVED`. Il ne compile
pas avant leur résolution et une relecture. Le déterminisme commence au contrat
approuvé, pas à l'interprétation automatique de la prose.

## Vérifier les garanties testées

La suite contient 45 tests locaux. La [matrice de 18 scénarios](tests/fixtures/scenarios.json)
couvre aussi omissions, désordre, falsification, rejeu, stockage indisponible
et crash après un effet. La campagne LLM complète est optionnelle et demande
un compte compatible. Un refus fournisseur avant outil reste `NON TESTÉ`.

Les clés et bundles historiques du prototype ne sont pas publiés. Un clone
crée ses propres preuves. La vérification HMAC reste privée à l'hôte qui
possède la clé. Le programme et l'administrateur de cet hôte sont de confiance.

[Installation](docs/installation.md) · [Tests et campagnes](docs/testing.md) ·
[Architecture](docs/architecture.md) · [Limites de sécurité](docs/SECURITY.md) ·
[Licence MIT](LICENSE)
