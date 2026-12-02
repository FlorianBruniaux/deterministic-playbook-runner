---
name: dpr
description: "DPR (Deterministic Playbook Runner) : évaluer si sa frontière de confiance est utile, apprendre à utiliser le projet, structurer une procédure Markdown, relire son contrat, préparer les tests ou diagnostiquer un run INCOMPLET et vérifier ses reçus. Use for DPR onboarding, playbook authoring, review and execution verification. Exclure les playbooks Ansible ou AWS sans demande de conversion vers DPR."
---

# Utiliser DPR

Ce skill appartient au dépôt DPR. Ses instructions guident l'assistant, elles ne constituent pas une frontière de sécurité. L'ordre des effets et la validité des preuves sont contrôlés par le runner, le broker et le vérificateur existants.

Résoudre les liens depuis ce fichier canonique, y compris lorsque Claude le découvre par sa projection. Ne modifier aucun skill ou hook global.

## 1. Choisir le parcours

Avant une nouvelle conversion, lire le [guide de choix](../../../docs/when-to-use.fr.md). Vérifier que les opérations existent, que le worker sera réellement confiné et que le broker apporte une frontière absente du script ou de la CI actuelle. Recommander de garder l'existant lorsque DPR n'ajoute pas cette protection. Un assistant ayant les droits de l'hôte reste de confiance.

Si l'évaluation conclut que l'existant suffit, terminer par ce verdict et sa justification. Ne créer ni brouillon ni dossier drafts/, et ne pas compiler. Continuer vers un exemple synthétique seulement si le demandeur le souhaite explicitement. Les étapes 3 et 4 concernent la rédaction ou la revue d'un contrat, pas une simple évaluation ou un diagnostic.

Identifier la demande : évaluer l'adéquation, apprendre sur un exemple, rédiger un contrat, relire une proposition, ou diagnostiquer/vérifier un run. Lire [les règles du dépôt](../../../AGENTS.md). Utiliser la langue du demandeur.

Fini quand le parcours est choisi et que les chemins d'entrée sont identifiés, ou que l'information manquante est demandée. Pour une évaluation sans conversion, le verdict justifié termine le parcours.

## 2. Charger les seules références utiles

- Apprentissage ou rédaction : [parcours commenté](../../../docs/write-a-playbook.fr.md), [format et catalogue](../../../docs/playbook-format.md), [exemple commenté](../../../examples/document.fr.md).
- Rédaction depuis une procédure libre : [prompt de traduction](../../../prompts/structure-playbook.fr.md). Préserver les obligations et les points non représentables.
- Exécution après revue : [parcours CLI](../../../docs/getting-started.md), [installation](../../../docs/installation.md).
- Diagnostic ou vérification : [tests et couverture](../../../docs/testing.md), [frontière de confiance](../../../docs/SECURITY.md).

Fini quand les références du parcours sont lues. Ne charger ni clés, ni authentification, ni recherches privées.

## 3. Produire ou relire le brouillon

Dans un nouveau dossier `drafts/`, produire `playbook.md` et `review.md`. Pour un diagnostic, examiner les résultats fournis sans réécrire leurs preuves.

Relier chaque obligation source à une étape, ses arguments, sa condition, sa sortie attendue et son contrôle existant. Préserver les unités et les seuils exacts. Signaler toute hypothèse. Une opération absente ou un choix métier non résolu reste `UNRESOLVED` dans le contrat et le tableau. Ne remplacer aucun effet externe par une déclaration JSON de succès.

Ne modifier ni moteur, ni catalogue, ni contrôles pour faire compiler le brouillon. Une nouvelle primitive demande un changement logiciel séparé et revu. La rédaction ne vaut pas autorisation d'approuver ou d'exécuter.

Fini quand chaque obligation source figure dans `review.md`, avec statut `COUVERT` ou `UNRESOLVED`, et que le brouillon préserve les manques.

## 4. Compiler et préparer la revue

Depuis la racine du dépôt, sélectionner le Python Homebrew compatible selon l'installation. Lancer `"$DPR_PYTHON" -m dpr compile <brouillon>` et conserver la sortie et son code dans le dossier du brouillon. Un `UNRESOLVED` doit échouer à la compilation. Ne jamais présenter `compile` comme une validation métier.

Proposer des entrées/attendus littéraux pour les limites de seuil, les erreurs et chaque branche conditionnelle. Pour les fichiers, compter les octets. Comparer les contrôles réellement implémentés à ce que demande la procédure.

Fini quand le résultat réel de compilation est rapporté, les cas de test proposés et la revue humaine encore nécessaire identifiée. Une commande non lancée porte `NON TESTÉ`.

## 5. Accompagner une exécution autorisée

Présenter le contrat exact et son hash à l'opérateur. Attendre sa revue et une demande explicite d'approbation/exécution de cette version avant `approve` ou `run`. Une autorisation explicite déjà fournie pour ce contrat reste valable. Une modification de source ou de code impose une nouvelle revue et approbation.

Suivre le parcours CLI existant. Utiliser un dossier de run neuf et le worker protocole par défaut. Vérifier séparément les résultats métier attendus et les reçus avec le run ID et l'entrée issus du lancement de confiance. Ne sélectionne pas les identités uniquement depuis un bundle à authentifier.

Pour un diagnostic, rapporter la première étape refusée, les observations disponibles et leur portée. Ne retoucher ni checkpoint, ni manifeste, ni reçu pour faire réussir le run. Un effet incertain demande une réconciliation existante, pas un rejeu improvisé.

Fini quand le verdict, les sorties contrôlées et les commandes réellement exécutées sont rapportés, ou quand la cause précise du blocage est identifiée. `COMPLET` concerne le contrat approuvé, pas une preuve d'équivalence avec toute prose. Garder `NON TESTÉ` pour les essais non exercés.
