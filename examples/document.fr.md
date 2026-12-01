# Contrôler un document

Contrat à comparer à document-source.fr.md avant approbation. Les blocs JSON sont exécutables, les explications servent à la relecture.

```dpr-playbook
{"schema":1,"id":"document-fr","steps":["D01","D02","D03","D04"]}
```

## D01 Copier le fichier sans modifier l'original

Le runner reçoit le chemin d'entrée au lancement. Cette opération en copie les octets et conserve leur empreinte. Le contrôle compare la copie à l'original et recalcule le SHA-256.

```dpr-step
{"id":"D01","action":"files.snapshot@1","args":{"snapshot":"document.snapshot.txt","digest":"document.sha256"}}
```

## D02 Mesurer les octets de la copie

L'entrée est la sortie de D01. digest.json contient sha256 et bytes. Le contrôle recalcule ces deux valeurs à partir des octets. Un texte de deux caractères « éé » occupe quatre octets en UTF-8.

```dpr-step
{"id":"D02","action":"files.digest@1","args":{"source":"document.snapshot.txt","target":"digest.json"}}
```

## D03 Créer une notice à partir de quatre octets

La condition lit le champ bytes produit par D02. À quatre octets ou plus, le contrôle exige le JSON déclaré. En dessous, il exige l'absence de notice.json et le résultat porte NOT_APPLICABLE. L'étape conserve ses deux reçus dans les deux cas.

```dpr-step
{"id":"D03","action":"json.emit@1","args":{"target":"notice.json","value":{"reason":"document has at least four bytes"}},"when":{"file":"digest.json","field":"bytes","op":"gte","value":4}}
```

## D04 Rassembler les empreintes des fichiers produits

Le rapport référence les fichiers réellement produits avant cette étape. Le contrôle recalcule leurs empreintes. Le rapport ne remplace pas les reçus authentifiés dans events.jsonl.

```dpr-step
{"id":"D04","action":"files.report@1","args":{"target":"bundle.json"}}
```
