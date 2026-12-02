# Choisir DPR ou garder son script

DPR est un runner expérimental de contrats approuvés sur des fichiers locaux.
Son apport distinct est de contrôler un worker non fiable : il ne choisit pas
les effets, ne saute pas les étapes requises et ne fournit pas ses propres
résultats à authentifier.

## Vérifier l'adéquation

| Question | Décision |
| --- | --- |
| La procédure utilise les opérations existantes et une seule entrée ? | Vérifier les schémas exacts avant de proposer un contrat. |
| Un worker confiné pourrait inventer le résultat ou avancer trop tôt ? | Le broker et les reçus peuvent ajouter une frontière utile. |
| Un script de confiance ou un job CI requis réalise déjà tous les contrôles ? | Le conserver tant qu'aucune frontière manquante n'est démontrée. |
| La tâche demande AWS, des commandes shell, plusieurs entrées ou des tests natifs ? | Ces opérations sont absentes. Une extension demande des effets revus, des contrôles séparés et une reprise définie. |
| L'assistant peut modifier le contrôleur, approuver le code ou lire la clé hôte ? | Il reste de confiance. Entourer ses commandes de DPR ne le confine pas. |

Un traitement CSV compatible ne justifie pas à lui seul une adoption. Un petit
script Python suffit souvent si tout le programme est de confiance. Le contrat
Markdown réutilisable et la séparation worker/broker répondent à deux besoins
différents.

## Ce que chaque preuve établit

Un rapport `{"tests":"passed"}` ne prouve pas l'exécution des tests.
`json.emit@1` peut vérifier l'écriture de cet objet déclaré, pas la réalité de
l'événement qu'il décrit.

`files.report@1` inventorie des empreintes. Elles lient des octets, sans prouver
la lisibilité d'un PDF, la santé d'un déploiement, la qualité d'une revue ou
l'exécution d'un test navigateur. Il faut des observations et des vérificateurs
adaptés, hors du worker non fiable.

Pour les opérations CSV couvertes, le broker réalise la transformation et le
vérificateur recalcule les sorties attendues. Un CSV contenant des déclarations
humaines reste toutefois déclaratif sur les événements extérieurs.

## Une condition ne remplace pas un contrôle bloquant

Un `when` faux produit `NOT_APPLICABLE` et le run peut terminer `COMPLET`.
Il décrit un effet facultatif. Il ne faut pas l'utiliser comme une assertion
d'égalité qui doit arrêter le traitement. Le catalogue ne fournit pas de
comparaison générique entre deux artefacts. Une obligation absente reste
`UNRESOLVED`.

`COMPLET` porte sur le contrat approuvé et ses contrôles. Un seuil mal approuvé
ou une mauvaise clé de déduplication peuvent respecter ce contrat tout en
trahissant la procédure source. Relire la correspondance et les sorties
attendues avant l'approbation.

## Choisir un exemple

- [Factures](../examples/invoices.md) : validation, déduplication des factures payées, somme en centimes et décision de revue. [Exécution et altération d'une copie](getting-started.md).
- [Fiches](../examples/records.md) : conserver deux fiches du même groupe, dédupliquer les répétitions identiques et totaliser les unités. [Résultats et cas d'échec](records-example.md).
- [Document](../examples/document.fr.md) : compter les octets et exercer les deux branches de la notice. [Parcours avec Claude](write-a-playbook.fr.md).

Ces exemples locaux sont synthétiques. Ils ne démontrent ni une adoption en
production ni un gain de productivité mesuré. Consulter le [catalogue](playbook-format.md)
et la [frontière de confiance](SECURITY.md).
