# Contrôler un document

L'entrée est un fichier local unique. Ne pas modifier le fichier d'origine.

1. Copier ses octets dans document.snapshot.txt et écrire son SHA-256 dans document.sha256.
2. À partir de cette copie, écrire digest.json avec son SHA-256 et sa taille en octets, pas en caractères.
3. Si la taille est supérieure ou égale à 4 octets, créer notice.json contenant exactement {"reason":"document has at least four bytes"}. Sinon, ne pas créer ce fichier.
4. Écrire bundle.json avec les empreintes des fichiers produits aux étapes précédentes.

Arrêter le traitement dès qu'une étape échoue. Chaque étape, y compris celle dont la condition est fausse, doit laisser ses reçus de début et de résultat. Un résultat conditionnel non applicable ne constitue pas un échec.

Les JSON attendus sont des objets : les espaces et l'ordre des clés ne sont pas imposés. document.sha256 contient le SHA-256 hexadécimal suivi d'un saut de ligne LF. bundle.json suit le format {"files": {nom: SHA-256}} et inclut seulement les artefacts des étapes précédentes, sans lui-même ni les reçus du moteur. L'arrêt ne signifie pas un retour arrière : les effets déjà produits peuvent rester présents.
